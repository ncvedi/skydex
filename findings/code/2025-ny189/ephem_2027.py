"""2027 ephemeris of 2025 NY189 for Rubin (X05) from the joint fit, with 1-sigma (1,000 clones). Writes ./work/ephemeris_2027_X05.csv"""
import json, csv, numpy as np, nbfit
from astropy.time import Time
F = json.load(open('./work/fit_ny189.json'))['all']; x = np.array(F['state']); cov = np.array(F['cov'])
ts = [f'2027-{m:02d}-{d:02d}T06:00:00' for m in range(4, 11) for d in (1, 15)]
o = nbfit.Obs([dict(t=t, ra=0, dec=0, sra=1, sdec=1, stn='X05', src='x') for t in ts])
rng = np.random.default_rng(8); C = np.vstack([x, rng.multivariate_normal(x, cov, 1000)])
ra, de, dist = nbfit.predict(C, F['jd0'], o.jd_tdb, o.R)
with open('./work/ephemeris_2027_X05.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['utc', 'ra_deg', 'dec_deg', 'sigma_ra_cosdec_arcsec', 'sigma_dec_arcsec', 'delta_au'])
    for j, t in enumerate(ts):
        sr = np.std((ra[1:, j] - ra[0, j]) * np.cos(de[0, j])) / nbfit.ARC; sd = np.std(de[1:, j] - de[0, j]) / nbfit.ARC
        w.writerow([t, f'{np.degrees(ra[0, j]):.6f}', f'{np.degrees(de[0, j]):.6f}', f'{sr:.3f}', f'{sd:.3f}', f'{dist[0, j]:.4f}'])
print(open('./work/ephemeris_2027_X05.csv').read())
