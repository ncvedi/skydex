#!/bin/bash
# Public inputs for 2025 NY189: MPC observations and orbit, the six 2026 Rubin alerts (Fink/LSST), Cerati (2026) ancillary
# DECam positions (arXiv:2611.38833), JPL DE440s and MPC observatory codes. Run from the repository root.
set -e
mkdir -p work/mpc work/fink work/cerati data/ephem data/mpc
curl -s -X GET https://data.minorplanetcenter.net/api/get-obs -H "Content-Type: application/json" \
  -d '{"desigs":["2025 NY189"],"output_format":["ADES_DF"]}' -o work/mpc/2025_NY189_obs.json
curl -s -X GET https://data.minorplanetcenter.net/api/get-orb -H "Content-Type: application/json" \
  -d '{"desig":"2025 NY189"}' -o work/mpc/2025_NY189_orb.json
curl -sL https://arxiv.org/src/2611.38833v1/anc/archival_positions.csv -o work/cerati/archival_positions.csv
python3 - <<'PY'
import json, requests
ids = ['170591520467452119', '170591527446774003', '170635503905800805', '170635510885122591', '170644245917466951', '170644252896788747']
out = []
for i in ids:
    r = requests.post('https://api.lsst.fink-portal.org/api/v1/sources', json={'diaObjectId': i, 'output-format': 'json'}, timeout=120).json()
    out += [a for a in r if str(a['r:diaSourceId']) == i]
json.dump(out, open('work/fink/ny189_alerts.json', 'w'))
print(len(out), 'alerts')
PY
[ -f data/ephem/de440s.bsp ] || curl -s -o data/ephem/de440s.bsp https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp
[ -f data/mpc/ObsCodes.html ] || curl -s -o data/mpc/ObsCodes.html https://minorplanetcenter.net/iau/lists/ObsCodes.html
