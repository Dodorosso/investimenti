"""Scarica da justETF i prezzi in euro (dividendi compresi) degli ETF in etf.json e scrive prezzi.json.
Se un ETF non risponde restano i suoi prezzi precedenti."""
import json,pathlib,sys,urllib.request,datetime
from concurrent.futures import ThreadPoolExecutor
B=pathlib.Path(__file__).parent
etf=json.loads((B/'etf.json').read_text());out=B/'prezzi.json'
old=json.loads(out.read_text()) if out.exists() else {}
oggi=datetime.date.today().isoformat()
def get(i):
    u=f'https://www.justetf.com/api/etfs/{i}/performance-chart?locale=en&currency=EUR&valuesType=MARKET_VALUE&reduceData=false&includeDividends=true&features=DIVIDENDS&dateFrom=2018-01-01&dateTo={oggi}'
    for _ in range(2):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'}),timeout=25))
            p=[[x['date'],x['value']['raw']] for x in j['series'] if x['value']['raw']>0 and datetime.date.fromisoformat(x['date']).weekday()<5]
            if len(p)<2: raise ValueError('serie vuota')
            return i,{'name':etf[i],'last':[j['latestQuoteDate'],j['latestQuote']['raw']],'points':p}
        except Exception as e: err=e
    print('ERRORE',i,etf[i],err,file=sys.stderr);return i,None
with ThreadPoolExecutor(3) as ex: res=dict(ex.map(get,etf))
new={i:r or old.get(i) for i,r in res.items()};new={i:r for i,r in new.items() if r}
ok=sum(bool(r) for r in res.values());print(ok,'su',len(etf),'aggiornati')
if ok: out.write_text(json.dumps(new,ensure_ascii=False,separators=(',',':')))
sys.exit(0 if ok>=len(etf)/2 else 1)
