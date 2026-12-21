import json, re, urllib.request, urllib.parse, datetime, xml.etree.ElementTree as ET, sys
CH = [
 ("вДудь","@vdud"),("Популярная политика","@popularpolitics"),("Максим Кац","@max_katz"),
 ("Редакция","@redakciya_channel"),("ТВ Дождь","@tvrain"),("Екатерина Шульман","@EkaterinaSchulmann"),
 ("Илья Варламов","@varlamov"),
 ("Ходорковский LIVE","@khodorkovskylive"),("Признаки жизни","@priznaki_zhizni"),("Осторожно, новости","@ostorozhno_novosti"),
 ("Живой гвоздь","@zhivoygvozd"),("Breakfast Show","@BreakfastShow"),("The Insider","@TheInsiderRu"),
 ("Навальный LIVE","@NavalnyLiveChannel"),("Медуза","@meduzaproject"),
]
MAXDAYS=2      # только свежее: за последние 1–2 дня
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
# сначала самое свежее (за сутки), потом добираем за вторые сутки; внутри — по просмотрам
vids.sort(key=lambda v:(v["age"]>1,-v["views"]))
out=[];per={};used=set()
for cap in (2,3,5):          # сначала не больше 2 роликов с канала, если не хватает — до 3, потом до 5
    for v in vids:
        if len(out)>=TOTAL: break
        if v["id"] in used or per.get(v["ch"],0)>=cap: continue
        per[v["ch"]]=per.get(v["ch"],0)+1; used.add(v["id"]); out.append(v)
out.sort(key=lambda v:(v["age"]>1,-v["views"]))
for v in out: v.pop("age",None)
print("\n".join(log),file=sys.stderr)
if out:
    json.dump({"date":now.strftime("%Y-%m-%d %H:%M"),"items":out},open("youtube.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out))
