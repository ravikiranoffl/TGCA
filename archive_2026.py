from bs4 import BeautifulSoup
import requests,concurrent.futures
urls = [
'https://indianexpress.com/archive/2026/11/07/',
'https://www.theguardian.com/world/2026/nov/07/all',
'https://www.theguardian.com/technology/2026/nov/07/all',
'https://en.wikipedia.org/wiki/Portal:Current_events/November_2026',
'https://telanganatoday.com/2026/11/07',
'https://www.thehindu.com/archive/web/2026/11/07/',
'https://www.goodreturns.in/gold-rates/hyderabad.html',
'https://www.goldpriceindia.com/gold-price-hyderabad-november-2026.php',
'https://www.thehansindia.com/archives/2026/11/07',
'https://www.onthisday.com/day/november/7',
'https://api.frankfurter.dev/v1/2026-11-06?base=USD&symbols=INR,EUR',
'https://www.ndtv.com/archives/news/2026-11-07',
'https://www.newindianexpress.com/archive/2026/11/07',
'https://www.deccanchronicle.com/archives/2026/11/07',
'https://www.theguardian.com/science/2026/nov/07/all',
'https://www.drikpanchang.com/history/indian-history.html?date=07/11/2026']
def check(url):
 try:
  r=requests.get(url,timeout=15)
  s=BeautifulSoup(r.content,'html.parser')
  links=[(a.get_text(' ',strip=True)[:85],a.get('href','')[:115]) for a in s.select('a') if len(a.get_text(' ',strip=True))>45]
  print('RESULT',url,r.status_code,r.url,len(r.content),str(s.title)[:120],len(links),links[:2],(s.get_text(' ',strip=True)[:160] if not links else ''))
 except Exception as e: print(url,str(e)[:130])
with concurrent.futures.ThreadPoolExecutor(8) as pool: list(pool.map(check,urls))
