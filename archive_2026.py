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


def wiki(month):
    url='https://en.wikipedia.org/wiki/Portal:Current_events/'+month+'_2026'
    s=BeautifulSoup(get(url).content,'html.parser')
    result=[]
    for item in s.select('.current-events-content, .description, .current-events-main, .vevent, .current-events, .mw-parser-output'):
        result.append([str(item.attrs)[:200],item.get_text(' ',strip=True)[:80]])
    print('WIKI',month,result[:6])
    body=s.select_one('.mw-parser-output')
    emit(month,str(body))
def wp(host):
    url=f'https://{host}/wp-json/wp/v2/posts?after=2026-11-01T00:00:00&before=2026-12-16T00:00:00&per_page=100&_fields=date,link,title&orderby=date&order=asc'
    data=[]
    for i in range(1,65):
        r=get(url+'&page='+str(i))
        data.extend([[x['date'][:10],x['link'],BeautifulSoup(x['title']['rendered'],'html.parser').get_text()] for x in r.json()])
        emit(host+str(i),data[-len(r.json()):])
        if i>=int(r.headers['X-WP-TotalPages']):break
        time.sleep(1.3)
    print('POSTS',host,len(data))
def index(url):
    r=get(url)
    print('INDEX',url,r.url,' '.join(r.text[:320].split()),re.findall('<loc>(.*?)</loc>',r.text)[:2])
def wrap(fn,a):
    try:fn(a)
    except Exception as e:print('ERR',a,str(e)[:130])
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    for mo in ['November','December']:pool.submit(wrap,wiki,mo)
    for host in ['hyderabadmail.com','telanganatoday.com','www.telugu360.com','www.gulte.com']:pool.submit(wrap,wp,host)
    for url in ['https://www.aljazeera.com/sitemap.xml','https://www.newindianexpress.com/sitemap.xml','https://www.hindustantimes.com/sitemap.xml','https://www.indiatoday.in/sitemap.xml','https://www.thenewsminute.com/sitemap.xml','https://www.thehindu.com/sitemap.xml','https://telanganatoday.com/sitemap_index.xml','https://www.deccanherald.com/sitemap.xml','https://timesofindia.indiatimes.com/archives/date-2026,month-11.cms','https://www.business-standard.com/sitemap.xml','https://www.sciencedaily.com/releases/2026/11/','https://www.sciencenews.org/sitemap_index.xml']:pool.submit(wrap,index,url)
