"""Second pass: with the 2019 and 2023 DECam detections in the orbit (fit 'all'), the NSC DR2 exposures on the predicted path that gave
no detection (2014-2019) have prediction ellipses below 0.5". List every NSC DR2 measurement within 10" of each prediction.
Run: PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/decam_pass2.py   (writes ./work/decam_pass2.json)"""
import json, numpy as np, nbfit
from decam_refind_lib import tap
R = json.load(open('./work/decam_search.json'))
F = json.load(open('./work/fit_ny189.json'))['all']; x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
used = {d['exp'] for d in json.load(open('./work/decam_nsc.json'))}
ex = [r for r in R if r['exposure'] not in used]
o = nbfit.Obs([dict(t=r['mid'], ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for r in ex])
rng = np.random.default_rng(6); CC = np.vstack([x, rng.multivariate_normal(x, cov, 2000)])
ra, de, _ = nbfit.predict(CC, jd0, o.jd_tdb, o.R); out = []
for j, r in enumerate(ex):
    off = np.stack([((ra[1:, j] - ra[0, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[0, j]) / nbfit.ARC, (de[1:, j] - de[0, j]) / nbfit.ARC], 1)
    ax = np.sqrt(np.linalg.eigvalsh(np.cov(off.T)))[::-1]
    r0, d0 = np.degrees(ra[0, j]), np.degrees(de[0, j]); w = 10 / 3600
    M = tap(f"SELECT measid, objectid, ra, dec, mag_auto, magerr_auto, fwhm, class_star, flags, ccdnum FROM nsc_dr2.meas WHERE exposure='{r['exposure']}' AND ra BETWEEN {r0-w/np.cos(np.radians(d0))} AND {r0+w/np.cos(np.radians(d0))} AND dec BETWEEN {d0-w} AND {d0+w}")
    # chip coverage: nearest measurement of any kind within 60"
    W = 60 / 3600
    N = tap(f"SELECT COUNT(*) AS n, MIN(ccdnum) AS c1, MAX(ccdnum) AS c2 FROM nsc_dr2.meas WHERE exposure='{r['exposure']}' AND ra BETWEEN {r0-W/np.cos(np.radians(d0))} AND {r0+W/np.cos(np.radians(d0))} AND dec BETWEEN {d0-W} AND {d0+W}")
    L = []
    for m in M:
        v = [(float(m['ra']) - r0) * np.cos(np.radians(d0)) * 3600, (float(m['dec']) - d0) * 3600]
        L.append(dict(m, sep=float(np.hypot(*v)), v=v))
    print(f"{r['exposure']} {r['filter']} {r['mid'][:19]} pred {r0:.6f} {d0:+.6f} 1-sigma {ax[0]:.2f}\" x {ax[1]:.2f}\"; sources within 60\": {N[0]['n']} (CCDs {N[0]['c1']}-{N[0]['c2']}); within 10\": " +
          (', '.join(f"{m['measid']} {float(m['mag_auto']):.2f} at {m['sep']:.1f}\"" for m in sorted(L, key=lambda m: m['sep'])) or 'none'), flush=True)
    out.append(dict(exposure=r['exposure'], mid=r['mid'], pred=[r0, d0], ell=ax.tolist(), n60=int(N[0]['n']), near=L))
json.dump(out, open('./work/decam_pass2.json', 'w'), indent=1)
