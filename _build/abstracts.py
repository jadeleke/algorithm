import json, urllib.request
DOIS = ["10.1093/comjnl/5.1.10","10.1145/366622.366644","10.1007/BF00289467","10.1137/0206018","10.1145/359619.359631",
        "10.1007/BF01177551","10.1145/42392.42403","10.1002/spe.4380231105","10.1002/(SICI)1097-024X(19990410)29:4<341::AID-SPE237>3.0.CO;2-R",
        "10.1002/(SICI)1097-024X(199708)27:8<983::AID-SPE117>3.0.CO;2-#","10.1006/jagm.1998.0985","10.1007/11841036_69",
        "10.1145/3274660","10.1007/978-3-642-33090-2_71","10.1145/2629340","10.1137/1.9781611973198.6","10.1051/ita/1991250100851",
        "10.1006/jagm.1996.0055","10.1051/ita/1989230303171","10.1137/s0097539700382108","10.1137/1.9781611975482.78",
        "10.4230/LIPIcs.ESA.2018.4","10.1145/362875.362901","10.1090/dimacs/059/11","10.1090/dimacs/059/10",
        "10.1145/2464157.2464160","10.1145/1297027.1297033","10.1145/1508244.1508275"]
req = urllib.request.Request("https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,year,abstract,citationCount",
                             data=json.dumps({"ids": ["DOI:" + d for d in DOIS]}).encode(), headers={"Content-Type": "application/json"})
res = json.load(urllib.request.urlopen(req, timeout=60))
for d, r in zip(DOIS, res):
    if r is None:
        print("##", d, "NOT FOUND"); continue
    print("##", d, "|", r.get("title"), "|", r.get("year"), "| cites", r.get("citationCount"))
    print((r.get("abstract") or "(no abstract)")[:900]); print()
