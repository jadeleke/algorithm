"""Search Crossref by bibliographic text; print top hits (title | authors | year | venue | DOI)."""
import json
import sys
import urllib.parse
import urllib.request

for q in sys.argv[1:]:
    url = "https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={"User-Agent": "doi-check/1.0"})
    try:
        items = json.load(urllib.request.urlopen(req, timeout=40))["message"]["items"]
    except Exception as e:  # noqa: BLE001
        print("FAIL", q, e)
        continue
    print("QUERY:", q)
    for m in items:
        auth = "; ".join(f"{a.get('family','')}, {a.get('given','')}" for a in m.get("author", [])[:6])
        yr = (m.get("published-print") or m.get("issued"))["date-parts"][0]
        print(f"   {m.get('title',[''])[0][:110]} | {auth} | {yr} | {' / '.join(m.get('container-title',[]))[:80]} | {m.get('volume','')}({m.get('issue','')}) {m.get('page','')} | {m.get('DOI')}")
