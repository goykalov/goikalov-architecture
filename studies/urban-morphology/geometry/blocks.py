"""West Quay. Authoring dimensions in metres, centred on the plot."""
from pathlib import Path
import json
PLOT=(-82,-60,82,60)
H=3.4
BASE={
'A':[[-74,40,-12,54,8],[-74,7,-60,40,6],[-26,14,-12,40,6]],
'B':[[-64,-48,-6,-34,5],[-64,-34,-50,-7,7],[-20,-34,-6,-17,4]],
'C':[[12,40,74,54,7],[12,7,26,40,6],[59,21,74,40,10]],
'D':[[6,-48,20,-7,5],[20,-21,72,-7,6],[58,-48,72,-21,4]]}
PARKS=[(-56,13,-30,36),(-48,-30,-29,-12),(30,14,55,36),(25,-45,53,-25)]
def blocks(shift):
    assert 0<=shift<=6
    return {k:[[a-(shift if k=='B' else 0),b,c-(shift if k=='B' else 0),d,n] for a,b,c,d,n in parts] for k,parts in BASE.items()}
def metrics(shift):
    data=blocks(shift)
    f={k:sum((c-a)*(d-b) for a,b,c,d,n in v) for k,v in data.items()}
    w=sum(data.values(),[])
    area=sum((c-a)*(d-b)*n for a,b,c,d,n in w)
    for i,(a,b,c,d,n) in enumerate(w):
        assert -82<=a<c<=82 and -60<=b<d<=60
        for x,y,X,Y,N in w[:i]:assert min(c,X)<=max(a,x) or min(d,Y)<=max(b,y)
    gap=data['D'][0][0]-data['B'][0][2]
    return dict(shift_west_m=shift,passage_at_quay_m=gap,plot_m2=19680,footprints_m2=f,site_coverage_percent=round(sum(f.values())/196.8,2),indicative_floor_area_m2=area,indicative_far=round(area/19680,3),max_height_m=H*max(t[-1] for t in w),dimensions='[west, south, east, north, storeys]',wings=data)
if __name__=='__main__':
    ms=[metrics(s) for s in (0,6)]
    assert [x['passage_at_quay_m'] for x in ms]==[12,18] and all(x['indicative_floor_area_m2']==40006 for x in ms)
    Path(__file__).with_name('metrics.json').write_text(json.dumps(ms,indent=2)+'\n')
    series=[metrics(i) for i in range(7)]
    Path(__file__).with_name('passages.json').write_text(json.dumps(series,indent=2)+'\n')
    for m in ms:print(m['passage_at_quay_m'],m['indicative_floor_area_m2'])

