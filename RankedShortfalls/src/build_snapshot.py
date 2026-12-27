"""Rebuild the WDI input in a fresh directory from local responses or live API queries."""
import argparse, csv, hashlib, json, time, urllib.request
from pathlib import Path
from decimal import Decimal
API = "https://api.worldbank.org/v2/"
CODES = ["SI.DST.FRST.20","SI.DST.02ND.20","SI.DST.03RD.20","SI.DST.04TH.20","SI.DST.05TH.20"]
QUERIES = {"countries":API+"country?format=json&per_page=400"}
QUERIES.update({"w"+str(i):API+"country/all/indicator/"+v+
             "?format=json&date=2015:2024&per_page=20000&source=2" for i,v in enumerate(CODES)})

def fetch(url):
    for j in range(3):
        try:
            with urllib.request.urlopen(url,timeout=120) as r:
                return r.read()
        except OSError:
            if j==2: raise
            time.sleep(3+j)

def build(dest,raw):
    dest.mkdir(exist_ok=True,parents=True)
    records={}
    info={}
    for key,url in QUERIES.items():
        b=(raw/(key+".json")).read_bytes() if raw else fetch(url)
        meta,rows=json.loads(b,parse_float=Decimal)
        if int(meta["pages"])!=1 or len(rows)!=int(meta["total"]):
            raise ValueError("Unexpected page count or incomplete response")
        records[key]=rows
        info[key]=dict(url=url,response_sha256=hashlib.sha256(b).hexdigest(),page=meta)
    economy={r["id"]:r["name"] for r in records["countries"] if r["region"]["value"]!="Aggregates"}
    values={}
    for j,c in enumerate(CODES):
        for r in records["w"+str(j)]:
            assert r["indicator"]["id"]==c
            iso=r["countryiso3code"]
            if iso not in economy or r["value"] is None: continue
            row=values.setdefault((iso,r["date"]),{})
            assert c not in row
            row[c]=r["value"]
    count=0
    with (dest/"wdi_quintiles.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["iso3","economy","year"]+CODES)
        for (k,t),row in sorted(values.items()):
            if len(row)==5:
                w.writerow([k,economy[k],t]+[row[c] for c in CODES])
                count+=1
    info["complete_rows"]=count
    info["incomplete_rows_among_nonempty"]=len(values)-count
    (dest/"sources.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    print("Complete rows",count)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--raw",type=Path,help="Optional directory with countries.json and w0.json to w4.json")
    args=parser.parse_args()
    if args.out.resolve()==Path(__file__).resolve().parents[1]/"data":
        raise SystemExit("Choose a new directory to preserve the archived snapshot.")
    build(args.out,args.raw)

