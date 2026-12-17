"""Joint test of the NSC DR2 candidates on the two 2019 nights covered by NSC (2019-06-01 and 2019-06-28), from the
Rubin 2025 + 2026-alert orbit (no DECam). The along-track offsets on the two nights are tightly correlated, so every
night-1 x night-2 pair of candidates (within 4 sigma, any NSC ndet, 21-24 mag) is scored by its 4-D Mahalanobis distance
(clone covariance plus 0.15" measurement error per coordinate).
Run after decam_refind.py:  PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/decam_pairs.py
Rewrites ./work/decam_nsc.json with the detections of the best pair (both 2019-06-28 exposures)."""
import json, numpy as np, nbfit
R = json.load(open('./work/decam_search.json'))
F = json.load(open('./work/fit_ny189.json'))['rubin+alerts']; x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
E1 = [r for r in R if r['exposure'].startswith('c4d_190601')]; E2 = [r for r in R if r['exposure'].startswith('c4d_190628')]
ex = E1 + E2
o = nbfit.Obs([dict(t=r['mid'], ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for r in ex])
rng = np.random.default_rng(5); CC = np.vstack([x, rng.multivariate_normal(x, cov, 4000)])
ra, de, _ = nbfit.predict(CC, jd0, o.jd_tdb, o.R)
off = [np.stack([((ra[1:, j] - ra[0, j] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[0, j]) / nbfit.ARC, (de[1:, j] - de[0, j]) / nbfit.ARC], 1) for j in range(len(ex))]
# use the first exposure of each night for the joint distribution
j1 = 0; j2 = len(E1)
X = np.hstack([off[j1], off[j2]]); mu = X.mean(0)
Si = np.linalg.inv(np.cov(X.T) + np.eye(4) * 0.15 ** 2)  # clone spread + 0.15" measurement error per coordinate
def cands(r): return [c for c in r['cands'] if 21 < float(c['mag_auto']) < 24]
pairs = []
for a in cands(E1[0]):
    for r2 in E2:
        for b in cands(r2):
            v = np.array(a['v'] + b['v']) - mu; pairs.append((float(np.sqrt(v @ Si @ v)), a, b))
pairs.sort(key=lambda p: p[0])
print(f'{len(pairs)} pairs tested (2019-06-01 x 2019-06-28); best:')
for d, a, b in pairs[:8]:
    print(f"  D4={d:6.2f}  {a['measid']} g {float(a['mag_auto']):.2f} ndet {a['ndet']} | {b['measid']} g {float(b['mag_auto']):.2f} ndet {b['ndet']}")
# motion between the two 2019-06-28 exposures (predicted vs observed for the best pair's object)
d0, a0, b0 = pairs[0]
same = [c for r2 in E2 for c in r2['cands'] if c['objectid'] == b0['objectid']]
same.sort(key=lambda c: c['t'])
if len(same) == 2:
    t = [c['t'] for c in same]; oo = nbfit.Obs([dict(t=s, ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x') for s in t])
    pr, pd, _ = nbfit.predict(x[None], jd0, oo.jd_tdb, oo.R)
    pm = np.array([(pr[0, 1] - pr[0, 0]) * np.cos(pd[0, 0]), pd[0, 1] - pd[0, 0]]) / nbfit.ARC
    om = np.array([(float(same[1]['ra']) - float(same[0]['ra'])) * np.cos(np.radians(float(same[0]['dec']))), float(same[1]['dec']) - float(same[0]['dec'])]) * 3600
    print(f'2019-06-28 motion over {(oo.jd_utc[1]-oo.jd_utc[0])*86400:.0f} s: predicted {pm.round(3)}", observed {om.round(3)}" (position errors ~0.1")')
acc = [a0] + same
out = [dict(t=c['t'], ra=float(c['ra']), dec=float(c['dec']), rmsra=float(c['raerr']), rmsdec=float(c['decerr']), band=c['exposure'].split('_')[4], mag=round(float(c['mag_auto']), 2), rmsmag=round(float(c['magerr_auto']), 2), exp=c['exposure'], measid=c['measid'], nsc_objectid=c['objectid'], nsc_ndet=c['ndet'], D2=c['D']) for c in acc]
json.dump(dict(pairs=[dict(D4=d, a=a['measid'], b=b['measid']) for d, a, b in pairs[:20]]), open('./work/decam_pairs.json', 'w'), indent=1)
json.dump(out, open('./work/decam_nsc.json', 'w'), indent=1)
print('selected D4 = %.2f; next best with a different night-1 or night-2 object D4 = %.2f' % (d0, [p[0] for p in pairs if p[1]['objectid'] != a0['objectid'] or p[2]['objectid'] != b0['objectid']][0]))
for d in out: print(d)
