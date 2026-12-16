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


def events(month):
    url='https://en.wikipedia.org/wiki/Portal:Current_events/'+month+'_2026'
    s=BeautifulSoup(get(url).content,'html.parser')
    result={}
    for day in s.select('.current-events-main'):
        data=[]
        for li in day.select('.current-events-content li'):
            links=[a['href'] for a in li.select('a.external[href]') if a['href'].startswith('https://')]
            if links and not li.find('ul'):
                for a in li.select('a.external'):a.decompose()
                data.append([' '.join(li.get_text().split()),links[0]])
        result[day['id']]=data
    emit(month,result)
for month in ['November','December']:events(month)
for month in ['11','12']:
    s=BeautifulSoup(get('https://www.sciencedaily.com/releases/2026/'+month+'/').content,'html.parser')
    print('SCI',str(s.title),str(s.select('a[href*="/releases/2026/"]')[:2])[:350])
    emit('sci'+month,[[a['href'],a.get_text(strip=True)] for a in s.select('a[href*="/releases/2026/"]')])
