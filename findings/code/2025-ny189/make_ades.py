"""ADES PSV (version 2022) of the three NSC DR2 positions of 2025 NY189 (DECam, W84). Run: python3 findings/code/2025-ny189/make_ades.py -> ./work/2025-ny189-decam.psv"""
import json
D = json.load(open('./work/decam_nsc.json'))
H = """# version=2022
# observatory
! mpcCode W84
! name Cerro Tololo-DECam
# submitter
! name N. Chaturvedi
# measurers
! name N. Chaturvedi
# telescope
! name Blanco 4-m
! aperture 4.0
! design Reflector
! detector CCD
# comment
! line Precovery of 2025 NY189 in archival DECam exposures (NOIRLab Astro Data Archive)
! line c4d_190601_092101_ooi_g_v1, c4d_190628_061842_ooi_g_v1, c4d_190628_062041_ooi_g_v1 (90 s, g)
! line obsTime is mid-exposure (DATE-OBS + 45 s)
! line Images taken by the original DECam observing programs (public archive data)
! line Detections identified by the measurer; positions taken from NOIRLab Source Catalog DR2
! line (NSC DR2 astrometry is tied to Gaia DR2)
"""
hdr = "permID|provID    |trkSub|mode|stn |obsTime                 |ra          |dec         |rmsRA|rmsDec|astCat|mag  |rmsMag|band"
rows = []
for d in sorted(D, key=lambda d: d['t']):
    t = d['t'].rstrip('Z')[:23]
    rows.append(f"      |2025 NY189|      | CCD|W84 |{t}Z|{d['ra']:<12.7f}|{d['dec']:<12.7f}|{max(d['rmsra'],0.1):.2f} |{max(d['rmsdec'],0.1):.2f}  |Gaia2 |{d['mag']:.2f}|{d['rmsmag']:.2f}  |{d['band']}")
open('./work/2025-ny189-decam.psv', 'w').write(H + hdr + "\n" + "\n".join(rows) + "\n")
print(open('./work/2025-ny189-decam.psv').read())
