import json, re, urllib.request, datetime, xml.etree.ElementTree as ET, sys
CH = [
 ("вДудь","@vdud"),("Популярная политика","@popularpolitics"),("Максим Кац","@MaximKatz"),
 ("Редакция","@redakciya_channel"),("ТВ Дождь","@tvrain"),("Екатерина Шульман","@EkaterinaSchulmann"),
 ("Майкл Наки","@MackNack"),("Илья Варламов","@varlamov"),("Ещёнепознер","@eshchenepozner"),
 ("Ходорковский LIVE","@khodorkovskylive"),("Признаки жизни","@priznaki_zhizni"),("Осторожно, новости","@ostorozhno_novosti"),
]
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36","Accept-Language":"ru,en;q=0.8"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","replace")
ns={"a":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015","media":"http://search.yahoo.com/mrss/"}
now=datetime.datetime.now(datetime.timezone.utc)
vids=[];log=[]
for name,h in CH:
    try:
        page=get("https://www.youtube.com/"+h)
        m=re.search(r'"externalId":"(UC[\w-]{22})"',page) or re.search(r'channel/(UC[\w-]{22})',page)
        if not m: log.append(name+": no id"); continue
        x=ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?channel_id="+m.group(1)))
        n=0
        for e in x.findall("a:entry",ns):
            vid=e.find("yt:videoId",ns).text; title=e.find("a:title",ns).text
            pub=datetime.datetime.fromisoformat(e.find("a:published",ns).text.replace("Z","+00:00"))
            st=e.find("media:group/media:community/media:statistics",ns)
            views=int(st.get("views")) if st is not None else 0
            age=(now-pub).total_seconds()/86400
            if age>10: continue
            if "#shorts" in title.lower(): continue
            vids.append({"id":vid,"t":title,"ch":name,"views":views,"pub":pub.strftime("%Y-%m-%d")}); n+=1
        log.append(f"{name}: {n}")
    except Exception as ex:
        log.append(f"{name}: ERR {ex}")
vids.sort(key=lambda v:-v["views"])
seen=set();out=[]
per={}
for v in vids:
    if per.get(v["ch"],0)>=2: continue
    per[v["ch"]]=per.get(v["ch"],0)+1; out.append(v)
    if len(out)>=10: break
print("\n".join(log),file=sys.stderr)
if out:
    json.dump({"date":now.strftime("%Y-%m-%d %H:%M"),"items":out},open("youtube.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out))
