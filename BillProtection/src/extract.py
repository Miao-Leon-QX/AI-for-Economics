"""Build a privacy-minimized derived panel from the official UCI ZIP, offline."""
from pathlib import Path
import argparse, csv, hashlib, io, zipfile
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1]
SHA='f6c4d0e0df12ecdb9ea008dd6eef3518adb52c559d04a9bac2e1b81dcfc8d4e1'
N=370
CAPS=(1000,5000,10000,25000)
def render(path):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('Unexpected ZIP. Check version and hash in data/README.md.')
    rows=[]; totals={c:[0]*N for c in CAPS}
    with zipfile.ZipFile(path) as z, z.open('LD2011_2014.txt') as source:
        assert next(source).strip().split(b';')[1:]==[f'"MT_{i:03d}"'.encode() for i in range(1,N+1)]
        for line in source:
            if not line.startswith(b'"2014-') or not b'17:00:00'<line[12:20]<=b'21:00:00':
                continue
            row=line.decode('ascii').strip().replace(',','.').split(';')
            wh=[int((Decimal(x)*250).to_integral_value(rounding=ROUND_HALF_UP)) for x in row[1:]]
            assert len(wh)==N and min(wh)>=0
            sums=[]
            for cap in CAPS:
                v=[min(x,cap) for x in wh]
                sums.append(sum(v))
                totals[cap]=[x+y for x,y in zip(totals[cap],v)]
            rows.append([row[0].strip('"'),*sums])
    assert len(rows)==5840 and len({r[0] for r in rows})==5840
    summary=[]
    for c in CAPS:
        total=sum(totals[c])
        liability=sum(max(N*x-total,0) for x in totals[c])
        summary.append([c,total,liability])
    def to_bytes(header,data):
        out=io.StringIO()
        w=csv.writer(out,lineterminator='\n')
        w.writerow(header); w.writerows(data)
        return out.getvalue().encode()
    return {'periods.csv':to_bytes(['label',*[f'q_{c}_Wh' for c in CAPS]],rows),
            'benchmark.csv':to_bytes(['cap_Wh','total_Wh','panel_credit_numerator'],summary)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('--write',action='store_true',help='replace the two derived tables')
    args=p.parse_args()
    for name,content in render(args.archive).items():
        path=ROOT/'data'/name
        if args.write: path.write_bytes(content)
        if path.read_bytes()!=content: raise ValueError(f'Content mismatch in {name}')
        print(name,hashlib.sha256(content).hexdigest(), 'OK')
