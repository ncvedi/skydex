"""Figure for 2025 NY189: (left) residuals of the joint fit for all 38 positions; (middle) the 2019 and 2023 DECam detections against
the prediction of the Rubin-only orbit (2025 + 2026 alerts, no DECam); (right) lambda - lambda_Neptune over 1 Myr for the nominal orbit
and 20 clones, and the Neptune-massless control.  Run: PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/fig_ny189.py -> ./work/fig_ny189.png/.webp"""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.time import Time
import nbfit
F = json.load(open('./work/fit_ny189.json'))
B, LB, O, G, T2 = '#257de0', '#a9cdf6', '#f47230', '#666666', '#191919'
fig, axs = plt.subplots(1, 3, figsize=(14, 4.1), dpi=110, gridspec_kw=dict(width_ratios=[1.25, 1, 1.25], wspace=0.32))
# left: residuals
ax = axs[0]; R = F['all']['resid']
t = Time([r['t'].replace('Z', '') for r in R], format='isot', scale='utc').decimalyear
dra = np.array([r['dra'] for r in R]); dde = np.array([r['ddec'] for r in R]); s = np.array([r['sra'] for r in R])
src = [r['src'] for r in R]
for lab, mk in (('Rubin 2025 (MPC)', 'o'), ('Rubin alert 2026', 's'), ('DECam 2019 (NSC DR2)', 'D'), ('DECam 2023 (Cerati 2026)', '^')):
    m = np.array([x == lab for x in src])
    ax.errorbar(t[m] - 0.04, dra[m], yerr=s[m], fmt=mk, ms=4.5, color=B, mec='white', mew=0.6, elinewidth=0.8, lw=0, label=lab)
    ax.errorbar(t[m] + 0.04, dde[m], yerr=s[m], fmt=mk, ms=4.5, color=O, mec='white', mew=0.6, elinewidth=0.8, lw=0)
ax.axhline(0, color=G, lw=0.6); ax.set_ylim(-0.8, 0.8)
ax.set_xlabel('year', fontsize=9); ax.set_ylabel('obs − fit (arcsec)', fontsize=9)
ax.set_title(f"Joint fit, {F['all']['n']} positions: χ² {F['all']['chi2']:.1f} for {2*F['all']['n']-6} dof", fontsize=9.5, loc='left')
ax.text(0.02, 0.95, 'blue: RA·cos Dec   orange: Dec', transform=ax.transAxes, fontsize=7.5, color=T2, va='top')
ax.legend(fontsize=7, frameon=False, loc='lower left', ncol=2)
# middle: prediction test of the DECam detections from the no-DECam orbit
ax = axs[1]; P = F['prediction_tests']
x = np.array(F['rubin+alerts']['state']); cov = np.array(F['rubin+alerts']['cov'])
d19 = json.load(open('./work/decam_nsc.json'))
rows = [dict(t=d19[1]['t'], ra=0, dec=0, sra=1, sdec=1, stn='W84', src='x')]
o = nbfit.Obs(rows); rng = np.random.default_rng(7); CC = np.vstack([x, rng.multivariate_normal(x, cov, 600)])
ra, de, _ = nbfit.predict(CC, F['rubin+alerts']['jd0'], o.jd_tdb, o.R)
cx = ((ra[1:, 0] - ra[0, 0] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[0, 0]) / nbfit.ARC; cy = (de[1:, 0] - de[0, 0]) / nbfit.ARC
ax.scatter(cx, cy, s=3, color=LB, lw=0, label='600 clones of the Rubin-only orbit, 2019-06-28')
S = json.load(open('./work/decam_search.json'))
for r in S:
    if r['exposure'] != 'c4d_190628_062041_ooi_g_v1': continue
    v = np.array([c['v'] for c in r['cands']])
    ax.scatter(v[:, 0], v[:, 1], s=26, facecolor='none', edgecolor=G, lw=0.8, label='other NSC DR2 sources (within 4σ)')
pt = [q for q in P['decam2019_nsc|rubin+alerts'] if q['t'].startswith('2019-06-28T06:21')][0]
ax.scatter([pt['dra']], [pt['ddec']], s=60, marker='D', color=B, edgecolor='white', lw=0.8, zorder=5, label='the detection (NSC c4d.868066.2.1646)', clip_on=False)
ax.set_xlabel('ΔRA·cos Dec from nominal prediction (″)', fontsize=9); ax.set_ylabel('ΔDec (″)', fontsize=9)
ax.set_title('DECam 2019-06-28, predicted without DECam', fontsize=9.5, loc='left'); ax.legend(fontsize=7, frameon=False, loc='upper left')
ax.set_aspect('equal', adjustable='datalim')
# right: resonant angle
ax = axs[2]
Z = np.load('./work/coclass_all_1Myr.npz'); Zc = np.load('./work/coclass_all_1Myr_nepmassless.npz')
tt = (np.arange(Z['phi'].shape[0]) + 1) * 100 / 1e3
for j in range(1, Z['phi'].shape[1]): ax.plot(tt, Z['phi'][:, j], color=LB, lw=0.4, label='20 clones' if j == 1 else None)
ax.plot(tt, Z['phi'][:, 0], color=B, lw=0.8, label='nominal orbit')
tc = (np.arange(Zc['phi'].shape[0]) + 1) * 100 / 1e3
ax.plot(tc[:1500], Zc['phi'][:1500, 0], color=G, lw=0.6, ls='', marker='.', ms=1.2, label='control: Neptune massless')
ax.axhline(300, color=G, lw=0.5, ls=':'); ax.set_ylim(0, 360); ax.set_yticks([0, 60, 120, 180, 240, 300, 360]); ax.set_xlim(0, 150)
ax.set_xlabel('time (kyr)', fontsize=9); ax.set_ylabel('λ − λ$_{Neptune}$ (deg)', fontsize=9)
cl = json.load(open('./work/coclass_all_1Myr.json'))
ax.set_title(f"L5 tadpole: {cl['classes'].get('L5 tadpole', 0)}/{cl['n']} clones over 1 Myr, half-amplitude ≈ {cl['half_amp_nominal_smoothed']:.0f}°", fontsize=9.5, loc='left')
ax.legend(fontsize=7, frameon=False, loc='lower left')
for a in axs:
    a.tick_params(labelsize=8); [s_.set_visible(False) for s_ in (a.spines['top'], a.spines['right'])]
fig.savefig('./work/fig_ny189.png', bbox_inches='tight')
from PIL import Image
Image.open('./work/fig_ny189.png').convert('RGB').save('./work/fig_ny189.webp', quality=82, method=6)
