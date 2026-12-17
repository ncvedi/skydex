"""Blind search for 2025 NY189 in NOIRLab Source Catalog DR2 (DECam 2012-2019), from the orbit fitted to Rubin 2025 (MPC) +
the six 2026 Rubin alerts only (no DECam data used).
1. List NSC DR2 exposures in the region; keep those whose centre is within 1.1 deg of the predicted position at that time.
2. For each, propagate 2,000 covariance clones, query NSC DR2 measurements inside the 5-sigma prediction region (Data Lab TAP),
   keep sources within 4 sigma, and look up on how many nights NSC saw each source (nsc_dr2.object.ndet).
Run from the repository root: PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/decam_refind.py
Writes ./work/decam_search.json (all exposures and candidates); decam_pairs.py then selects the detections."""
import os, io, csv, json, time, numpy as np, requests
import nbfit
from astropy.time import Time
TAP = 'https://datalab.noirlab.edu/tap/sync'
def tap(q):
    for _ in range(6):
        try: r = requests.get(TAP, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300)
        except requests.RequestException: time.sleep(20); continue
        if 'QUERY_STATUS" value="ERROR"' not in r.text and 'ERROR' not in r.text[:200]: return list(csv.DictReader(io.StringIO(r.text)))
        print('TAP error', r.text[:300]); time.sleep(20)
    raise RuntimeError('Data Lab TAP query failed')
F = json.load(open('./work/fit_ny189.json'))['rubin+alerts']
x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
# coarse path 2012-2020 to bound the exposure query
ts = Time(np.arange(56000, 59000, 20.0), format='mjd', scale='utc')
o = nbfit.Obs([dict(t=t.isot, ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for t in ts])
ra, de, _ = nbfit.predict(x[None], jd0, o.jd_tdb, o.R); ra = np.degrees(ra[0]); de = np.degrees(de[0])
print('path RA %.1f-%.1f Dec %.1f-%.1f' % (ra.min(), ra.max(), de.min(), de.max()))
E = tap(f"SELECT exposure, mjd, filter, exptime, ra, dec FROM nsc_dr2.exposure WHERE instrument='c4d' AND ra BETWEEN {ra.min()-1.5} AND {ra.max()+1.5} AND dec BETWEEN {de.min()-1.5} AND {de.max()+1.5}")
print(len(E), 'NSC DR2 DECam exposures in the region')
mjd = np.array([float(e['mjd']) for e in E]); er = np.array([float(e['ra']) for e in E]); ed = np.array([float(e['dec']) for e in E])
pr = np.interp(mjd, ts.mjd, np.unwrap(np.radians(ra))); pd_ = np.interp(mjd, ts.mjd, np.radians(de))
sep = np.degrees(np.arccos(np.clip(np.sin(pd_) * np.sin(np.radians(ed)) + np.cos(pd_) * np.cos(np.radians(ed)) * np.cos(pr - np.radians(er)), -1, 1)))
near = [E[i] for i in np.where(sep < 1.15)[0]]
print(len(near), 'exposures with the predicted position within 1.15 deg of the centre')
mid = [(Time(float(e['mjd']), format='mjd', scale='utc') + float(e['exptime']) / 2 / 86400).isot for e in near]
o = nbfit.Obs([dict(t=t, ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for t in mid])
rng = np.random.default_rng(3); CC = np.vstack([x, rng.multivariate_normal(x, cov, 2000)])
ra, de, dist = nbfit.predict(CC, jd0, o.jd_tdb, o.R)
res = []
for j, e in enumerate(near):
    off = np.stack([((ra[1:, j] - ra[0, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[0, j]) / nbfit.ARC, (de[1:, j] - de[0, j]) / nbfit.ARC], 1)
    C2 = np.cov(off.T); Ci = np.linalg.inv(C2); ax = np.sqrt(np.linalg.eigvalsh(C2))[::-1]
    r0, d0 = np.degrees(ra[0, j]), np.degrees(de[0, j])
    hw = 5 * np.sqrt(np.diag(C2)) / 3600 + 2 / 3600
    M = tap(f"SELECT measid, objectid, exposure, mjd, ra, raerr, dec, decerr, mag_auto, magerr_auto, fwhm, class_star, flags, ccdnum FROM nsc_dr2.meas WHERE exposure='{e['exposure']}' AND ra BETWEEN {r0-hw[0]/np.cos(np.radians(d0))} AND {r0+hw[0]/np.cos(np.radians(d0))} AND dec BETWEEN {d0-hw[1]} AND {d0+hw[1]}")
    L = []
    for m in M:
        v = np.array([(np.radians(float(m['ra'])) - ra[0, j]) * np.cos(de[0, j]) / nbfit.ARC, (np.radians(float(m['dec'])) - de[0, j]) / nbfit.ARC])
        D = float(np.sqrt(v @ Ci @ v))
        if D < 4: L.append(dict(m, v=v.tolist(), D=D, t=mid[j]))
    if L:
        nd = {r['id']: int(r['ndet']) for r in tap("SELECT id, ndet FROM nsc_dr2.object WHERE id IN (%s)" % ','.join("'%s'" % c['objectid'] for c in L))}
        for c in L: c['ndet'] = nd.get(c['objectid'], -1)
    print(f"{e['exposure']} {e['filter']} {float(e['exptime']):.0f}s {mid[j][:19]}: pred {r0:.5f} {d0:+.5f}, 1-sigma {ax[0]:.1f}\" x {ax[1]:.2f}\"; {len(M)} meas in box; within 4 sigma: " +
          ', '.join(f"{c['measid']} mag {float(c['mag_auto']):.2f} D {c['D']:.2f} ndet {c['ndet']}" for c in sorted(L, key=lambda c: c['D'])), flush=True)
    res.append(dict(exposure=e['exposure'], filter=e['filter'], exptime=float(e['exptime']), mid=mid[j], pred=[r0, d0], ell=ax.tolist(), n_box=len(M), cands=L))
json.dump(res, open('./work/decam_search.json', 'w'), indent=1)
