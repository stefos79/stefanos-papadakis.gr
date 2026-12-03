"""Fetches the daily unit prices of the NN Accelerator+ / NN Single Flex internal funds
from NN Hellas and writes assets/data/nn-prices.json. Run by .github/workflows/nn-prices.yml."""
import json, sys, urllib.request

API = 'https://www.nnhellas.gr/API/NNChartsAPI/Charts/GetUnitLinkedDailyPrices'
OUT = 'assets/data/nn-prices.json'

req = urllib.request.Request(API, headers={
    'User-Agent': 'Mozilla/5.0 (stefanos-papadakis.gr daily price sync)',
    'Accept': 'application/json',
    'Referer': 'https://www.nnhellas.gr/unit-linked-hmerhsio-deltio-timwn'})
with urllib.request.urlopen(req, timeout=60) as r:
    data = json.load(r)

cat = next((c for c in data if c.get('Cat_ID') == 100), None)
rows = (cat or {}).get('UnitLinkedDailyPrices') or []
if len(rows) < 5:
    sys.exit('Unexpected response: Accelerator+/Single Flex funds not found')
rows.sort(key=lambda p: p.get('DisplaySeq', 0))
out = {
    'date': max(p['Date'] for p in rows)[:10],
    'source': 'https://www.nnhellas.gr/unit-linked-hmerhsio-deltio-timwn',
    'funds': [{'name': p['Name_Gr'].strip(), 'nav': p['NAV'], 'd1': p['PrevChange'],
               'ytd': p['YTDChange'], 'aum': p['AUM']} for p in rows],
}
for f in out['funds']:
    if not isinstance(f['nav'], (int, float)) or f['nav'] <= 0:
        sys.exit('Invalid price for ' + f['name'])

try:
    old = json.load(open(OUT, encoding='utf-8'))
except Exception:
    old = None
if old == out:
    print('No change', out['date']); sys.exit(0)
with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print('Updated prices for', out['date'])
