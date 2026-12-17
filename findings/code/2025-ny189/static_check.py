"""Is anything static under the DECam detections? Legacy Surveys DR10 Tractor sources and NSC DR2 objects within 3" of each position
(Data Lab TAP), and Gaia DR3 (ESA archive) within 3". Run: PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data python3 findings/code/2025-ny189/static_check.py  (writes ./work/static_check.json)"""
import json, numpy as np, requests, io, csv
from decam_refind_lib import tap
D = json.load(open('./work/decam_nsc.json'))
cer = [dict(t='2023-05-20T08:29:05.673Z', ra=303.9455257, dec=-22.9307765, exp='c4d_230520_082738_ooi_r (Cerati 2026)')]
out = []
for d in D + cer:
    ra, dec = d['ra'], d['dec']
    sep = lambda r: float(np.hypot((float(r['ra']) - ra) * np.cos(np.radians(dec)), float(r['dec']) - dec) * 3600)
    w = 3 / 3600; wr = w / np.cos(np.radians(dec))
    box = f"ra BETWEEN {ra-wr} AND {ra+wr} AND dec BETWEEN {dec-w} AND {dec+w}"
    ls = [r for r in tap(f"SELECT ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z FROM ls_dr10.tractor WHERE {box}") if sep(r) < 3]
    ns = [r for r in tap(f"SELECT id, ra, dec, ndet, gmag, rmag FROM nsc_dr2.object WHERE {box}") if sep(r) < 3]
    g = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {3/3600}))=1"), timeout=120).text
    gs = list(csv.DictReader(io.StringIO(g)))
    rec = dict(t=d['t'], exp=d['exp'], ls_dr10=[dict(r, sep=sep(r)) for r in ls], nsc_objects=[dict(r, sep=sep(r)) for r in ns], gaia_dr3=[dict(r, sep=sep(r)) for r in gs])
    out.append(rec)
    print(d['t'][:19], d['exp'], '| LS DR10:', [(r['type'], r['mag_g'], r['mag_r'], round(sep(r), 2)) for r in ls], '| NSC objects:', [(r['id'], r['ndet'], round(sep(r), 2)) for r in ns], '| Gaia:', [(r['phot_g_mean_mag'], round(sep(r), 2)) for r in gs])
json.dump(out, open('./work/static_check.json', 'w'), indent=1)
