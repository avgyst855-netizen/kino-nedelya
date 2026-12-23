import json, re, urllib.request, urllib.parse, datetime, xml.etree.ElementTree as ET, sys
CH = [
 # научпоп
 ("Kurzgesagt – In a Nutshell на русском","@KurzgesagtRU"),("Физика от Побединского","@pobedinsky"),
 ("Thoisoi","@Thoisoi2"),("Topless","@toplessru"),("Научпок","@nauchpok"),("SciOne","@SciOne"),
 ("Утопия Шоу","@UtopiaShow"),("Ещёнепознанное","@eshenepoznannoe"),
 # зарубежные с русской озвучкой (Veritasium, Kurzgesagt, SmarterEveryDay в переводе; MrBeast — русская дорожка)
 ("Vert Dider","@VertDider"),("MrBeast","@MrBeast"),
 # кино
 ("BadComedian","@TheBadComedian"),("Сыендук","@Siyenduk"),
 # техника
 ("Wylsacom","@Wylsacom"),("Droider","@DroiderRU"),
 # путешествия и еда
 ("Орёл и Решка","@OrelandReshka"),("Сталик Ханкишиев","@StalikKhankishiev"),
]
MAXDAYS=14     # научпоп выходит редко — берём ролики за две недели
TOTAL=15       # сколько роликов в выдаче
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36","Accept-Language":"ru,en;q=0.8"}
import time
def get(u):
    for i in range(4):   # лента YouTube иногда отвечает 404/500 — пробуем ещё раз
        try:
            return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","replace")
        except Exception:
            if i==3: raise
            time.sleep(3+4*i)
ns={"a":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015","media":"http://search.yahoo.com/mrss/"}
now=datetime.datetime.now(datetime.timezone.utc)
vids=[];log=[]
for name,h in CH:
    try:
        cid=None
        try:
            page=get("https://www.youtube.com/"+h)
            m=re.search(r'"externalId":"(UC[\w-]{22})"',page) or re.search(r'channel/(UC[\w-]{22})',page)
            if m: cid=m.group(1)
        except Exception: pass
        if not cid:   # адрес не открылся — ищем канал по названию
            q=urllib.parse.quote(name)
            page=get("https://www.youtube.com/results?search_query="+q+"&sp=EgIQAg%253D%253D")
            m=re.search(r'"channelId":"(UC[\w-]{22})"',page)
            if m: cid=m.group(1); log.append(f"{name}: найден поиском {cid}")
        if not cid: log.append(name+": no id"); continue
        x=ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?channel_id="+cid))
        n=0
        for e in x.findall("a:entry",ns):
            vid=e.find("yt:videoId",ns).text; title=e.find("a:title",ns).text
            pub=datetime.datetime.fromisoformat(e.find("a:published",ns).text.replace("Z","+00:00"))
            st=e.find("media:group/media:community/media:statistics",ns)
            views=int(st.get("views")) if st is not None else 0
            age=(now-pub).total_seconds()/86400
            if age>MAXDAYS: continue
            if "#shorts" in title.lower(): continue
            vids.append({"id":vid,"t":title,"ch":name,"views":views,"pub":pub.strftime("%Y-%m-%d"),"age":age}); n+=1
        log.append(f"{name}: {n}")
    except Exception as ex:
        log.append(f"{name}: ERR {ex}")
# сортировка: просмотры в пересчёте на день жизни ролика
vids.sort(key=lambda v:-v["views"]/(v["age"]+1))
out=[];per={};used=set()
for cap in (2,3):            # не больше 2 роликов с канала, если не хватает — до 3
    for v in vids:
        if len(out)>=TOTAL: break
        if v["id"] in used or per.get(v["ch"],0)>=cap: continue
        per[v["ch"]]=per.get(v["ch"],0)+1; used.add(v["id"]); out.append(v)
out.sort(key=lambda v:-v["views"]/(v["age"]+1))
for v in out: v.pop("age",None)
print("\n".join(log),file=sys.stderr)
if out:
    json.dump({"date":now.strftime("%Y-%m-%d %H:%M"),"items":out},open("youtube.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out))
