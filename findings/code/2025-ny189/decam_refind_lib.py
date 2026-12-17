import io, csv, time, requests
TAP = 'https://datalab.noirlab.edu/tap/sync'
def tap(q):
    for _ in range(6):
        try: r = requests.get(TAP, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300)
        except requests.RequestException: time.sleep(20); continue
        if 'QUERY_STATUS" value="ERROR"' not in r.text and 'ERROR' not in r.text[:200]: return list(csv.DictReader(io.StringIO(r.text)))
        print('TAP error', r.text[:300]); time.sleep(20)
    raise RuntimeError('Data Lab TAP query failed')
