"""Orbit fits for 2025 NY189. Run from the repository root (./work, ./data from fetch_inputs.sh):
  PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/fit_all.py work/cerati/archival_positions.csv
Fits: rubin2025 (28 MPC X05), rubin+alerts (+6 Rubin 2026 alerts), then, if ./work/decam_nsc.json exists,
+decam2019 (our NSC DR2 re-find), +decam2023 (Cerati), all. Prediction tests of positions from fits that do not use them (Mahalanobis uses orbit + measurement covariance)."""
import sys, json, os, csv, numpy as np
import nbfit, obs, loadmpc
CER = sys.argv[1]
rub = obs.mpc_rows(); al = obs.alert_rows(); d23 = obs.cerati(CER, years={'2023'}); c19 = obs.cerati(CER, years={'2019'})
jd0 = 2461200.5
FN = './work/fit_ny189.json'
out = json.load(open(FN)) if os.path.exists(FN) else {}
def run(name, rows, x0):
    x, cov, dra, dde, chi2 = nbfit.fit(x0, jd0, nbfit.Obs(rows), verbose=False)
    x, _, dra, dde, chi2 = nbfit.fit(x, jd0, nbfit.Obs(rows), verbose=False)
    x = np.asarray(x); cov = np.asarray(cov); el = nbfit.bary_elements(x, jd0)
    rng = np.random.default_rng(1); E = [nbfit.bary_elements(c, jd0) for c in rng.multivariate_normal(x, cov, 300)]
    sd = {k: float(np.std([e[k] for e in E])) for k in ("a", "e", "i", "q")}
    print(f"== {name}: N={len(rows)} chi2={chi2:.2f} dof={2*len(rows)-6}", {k: round(float(v), 5) for k, v in el.items()}, {k: round(v, 5) for k, v in sd.items()}, flush=True)
    out[name] = dict(state=x.tolist(), cov=cov.tolist(), jd0=jd0, el={k: float(v) for k, v in el.items()}, sd=sd, chi2=float(chi2), n=len(rows),
                     resid=[dict(t=r['t'], stn=r['stn'], src=r['src'], dra=float(a), ddec=float(b), sra=float(r['sra']), sdec=float(r['sdec'])) for r, a, b in zip(rows, dra, dde)])
    return x
def ptest(fit, rows, label, n=2000):
    F = out[fit]; x = np.array(F['state']); cov = np.array(F['cov'])
    od = nbfit.Obs(rows); rng = np.random.default_rng(2); CC = np.vstack([x, rng.multivariate_normal(x, cov, n)])
    ra, de, _ = nbfit.predict(CC, jd0, od.jd_tdb, od.R); res = []
    for j, r in enumerate(rows):
        dra_ = ((od.ra[j] - ra[:, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(od.dec[j]) / nbfit.ARC; dde_ = (od.dec[j] - de[:, j]) / nbfit.ARC
        cc = np.cov(np.vstack([dra_[1:], dde_[1:]])) + np.diag([r['sra'] ** 2, r['sdec'] ** 2]); v = np.array([dra_[0], dde_[0]]); D = float(np.sqrt(v @ np.linalg.inv(cc) @ v))
        ax = np.sqrt(np.linalg.eigvalsh(cc - np.diag([r['sra'] ** 2, r['sdec'] ** 2])))[::-1]  # orbit-only ellipse
        print(f"   {label}: {r['src']} {r['t'][:19]} vs {fit} orbit: obs-pred {dra_[0]:+.2f}\" {dde_[0]:+.2f}\"  1-sigma ellipse {ax[0]:.2f}\" x {ax[1]:.2f}\"  Mahalanobis {D:.2f}", flush=True)
        res.append(dict(t=r['t'], src=r['src'], dra=float(dra_[0]), ddec=float(dde_[0]), ell=ax.tolist(), mahal=D))
    out.setdefault('prediction_tests', {})[f'{label}|{fit}'] = res
x1 = run('rubin2025', rub, loadmpc.mpc_state('2025 NY189', jd0))
x2 = run('rubin+alerts', rub + al, x1)
ptest('rubin2025', al, 'alerts2026')
ptest('rubin+alerts', d23 + c19, 'decam_cerati')
x3 = run('rubin+alerts+decam2023', rub + al + d23, x2)
ptest('rubin+alerts+decam2023', c19, 'decam2019_cerati')
if os.path.exists('./work/decam_nsc.json'):
    d19 = obs.decam2019()
    ptest('rubin+alerts+decam2023', d19, 'decam2019_nsc')
    ptest('rubin+alerts', d19, 'decam2019_nsc')
    run('rubin+alerts+decam2019', rub + al + d19, x2)
    ptest('rubin+alerts+decam2019', d23, 'decam2023_cerati')
    run('rubin+decam', rub + d19 + d23, x3)
    ptest('rubin+decam', al, 'alerts2026')
    xa = run('all', rub + al + d19 + d23, x3)
    with open('./work/residuals_all.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['obsTime_utc', 'stn', 'source', 'dRAcosDec_arcsec', 'dDec_arcsec', 'sigma_RA_arcsec', 'sigma_Dec_arcsec'])
        for r in out['all']['resid']: w.writerow([r['t'], r['stn'], r['src'], f"{r['dra']:+.3f}", f"{r['ddec']:+.3f}", f"{r['sra']:.3f}", f"{r['sdec']:.3f}"])
json.dump(out, open(FN, 'w'))
