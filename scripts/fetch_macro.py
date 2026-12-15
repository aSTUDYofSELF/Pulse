"""Daily job: fetch QQQ, gold, US dollar index and M2 into data/macro.json (no keys)."""
import csv, io, json, os, time, urllib.request, datetime as dt
UA = {'User-Agent': 'Mozilla/5.0 (pulse data job)'}
def get(u, t=30):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r: return r.read().decode()
def yahoo(sym):
    j = json.loads(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=3y&interval=1d'))['chart']['result'][0]
    out = []
    for t, c in zip(j['timestamp'], j['indicators']['quote'][0]['close']):
        if c: out.append([dt.datetime.utcfromtimestamp(t).strftime('%Y-%m-%d'), round(c, 4)])
    return out
def stooq(sym):
    rows = list(csv.DictReader(io.StringIO(get(f'https://stooq.com/q/d/l/?s={sym}&i=d'))))
    cut = (dt.date.today() - dt.timedelta(days=1100)).isoformat()
    return [[r['Date'], float(r['Close'])] for r in rows if r.get('Close') and r['Date'] >= cut]
def fred(sid):
    for n in range(3):
        try: return _fred(sid)
        except Exception as e: print('FRED retry', sid, e); time.sleep(5)
    raise RuntimeError('FRED unavailable')
def _fred(sid):
    rows = list(csv.reader(io.StringIO(get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}', 60))))[1:]
    return {r[0][:7]: float(r[1]) for r in rows if r[1] not in ('.', '')}
def first(*fns):
    for f in fns:
        try:
            v = f()
            if len(v) > 100: return v
        except Exception as e: print('source failed:', e)
        time.sleep(1)
    return []
series = {
    'qqq':  first(lambda: yahoo('QQQ'), lambda: stooq('qqq.us')),
    'gold': first(lambda: yahoo('GC=F'), lambda: stooq('xauusd')),
    'dxy':  first(lambda: yahoo('DX-Y.NYB'), lambda: stooq('dx.f')),
}
m2 = {'label': 'US M2', 'pts': []}
try:
    us = fred('M2SL')  # billions USD, monthly
    tot, label = dict(us), 'US M2'
    try:
        rows = list(csv.DictReader(io.StringIO(get(
            'https://data-api.ecb.europa.eu/service/data/BSI/M.U2.Y.V.M20.X.1.U2.2300.Z01.E?format=csvdata&startPeriod=2015-01'))))
        ez = {r['TIME_PERIOD'][:7]: float(r['OBS_VALUE']) for r in rows if r.get('OBS_VALUE')}
        fx = {r['TIME_PERIOD'][:7]: float(r['OBS_VALUE']) for r in csv.DictReader(io.StringIO(get(
            'https://data-api.ecb.europa.eu/service/data/EXR/M.USD.EUR.SP00.A?format=csvdata&startPeriod=2015-01'))) if r.get('OBS_VALUE')}  # USD per EUR
        both = {k: us[k] + ez[k] * fx[k] / 1000 for k in us if k in ez and k in fx}
        if len(both) > 60: tot, label = both, 'M2 · US + euro area'
    except Exception as e: print('euro M2 failed:', e)
    m2 = {'label': label, 'pts': [[k, round(v, 1)] for k, v in sorted(tot.items()) if k >= '2015-01']}
except Exception as e: print('M2 failed:', e)
os.makedirs('data', exist_ok=True)
old = {}
try: old = json.load(open('data/macro.json'))
except Exception: pass
for k, v in series.items():
    if not v and old.get('series', {}).get(k): series[k] = old['series'][k]  # keep last good data
if not m2['pts'] and old.get('m2'): m2 = old['m2']
json.dump({'updated': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), 'series': series, 'm2': m2},
          open('data/macro.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in series.items()}, m2['label'], len(m2['pts']))
