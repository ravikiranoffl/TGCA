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

def collect(job):
    d,src=job
    date=d.strftime('%Y/%m/%d')
    gdate=d.strftime('%Y/%b/%d').lower()
    url={'ie':f'https://indianexpress.com/archive/{date}/',
         'tt':f'https://telanganatoday.com/{date}',
         'ap':f'https://www.telugu360.com/{date}/',
         'hist':f'https://en.wikipedia.org/wiki/{d.strftime("%B")}_{d.day}',
         'tn':f'https://www.thenewsminute.com/archive/{date}',
         'ie2':f'https://indianexpress.com/archive/{date}/page/2/',
         'ap2':f'https://www.gulte.com/{date}/'}.get(src,f'https://www.theguardian.com/{src}/{gdate}/all')
    r=get(url)
    s=BeautifulSoup(r.content,'html.parser')
    if src=='hist':
        el=s.find(id='Events')
        if not el:return []
        ul=el.find_next('ul')
        items=[li.get_text(' ',strip=True) for li in ul.select('li')]
        return [p[:450] for p in items if re.search(r'India|Delhi|Hyderabad|Bombay|Bengal|Mumbai|British Raj',p)]+[p[:330] for p in items[-12:]]
    result={}
    for a in s.select('a[href]'):
        link=urljoin(r.url,a['href']).split('#')[0].split('?')[0]
        title=' '.join(a.get_text(' ',strip=True).split())
        if len(title)<24 or len(title)>240 or link in result or urlsplit(link).netloc!=urlsplit(r.url).netloc:continue
        if src.startswith('ie') and '/article/' not in link:continue
        if 'guardian.com' in url and '/'+gdate+'/' not in link:continue
        container=a.find_parent(['article','li']) or a.parent.parent
        if d==days[6] and len(result)==0:
            print('SAMPLE',src,str(s.title)[:95],r.url,str(container)[:490],str(a.parent)[:230])
        result[link]=title
    return list(result.items())[:80]

def run(src):
    data={}
    for d in days if src not in ('tn','ie2','ap2') else days[6:7]:
        try:
            data[str(d)]=collect((d,src))
        except Exception as e:
            print('FAIL',src,d,str(e)[:95])
            if '403' in str(e) or '429' in str(e) or '404' in str(e) and len(data)==0:break
        time.sleep(0.5)
    print('COUNT',src,len(data),sum(map(len,data.values())))
    emit(src,data)

def aux():
    for name,url in [('rates','https://api.frankfurter.dev/v1/2026-10-30..2026-12-15?base=USD&symbols=INR,EUR,JPY,GBP'),('gold','https://indgold.com/hyderabad-gold-rate-november-2026.htm'),('wiki','https://en.wikipedia.org/wiki/Portal:Current_events/November_2026'),('dec','https://en.wikipedia.org/wiki/Portal:Current_events/December_2026'),('prices','https://www.gold.org/goldhub/data/gold-prices'),('gold2','https://www.goodreturns.in/gold-rates/hyderabad/html')]:
        try:
            r=get(url)
            if name=='rates':emit(name,r.json());continue
            s=BeautifulSoup(r.content,'html.parser')
            print('AUX',name,r.url,str(s.title)[:100],s.get_text(' ',strip=True)[:290])
            if name in ('wiki','dec'):
                events={x.get('id'):x.get_text(' ',strip=True)[:12000] for x in s.select('[id^="2026-"]') if len(x.get_text())>160}
                print('EVENTS',name,len(events))
                emit(name,events)
            if name=='gold':emit(name,[str(x) for x in s.select('script') if '2026' in str(x)])
        except Exception as e:print('ERR',name,str(e)[:125])

with concurrent.futures.ThreadPoolExecutor(7) as pool:
    f=pool.submit(aux)
    list(pool.map(run,['ie','tt','ap','world','hist','tn','ie2','ap2','technology','science','business','environment','global-development','us-news']))
    f.result()
