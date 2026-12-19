import json, re, urllib.request, urllib.parse, os, sys
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36","Accept-Language":"en-US,en;q=0.8"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","replace")
d=json.load(open("data.json",encoding="utf-8"))
old={}
if os.path.exists("trailers.json"):
    try: old=json.load(open("trailers.json",encoding="utf-8"))
    except Exception: old={}
out={};log=[]
secs=list(d.get("S",[]))
if os.path.exists("uk.json"):
    try: secs.append({"id":"uk","items":json.load(open("uk.json",encoding="utf-8")).get("items",[])})
    except Exception: pass
for sec in secs:
    if sec.get("id")=="news": continue
    for it in sec.get("items",[]):
        t=it.get("t");o=it.get("o") or t
        if not t: continue
        if t in old and old[t]: out[t]=old[t]; continue
        y=re.search(r"\d{4}",str(it.get("y","")))
        kind="series" if (sec.get("id")=="s" or it.get("k")=="s") else ("documentary" if sec.get("id")=="d" else "")
        q=f'{o} {y.group(0) if y else ""} official trailer {kind}'.strip()
        try:
            html=get("https://www.youtube.com/results?search_query="+urllib.parse.quote(q))
            m=re.search(r'"videoRenderer":\{"videoId":"([\w-]{11})"',html)
            if m: out[t]=m.group(1); log.append(f"OK {t}: {m.group(1)}")
            else: log.append(f"-- {t}: none")
        except Exception as e: log.append(f"ERR {t}: {e}")
print("\n".join(log),file=sys.stderr)
json.dump(out,open("trailers.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out))
