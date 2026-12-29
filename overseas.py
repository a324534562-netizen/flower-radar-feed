"""Public product catalogs only. Do not publish search results or social posts."""
import concurrent.futures as cf,html,json,re,subprocess,datetime
from urllib.parse import urljoin,urlsplit
SHOPS={'www.thepillowcollection.com':'The Pillow Collection','www.hofdeco.com':'Hofdeco','www.pillowdecor.com':'Pillow Decor','www.mcgeeandco.com':'McGee & Co.','www.loomdecor.com':'Loom Decor','www.porterlanehome.com':'Porter Lane Home','www.pillowpia.com':'Pillowpia','www.purehomeandliving.com':'Pure Home + Living','www.pillowsanddecor.com':'Pillows and Decor'}
SHOPS.update({'www.levtexhome.com':'Levtex Home','www.linensandhutch.com':'Linens & Hutch','www.lushdecor.com':'Lush Décor','www.annieselke.com':'Annie Selke','www.kipandco.com.au':'Kip&Co','www.townandcountryliving.com':'Town & Country Living','www.bedthreads.com':'Bed Threads','www.johnrobshaw.com':'John Robshaw','www.blockshoptextiles.com':'Block Shop Textiles','www.homemonde.in':'Homemonde','www.indianselections.com':'Indian Selections'})
RETAIL={
 'www.etsy.com':('Etsy','i.etsystatic.com','/listing/','/market/block_print_pillow'),
 'www.wayfair.com':('Wayfair','assets.wfcdn.com','/pdp/','/keyword.php?keyword=floral+throw+pillows'),
 'www.walmart.com':('Walmart','i5.walmartimages.com','/ip/','/search?q=floral+throw+pillows'),
 'www.target.com':('Target','target.scene7.com','/p/','/s?searchTerm=floral+throw+pillow'),
 'www.amazon.com':('Amazon','m.media-amazon.com','/dp/','/s?k=floral+outdoor+cushion'),
 'www.potterybarn.com':('Pottery Barn','assets.pbimgs.com','/products/','/shop/accessories-decor/outdoor-pillows/')}
def fetch(url):
 return subprocess.check_output(['curl','-fsSL','--proto','=https','--max-time','9','--max-filesize','9000000',url],stderr=subprocess.DEVNULL).decode('utf-8','replace')
def motif(s):
 s=s.lower().replace('-',' ')
 if re.search(r'\b(solid|plain|insert|plush|monogram|personalized|custom|knit|textured|velvet|pillow set|embroidered|embroidery)\b',s):return
 for p,k in [('flor(al|al[s]?|a)|flower|peony|daisy|hydrangea|tulip|chrysanthemum|poppy','花卉'),('botanic|leaves|leaf|foliage|fern|palm|tropical','枝叶'),('paisley','佩斯利'),('medallion|damask','团花'),('toile|chinoiserie|block print|printed|watercolor|batik','印花'),('butterfl|birds?|peacock','动物'),('quatrefoil|geometric|ikat|trellis|gingham|chevron|plaid|checkered|stripe','几何')]:
  if re.search(r'\b(?:'+p+')',s):return k
CATEGORIES=[
 ('chair pad|chair cushion|seat pad|seat cushion|bench cushion|outdoor cushion','椅垫'),
 ('floor pillow|floor cushion|pouf','蒲团'),('sofa cover|sofa throw|couch cover|slipcover','沙发巾'),
 ('shower curtain','浴帘'),('curtain|drapery|valance|window panel','窗帘'),
 ('napkin','餐巾'),('tablecloth|table cloth|table linen','桌布'),('table runner','桌旗'),('towel|bath sheet','毛巾'),
 ('pillowcase|pillow case|sham','枕套'),('duvet|comforter|bedspread|bedding|quilt|sheet set|coverlet','床品'),
 ('throw blanket|blanket|throw$','盖毯'),('rug|bath mat','地毯'),
 ('pillow cover|cushion cover','抱枕套'),('cushion|pillow|bolster','抱枕')]
def product(title):
 title=title.lower().replace('-',' ')
 return next((name for pattern,name in CATEGORIES if re.search(r'\b(?:'+pattern+r')s?\b',title)),None)
def row(link,photo,title,k):
 category=product(title)
 if not k or not category:return
 return dict(link=link,photo=photo,kind=k,product=category)
def image_ok(host,p):
 u=urlsplit(p)
 return u.scheme=='https' and u.netloc==(RETAIL[host][1] if host in RETAIL else 'cdn.shopify.com') and (host in RETAIL or u.path.startswith('/s/files/'))
def catalog(host,day):
 root='https://'+host
 rows=[]
 if host in SHOPS:
  for x in json.loads(fetch(root+'/products.json?limit=250'))['products']:
   title=x['title'];slug=x['handle']
   if not re.fullmatch('[a-zA-Z0-9_-]+',slug) or not x['images']:continue
   p=x['images'][0]['src']
   k=motif(title+' '+slug)
   if k=='几何' and product(title) in ('毛巾','枕套'):continue
   if not k and not re.search('sheet set|towel',title,re.I) and not re.search('solid|plain|knit|custom|insert|embroider|plush|monogram|textured|velvet|pillow set',title,re.I):
    k=motif(' '.join(tag for tag in x['tags'] if len(tag)<45 and not tag.startswith('palette-')))
   if re.search(r'template|ottoman|bench-seat-furniture',slug):continue
   r=row(root+'/products/'+slug,p,title+' '+x['product_type'],k)
   if r and image_ok(host,p):rows.append(r)
 else:
  _,_,part,query=RETAIL[host]
  page=fetch(root+query).replace('\\u002F','/')
  urls={}
  for path in re.findall(r'href=["\x27]([^"\x27]+)',page):
   link=urljoin(root,html.unescape(path)).split('?')[0].split('#')[0]
   if urlsplit(link).netloc!=host or part not in link or not re.fullmatch(r'https://[\w.-]+/[\w./%-]+',link):continue
   if not product(link) or not motif(link):continue
   urls[link]=None
  for link in list(urls)[:8]:
   try:
    doc=fetch(link)
    meta={}
    for tag in re.findall('<meta [^>]+>',doc,re.I):
     attrs=dict(re.findall(r'(property|content)="([^"]+)"',tag))
     if 'property' in attrs:meta[attrs['property']]=html.unescape(attrs.get('content',''))
    title=meta['og:title'];p=meta['og:image']
    r=row(link,p,title,motif(title))
    if r and image_ok(host,p):rows.append(r)
    if len(rows)>=4:break
   except (KeyError,ValueError,subprocess.SubprocessError):continue
 if rows:
  shift=day%len(rows);rows=rows[shift:]+rows[:shift]
  rows.sort(key=lambda r:(r['kind']=='几何',r['product'] in ('抱枕','抱枕套'),r['product']!='椅垫'))
 return rows
def discover(day,seen,keys,valid):
 brands=list(SHOPS)
 start=datetime.date.fromisoformat(day).toordinal()%len(brands)
 hosts=list(RETAIL)+brands[start:]+brands[:start]
 def read(h):
  try:return catalog(h,datetime.date.fromisoformat(day).toordinal())
  except Exception as e:
   print(h,'unavailable',type(e).__name__);return []
 result=[];counts=dict.fromkeys(hosts,0)
 with cf.ThreadPoolExecutor(6) as pool:
  batches=dict(zip(hosts,pool.map(read,hosts)))
  for h,rows in batches.items():print(h,'pattern candidates',len(rows))
  for _ in range(10):
   group=[]
   for h,rows in batches.items():
    if counts[h]>=4:continue
    while rows:
     item=rows.pop(0)
     if item['product'] in ('抱枕','抱枕套') and sum(x['product'] in ('抱枕','抱枕套') for x in result)>=8:continue
     if not keys(item)&seen:
      group.append((h,item));break
   if not group:break
   for (h,r),ok in zip(group,pool.map(valid,[r for h,r in group])):
    if ok and (r['product'] not in ('抱枕','抱枕套') or sum(x['product'] in ('抱枕','抱枕套') for x in result)<8) and (r['kind']!='几何' or sum(x['kind']=='几何' for x in result)<3) and not keys(r)&seen:
     result.append(r);counts[h]+=1;seen.update(keys(r))
     if len(result)==20:return result
 return result
