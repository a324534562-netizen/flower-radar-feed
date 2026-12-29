import re,json,html,urllib.parse as url,concurrent.futures as cf
def classify_cn(title):
 if re.search('纯色|材料包|编织|手工|防晒|罩布|沙发罩|毛线|汽车|兔子|蕾丝|马桶|钩针|刺绣材料|花形|仿真花|无图案|卡通|凝胶|加热|电热|汽车|车载|充气|痔疮|增高|骑行|宠物|地垫|瑜伽|定制logo|毛绒玩具|护腰|靠背一体|沙发套|餐垫|南瓜|异形|花朵形|花瓣形|花型坐垫',title,re.I):return
 product=next((k for pat,k in [('椅垫|椅子垫|餐椅|椅子坐垫|凳垫','椅垫'),('沙发垫','沙发垫'),('座垫|坐垫','坐垫'),('枕套|靠垫套','抱枕套'),('抱枕|靠垫','抱枕'),('蒲团','蒲团'),('沙发巾|沙发盖布','沙发巾'),('窗帘|窗纱','窗帘'),('被套|床单|四件套|床罩|床笠','床品'),('桌布|台布','桌布'),('桌旗','桌旗'),('盖毯|毛毯|薄毯','盖毯'),('浴帘','浴帘'),('浴巾|毛巾','毛巾')] if re.search(pat,title)),None)
 kind=next((k for pat,k in [('条纹|条格|竖条|横条|波浪纹|人字纹','多色条纹'),('格子|方格|格纹|棋盘格|千鸟格|格仔|格布','方格'),('波点','波点'),('团花|曼陀罗|徽章纹','团花'),('热带|龟背竹|棕榈|芭蕉','热带叶'),('叶|植物|树枝|蕨类|藤蔓|竹子','枝叶'),('碎花|花朵|花卉|小花|花草|牡丹|雏菊|郁金香|玫瑰|向日葵|山茶花|绣球花|蔷薇|樱花|花鸟|花丛|花束|花园|油画花|大花|花枝|兰花|莲花|菊花|小雏菊','花卉'),('几何|菱形|波普|抽象','几何'),('贝壳|海星|海洋|珊瑚','海洋'),('蝴蝶|蜜蜂|飞鸟|小鸟|火烈鸟','动物'),('拼布|拼接格','拼布'),('提花|印花|印染|绣花','面料纹样待核')] if re.search(pat,title)),None)
 if product and kind:return product,kind

def domestic(get,day,seen,keys,valid,retry=False):
 def fetch(q):
  brand,term=q
  try:
   if brand=='1688':
    page=get('https://www.1688.com/chanpin/-'+term.encode('gbk').hex().upper()+'.html').decode()
    items=re.search(r'"itemListElement"\s*:\s*\[',page)
    if not items:
     print(brand,term,'no public product list');return
    for x in json.JSONDecoder().raw_decode(page[items.end()-1:])[0]:
     entry=x.get('item',{})
     if entry.get('@type')=='Product':yield entry['url'],entry['image'],entry['name']
   else:
    page=get('https://list.tmall.com/search_product.htm?q='+url.quote(term.encode('gbk'))).decode('gb18030','replace')
    for block in re.split(r'<div\s+[^>]*class="product(?:\s[^"]*)?"',page)[1:]:
     m=re.search(r'//detail\.tmall\.com/item\.htm\?[^"\s<>]*?\bid=(\d{5,22})\b',html.unescape(block))
     pic=re.search(r'(?:data-ks-lazyload|data-src|src)="(?:https?:)?(//(?:img|gw)\.alicdn\.com/[^"]+)"',block)
     title=re.search(r'class="productTitle"[^>]*>(.*?)</p>',block,re.S)
     if m and pic and title:yield 'https://detail.tmall.com/item.htm?id='+m[1],'https:'+pic[1],re.sub('<[^>]+>','',title[1])
  except Exception as e:print(brand,term,type(e).__name__,getattr(e,'returncode',''))
 terms='碎花椅垫 印花坐垫 花卉抱枕套 条纹椅垫 碎花坐垫 格子坐垫 田园椅垫 植物抱枕套 花卉坐垫 碎花抱枕套 格子椅垫 田园碎花坐垫 条纹坐垫 几何抱枕套 户外印花坐垫 碎花沙发垫 田园坐垫 植物坐垫 碎花抱枕 印花抱枕 格子抱枕 靠垫套 抱枕套 沙发抱枕 棉麻抱枕 靠枕套 花朵抱枕 沙发靠垫 抱枕靠垫 椅垫 坐垫 餐椅垫 凳子垫 飘窗垫 沙发垫 椅子坐垫 办公室坐垫 椅子垫 餐椅坐垫 海绵坐垫 方形坐垫 椅子座垫'.split()
 terms+='印花窗帘 碎花床单 印花被套 沙发巾 印花桌布 花卉桌旗 花卉盖毯 提花毛巾 印花蒲团 浴帘'.split()
 if retry:terms='沙发抱枕套 抱枕靠垫套 靠枕 抱枕 沙发靠枕 靠垫 靠包套 枕套 棉麻抱枕套 抱枕皮 抱枕外套 椅子座垫套 印花抱枕套 印花椅垫 户外椅垫 方形椅垫 复古抱枕套 棉麻靠垫套 花卉靠垫 田园沙发垫 餐椅坐垫套 美式抱枕套 纯棉椅垫 花布坐垫'.split()+terms
 start=(int(day[-2:])-22)*3%len(terms)
 terms=terms[start:]+terms[:start]
 choices={'天猫':[],'1688':[]}
 with cf.ThreadPoolExecutor(4) as pool:
  for j in range(0,len(terms),6):
   tasks=[('天猫',t) for t in terms[j:j+2] if j<12]+[('1688',t) for t in terms[j:j+6]]
   for (brand,t),rows in zip(tasks,pool.map(lambda q:list(fetch(q)),tasks)):
    for l,p,h in rows:
     match=classify_cn(h)
     if not match or not re.fullmatch(r'https://(?:detail\.1688\.com/offer/\d{5,22}\.html|detail\.tmall\.com/item\.htm\?id=\d{5,22})',l) or not re.fullmatch(r'https://(?:cbu01|img|gw)\.alicdn\.com/[\w.!/-]+',p):continue
     r=dict(link=l,photo=p,product=match[0],kind=match[1])
     if keys(r)&seen or h in seen:continue
     choices[brand].append(r);seen.update(keys(r)|{h})
   if len(choices['1688'])>=42:break
  result=[]
  for brand,options in choices.items():
   options.sort(key=lambda r:(r['kind']=='面料纹样待核',r['product'] not in ('坐垫','椅垫')))
   # Spread leading slots across product types before filling from remaining candidates.
   groups={}
   for item in options:groups.setdefault(item['product'],[]).append(item)
   options=[group[j] for j in range(max(map(len,groups.values()),default=0)) for group in groups.values() if j<len(group)]
   before=len(result)
   for i in range(0,len(options),12):
    batch=options[i:i+12]
    result.extend(r for r,ok in zip(batch,pool.map(valid,batch)) if ok)
    if len(result)>=(10 if brand=='天猫' else 20):break
   if brand=='天猫':result=result[:10]
   else:result=result[:20]
   print(brand,'selected',len(result)-before,flush=True)
  return result
