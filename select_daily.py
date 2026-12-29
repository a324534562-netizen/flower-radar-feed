import json,datetime as dt,re,subprocess,os,concurrent.futures as cf
from pathlib import Path
today=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()

feed=json.load(open('feed.json'))
# Always fill the current Beijing issue before preparing tomorrow.
offset=int(os.getenv('OFFSET',str(int(any(x['day']==str(today) for x in feed)))))
day=str(today+dt.timedelta(days=offset))
china=json.load(open('china.json'))
if any(x['day']==day for x in feed):
 print(day,'already prepared');quit()
def get(u,cache=None):
 if cache and os.getenv('LOCAL') and Path(cache).exists():return Path(cache).read_bytes()
 return subprocess.check_output(['curl','-fsL','--max-time','22','--retry','1','-A','Mozilla/5.0',u],stderr=subprocess.DEVNULL)
def keys(r):
 l=r['link'];p=r['photo'].split('?')[0].split('/')[-1].split('_')[0]
 if 'detail.1688.com/' in l or 'detail.tmall.com/' in l:return {l,p}
 if 'alibaba.com/' in l:return {l,p,l.split('_')[-1],l.split('/')[-1].split('_')[0].lower()}
 slug=re.sub('^(outdoor-indoor-|indoor-|outdoor-)','',l.split('/')[-1])
 return {l,p,'-'.join(slug.split('-')[:2]),'family-'+slug.split('-')[0]}
seen={'62313228216.html', '10000048620110.html', '1601409213822.html', '1602019460010.html', '1602015186529.html'}
for r in china+[r for x in feed for r in x['rows']]:seen.update(keys(r))
seen.update(['O1CN01sY7Y25HKilE2XrKe', 'O1CN01tCC5Bv00JOJ3thOC', 'O1CN01wcKl3Y1OUlz0lkRxB', 'b0gfrod2lsedf44nmstb.jpg', 'bee9iuaaceainexe6cuh.jpg', 'daesznmiszoiiiqnwdtw', 'fa1q1fsakou3t0ud0ixo.jpg', 'family-pure', 'family-radiance', 'family-round', 'family-solar', 'family-speedy', 'family-sunburst', 'family-tory', 'family-veranda', 'https://detail.1688.com/offer/1103868127353.html', 'https://detail.1688.com/offer/768432148444.html', 'https://detail.1688.com/offer/998059892420.html', 'https://pillowperfect.com/products/indoor-speedy-koi-speedy-koi-orange-16-5-inch-throw-pillow-16-5-in-l-x-16-5-in-w-x-5-in-d', 'https://pillowperfect.com/products/outdoor-indoor-radiance-pool-blue-44-blown-bench-44-in-l-x-18-in-w-x-5-in-d', 'https://pillowperfect.com/products/outdoor-indoor-sunburst-pool-blue-16-5-inch-throw-pillow-16-5-in-l-x-16-5-in-w-x-5-in-d', 'https://pillowperfect.com/products/outdoor-indoor-tory-denim-blue-rounded-corners-chair-cushion-40-5-in-l-x-21-in-w-x-3-in-d', 'https://pillowperfect.com/products/pure-shock-16-5-inch-throw-pillow', 'https://pillowperfect.com/products/round-pleated-velvet-14-inch-pillow-red', 'https://pillowperfect.com/products/solar-linen-chaise-lounge-cushion', 'https://pillowperfect.com/products/veranda-turquoise-rounded-corners-chair-cushion', 'pure-shock', 'radiance-pool', 'round-pleated', 'rtgujcrevqwhuphcwmqh.jpg', 'solar-linen', 'speedy-koi', 'sunburst-pool', 'tns14tejwdt34kjlcgun.jpg', 'tory-denim', 'veranda-turquoise', 'wd27hs56lucifeinrza1.jpg', 'xtb5wwkcc2ijoq99in4v.jpg'])
def classify(s):
 # Broader, still product-pattern-specific vocabulary: do not reject a relevant
 # home-textile item just because its pattern name is less common.
 for pat,k in [
  ('snowflake|gingham|checker-board|check-please|quatrefoil|zig-zag|chevron|lines-dots|star[s-]|hearts|triangles|argyle|herringbone','几何'),
  ('paisley','佩斯利'),('mandala|medallion|damask|ornamental','团花'),
  ('tropic|palm|tropical','热带叶'),
  ('leaves|leaf|botanic|foliage|vine|scroll|garden','枝叶'),
  ('flor|flower|blossom|daisy|rose|peony|bloom|sunflower|butterfly|bird','花卉'),
  ('strip[eiy]','多色条纹'),('gingham|plaid|checkered|check-pattern','方格'),
  ('polka|dot-pattern','波点'),
  ('solid|woven|texture|linen|slub|velvet|chenille|tweed|boucle|jacquard','织纹'),('pumpkin|santa|christmas|holiday|crab|deer|fish|embroider|sequin|starfish|coral|octopus|owl|witch|turkey|halloween|festive|thanksgiving|nautical','主题纹样'),('ikat|geometric|trellis|lattice|diamond|abstract|tribal','连环格')
 ]:
  if re.search(pat,s.lower()):return k
def source(t):
 try:
  if isinstance(t,int):
   for z in json.loads(get('https://pillowperfect.com/collections/all/products.json?limit=250&page='+str(t),'pj'+(str(t) if t>1 else '')))['products']:
    h=z['handle'];k=classify(h+' '+(z.get('body_html') or '')[:900])
    if not k or not z['images'] or not re.search('chair-cushion|seat-cushion|throw-pillow|lumbar-pillow|floor-pillow|bench-cushion|loveseat-cushion|rocking-chair-pad|seat-pad|chaise-lounge',h):continue
    p=z['images'][0]['src'].replace('https://cdn.shopify.com/s/files/1/0338/8509/4023/','https://pillowperfect.com/cdn/shop/')
    if p.startswith('https://pillowperfect.com/cdn/shop/'):yield dict(link='https://pillowperfect.com/products/'+h,photo=p,product='长垫' if re.search('bench-cushion|loveseat-cushion',h) else '椅垫' if re.search('chair-cushion|rocking-chair-pad',h) else '坐垫' if re.search('seat-cushion|seat-pad',h) else '躺椅垫' if 'chaise' in h else '蒲团' if 'floor-pillow' in h else '抱枕',kind=k)
 except Exception:print('source unavailable',t)
def valid(r):
 try:
  b=get(r['photo'])
  return 3000<len(b)<4500000 and (b.startswith((b'\xff\xd8',b'\x89PNG')) or b[8:12]==b'WEBP')
 except Exception:return False
from domestic import domestic
history_keys=seen.copy()
out=domestic(get,day,seen,keys,valid)
if len(out)<20:
 import time
 print("Domestic shortfall, retrying with a different search order",flush=True)
 time.sleep(5)
 retry_seen=set().union(*(keys(r) for r in out))
 # Keep historical exclusions, retry products whose image was unavailable.
 retry_seen.update(history_keys)
 out.extend(domestic(get,day,retry_seen,keys,valid,retry=True)[:20-len(out)])
cn_count=len(out)
print(day,'China',cn_count,'/20',flush=True)
with cf.ThreadPoolExecutor(6) as pool:
 for group in [list(range(1,14))]:
  from overseas import discover, motif
  ready=discover(day,seen,keys,valid)
  print('Verified multi-store items',len(ready),flush=True)
  primary_count=len(ready)
  limit=min(20,primary_count+4)
  for i in range(0,len(group),6):
   if len(ready)>=limit:break
   options=[r for batch in pool.map(lambda t:list(source(t)),group[i:i+6]) for r in batch]
   options.sort(key=lambda r:r['product'] not in ('椅垫','坐垫'))
   pending=[]
   for r in options:
    if keys(r)&seen or not motif(r['link'].split('/')[-1]):continue
    pending.append(r);seen.update(keys(r))
   for j in range(0,len(pending),24):
    chunk=pending[j:j+24]
    ready.extend(r for r,ok in zip(chunk,pool.map(valid,chunk)) if ok)
    if len(ready)>=limit:break
   if len(ready)>=limit:break
  # The Shopify JSON endpoint can return only a small subset when its
  # pagination or catalog response changes. Fall back to the same public
  # best-selling collection pages used by the daily archive, then verify every
  # image with valid() before accepting it.
  if len(ready)<limit:
   for page in range(1,14):
    try:
     u='https://pillowperfect.com/collections/all?sort_by=best-selling' if page==1 else 'https://pillowperfect.com/collections/all?page='+str(page)+'&sort_by=best-selling'
     html_page=get(u)
     for block in html_page.decode('utf-8','replace').split('class="product-loop-title"')[:-1]:
      imgs=re.findall(r'<img data-src="//pillowperfect.com/cdn/shop/([^"]+)" alt="([^"]+)" class="img-responsive main',block)
      slugs=re.findall(r'href="/products/([a-z0-9-]+)\?view=quickview',block)
      if not imgs or not slugs:continue
      slug=slugs[-1]; image_path,alt=imgs[-1]
      if not re.search('chair-cushion|seat-cushion|throw-pillow|lumbar-pillow|floor-pillow|bench-cushion|loveseat-cushion|rocking-chair-pad|seat-pad|chaise-lounge',slug):continue
      kind=classify(slug+' '+alt)
      if not kind or not motif(slug+" "+alt):continue
      r=dict(link='https://pillowperfect.com/products/'+slug,photo='https://pillowperfect.com/cdn/shop/'+image_path,product='长垫' if re.search('bench-cushion|loveseat-cushion',slug) else '椅垫' if re.search('chair-cushion|rocking-chair-pad',slug) else '坐垫' if re.search('seat-cushion|seat-pad',slug) else '躺椅垫' if 'chaise' in slug else '蒲团' if 'floor-pillow' in slug else '抱枕',kind=kind)
      if keys(r)&seen:continue
      seen.update(keys(r))
      if valid(r):ready.append(r)
      if len(ready)>=limit:break
     if len(ready)>=limit:break
    except Exception as e:
     print('collection fallback unavailable',page,type(e).__name__,flush=True)
  print(day,group[0],len(ready),flush=True)
  out.extend(ready[:limit])
if not out:
 raise SystemExit(f'::error::{day} no verified items. Retain history and retry.')
print(f'{day} selected: China {cn_count}/20, overseas {len(out)-cn_count}/20')
feed.append(dict(day=day,rows=out))
Path('feed.json').write_text(json.dumps(feed,ensure_ascii=False,separators=(',',':')))
