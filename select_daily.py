import json,datetime as dt,re,subprocess,os,concurrent.futures as cf
from pathlib import Path
today=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
day=str(today+dt.timedelta(days=int(os.getenv('OFFSET','1'))))
feed=json.load(open('feed.json'))
china=json.load(open('china.json'))
if any(x['day']==day for x in feed):
 print(day,'already prepared');quit()
def get(u,cache=None):
 if cache and os.getenv('LOCAL') and Path(cache).exists():return Path(cache).read_bytes()
 return subprocess.check_output(['curl','-fsL','--max-time','22','--retry','1','-A','Mozilla/5.0',u],stderr=subprocess.DEVNULL)
def keys(r):
 l=r['link'];p=r['photo'].split('?')[0].split('/')[-1].split('_')[0]
 if 'alibaba.com/' in l:return {l,p,l.split('_')[-1],l.split('/')[-1].split('_')[0].lower()}
 slug=re.sub('^(outdoor-indoor-|indoor-|outdoor-)','',l.split('/')[-1])
 return {l,p,'-'.join(slug.split('-')[:2]),'family-'+slug.split('-')[0]}
seen={'62313228216.html', '10000048620110.html', '1601409213822.html', '1602019460010.html', '1602015186529.html'}
for r in china+[r for x in feed for r in x['rows']]:seen.update(keys(r))
def classify(s):
 for pat,k in [('paisley','佩斯利'),('mandala|medallion','团花'),('tropic|palm','热带叶'),('leaves|leaf|botanic|foliage','枝叶'),('flor|flower|blossom|daisy|rose|peony|bloom','花卉'),('strip[eiy]','多色条纹'),('gingham|plaid|checkered','方格'),('polka','波点'),('ikat|geometric|trellis|lattice|diamond','连环格')]:
  if re.search(pat,s.lower()):return k
def source(t):
 try:
  if isinstance(t,int):
   for z in json.loads(get('https://pillowperfect.com/collections/all/products.json?limit=250&page='+str(t),'pj'+(str(t) if t>1 else '')))['products']:
    h=z['handle'];k=classify(h+' '+z['body_html'][:420])
    if not k or not z['images'] or not re.search('chair-cushion|seat-cushion|throw-pillow|floor-pillow|chaise-lounge',h):continue
    p=z['images'][0]['src'].replace('https://cdn.shopify.com/s/files/1/0338/8509/4023/','https://pillowperfect.com/cdn/shop/')
    if p.startswith('https://pillowperfect.com/cdn/shop/'):yield dict(link='https://pillowperfect.com/products/'+h,photo=p,product='椅垫' if 'chair-cushion' in h else '坐垫' if 'seat-cushion' in h else '躺椅垫' if 'chaise' in h else '蒲团' if 'floor-pillow' in h else '抱枕',kind=k)
  else:
   s=get('https://www.alibaba.com/wholesale/'+t+'.html','wh'+str(queries.index(t))).decode()
   for z in json.JSONDecoder().raw_decode(s.split('"products":{"items":')[1])[0]:
    h=z['title'].lower();k=classify(h);l=z['url'].split('?')[0];p=z['image']
    if not k or z['supplier'].get('country')!='CN' or not re.search('cushion|pillow|chair pad',h) or re.search('plush|shape|pumpkin|rabbit|velvet|cute|backrest|stuffed|tatami|fur |kawaii|doll|petal|toy|diaper|gel |fabric by|solid color|pet bed|mold|neck pillow|stuffed|knot |insert only',h):continue
    if l.startswith('https://www.alibaba.com/product-detail/') and p.startswith('https://s.alicdn.com/') and str(z['id']) in l:yield dict(link=l,photo=p,product='椅垫' if 'chair' in h else '坐垫' if 'seat' in h else '抱枕套' if 'cover' in h else '抱枕',kind=k)
 except Exception:print('source unavailable',t)
queries='floral-chair-cushion printed-chair-cushion printed-chair-pads floral-cushion-cover printed-seat-cushion outdoor-chair-cushions floral-pillow-cover botanical-cushion-cover striped-cushion-cover boho-chair-cushion flower-seat-cushion jacquard-cushion-cover outdoor-seat-cushions printed-cushion-cover leaf-print-cushion cotton-chair-pads patterned-chair-pads tropical-cushion-cover paisley-cushion-cover geometric-cushion-cover plaid-cushion-cover embroidered-floral-pillow-cover'.split()
def valid(r):
 try:
  b=get(r['photo'])
  return 3000<len(b)<1200000 and (b.startswith((b'\xff\xd8',b'\x89PNG')) or b[8:12]==b'WEBP')
 except Exception:return False
out=[]
with cf.ThreadPoolExecutor(6) as pool:
 for group in [queries,list(range(1,14))]:
  ready=[]
  for i in range(0,len(group),6):
   options=[r for batch in pool.map(lambda t:list(source(t)),group[i:i+6]) for r in batch]
   options.sort(key=lambda r:r['product'] not in ('椅垫','坐垫'))
   pending=[]
   for r in options:
    if keys(r)&seen:continue
    pending.append(r);seen.update(keys(r))
   for j in range(0,len(pending),24):
    chunk=pending[j:j+24]
    ready.extend(r for r,ok in zip(chunk,pool.map(valid,chunk)) if ok)
    if len(ready)>=20:break
   if len(ready)>=20:break
  print(day,group[0],len(ready),flush=True)
  out.extend(ready[:20])
if len(out)!=40:raise SystemExit('Incomplete batch; retry without replacing history')
feed.append(dict(day=day,rows=out))
Path('feed.json').write_text(json.dumps(feed,ensure_ascii=False,separators=(',',':')))
