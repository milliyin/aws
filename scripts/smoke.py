import json,sys,urllib.request
url=(sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8080")+"/items"
with urllib.request.urlopen(url,timeout=5) as r:
 data=json.load(r);assert "items" in data
print("PASS",url)
