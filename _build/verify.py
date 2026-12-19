import json, sys, urllib.request, urllib.parse, time

DOIS = sys.argv[1:]
out = []
for d in DOIS:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(d, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "doi-check/1.0"})
    try:
        m = json.load(urllib.request.urlopen(req, timeout=40))["message"]
        auth = "; ".join(f"{a.get('family','')}, {a.get('given','')}" for a in m.get("author", []))
        eds = "; ".join(f"{a.get('family','')}, {a.get('given','')}" for a in m.get("editor", []))
        yr = (m.get("published-print") or m.get("issued"))["date-parts"][0]
        print(f"OK  {d}\n    {m.get('title',[''])[0]} | {auth} | {yr} | {' / '.join(m.get('container-title',[]))} | vol {m.get('volume','')}({m.get('issue','')}) pp {m.get('page','')} | {m.get('type')} | pub {m.get('publisher','')}" + (f" | eds {eds}" if eds else ""))
        out.append({"doi": d, "ok": True, "title": m.get("title", [""])[0], "authors": auth, "year": yr, "container": m.get("container-title", []), "volume": m.get("volume"), "issue": m.get("issue"), "page": m.get("page"), "type": m.get("type"), "publisher": m.get("publisher")})
    except Exception as e:
        print(f"FAIL {d}: {e}")
        out.append({"doi": d, "ok": False, "error": str(e)})
    time.sleep(0.3)
json.dump(out, open("crossref_results.json", "a", encoding="utf-8"), ensure_ascii=False)
