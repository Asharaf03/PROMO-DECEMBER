import json,sys
S=sys.argv[1]
r=json.load(open(f'{S}/tx.json'))
ws=[w for s in r['segments'] for w in s['words']]
# merge words into kept segments, cutting pauses > 0.30s
segs=[]; PRE,POST,GAP=0.06,0.10,0.30
cs,ce=ws[0]['start'],ws[0]['end']
for w in ws[1:]:
    if w['start']-ce>GAP: segs.append([cs,ce]); cs=w['start']
    ce=w['end']
segs.append([cs,ce])
segs=[[max(0,a-PRE),b+POST] for a,b in segs]
# merge overlaps / force cut points at least 1.2s apart
out=[]
for a,b in segs:
    if out and a<=out[-1][1]: out[-1][1]=b
    else: out.append([a,b])
segs=out
segs[-1][1]=min(segs[-1][1]+0.4,100.2)
json.dump(segs,open(f'{S}/work/segs.json','w'))
print(len(segs),'segments, total',round(sum(b-a for a,b in segs),2))
