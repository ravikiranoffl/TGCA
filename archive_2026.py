from bs4 import BeautifulSoup
import requests, concurrent.futures, datetime as dt, json, gzip, base64, re, time, threading
from urllib.parse import urljoin, urlsplit
start = dt.date(2026,11,1)
days = [start + dt.timedelta(days=i) for i in range(45)]
headers={'User-Agent':'TGCAArchive/1.0 (https://github.com/ravikiranoffl/TGCA; historical editions)'}
def get(url):
    r=requests.get(url,headers=headers,timeout=18)
    r.raise_for_status()
    return r

def emit(label,obj):
    data=base64.b64encode(gzip.compress(json.dumps(obj,ensure_ascii=False).encode())).decode()
    for i in range(0,len(data),5000):
        print('DATA',label,i,data[i:i+5000])


for code in ['DCOILBRENTEU','SP500','DGS10','DCOILWTICO']:
    try:
        r=get('https://fred.stlouisfed.org/graph/fredgraph.csv?id='+code+'&cosd=2026-10-29&coed=2026-12-15')
        emit(code,r.text[-2000:])
    except Exception as e: print('ERR',code,e)
try:
    s=BeautifulSoup(get('https://apod.nasa.gov/apod/archivepix.html').content,'html.parser')
    emit('nasa',[[a['href'],a.get_text(strip=True)] for a in s.select('a[href^="ap261"]')])
except Exception as e:print('ERR',e)
for month in ['11','12']:
    try:
        s=BeautifulSoup(get('https://www.sciencedaily.com/releases/2026/'+month+'/').content,'html.parser')
        articles=[a['href'] for a in s.select('a[href]') if re.match(r'261[12][0-9]+.htm',a['href'])]
        print('FOUND',len(articles),articles[:2])
        if not articles: print(str(s)[:450])
        data={}
        for path in articles:
            if path[:6] in data or path[:6]>'261215': continue
            url='https://www.sciencedaily.com/releases/2026/'+month+'/'+path
            page=BeautifulSoup(get(url).content,'html.parser')
            data[path[:6]]=[url,page.title.get_text(),page.select_one('meta[name="description"]')['content'] if page.select_one('meta[name="description"]') else '',page.get_text(' ',strip=True).split('Date:')[-1][:85]]
            time.sleep(1)
        emit('discover'+month,data)
    except Exception as e:print('ERR',e)
