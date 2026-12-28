"""在数据目录运行 python3 A3数据复核.py，重建定稿排序、分组及相关统计。"""
import csv, math, statistics as st
from decimal import Decimal as Dec, ROUND_HALF_UP
from pathlib import Path
root=Path(__file__).resolve().parent
def save(name,rows):
    with (root/name).open("w",encoding="utf-8",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
def show(v,d=2):
    return str(v.quantize(Dec(1).scaleb(-d),rounding=ROUND_HALF_UP))
with (root/"基础数据集.csv").open(encoding="utf-8-sig") as f:
    data=list(csv.DictReader(f))
sleep=lambda r: Dec(r["总睡眠时长_h"])
data.sort(key=lambda r:(-sleep(r),r["record_id"]))
assert len(data)==len({r["record_id"] for r in data})==83
mapping=[["顺序","record_id","动物中文名","动物英文原名","睡眠_h","食性","扇条长度_画布单位","体重_kg","log10体重kg","REM_h","REM占比_pct","纳入食性均值","纳入分组REM"]]
groups=[["食性","时长样本数","平均睡眠_h","REM样本数","平均个体REM占比_pct"]]
buckets={k:([],[]) for k in ["食虫","杂食","肉食","植食"]}
x=[];y=[]
for i,r in enumerate(data,1):
    h=sleep(r); w=float(r["体重_kg"]); rem=r["REM睡眠时长_h"]; k=r["食性标签"]
    assert w>0 and h>0
    x.append(math.log10(w));y.append(float(h))
    q=None if rem in ("","NA") else Dec(rem)*100/h
    if k in buckets:
        buckets[k][0].append(h)
        if q is not None: buckets[k][1].append(q)
    mapping.append([i,r["record_id"],r["动物中文名"],r["动物英文原名"],h,k,show(h*Dec("18.19"),3),r["体重_kg"],round(x[-1],7),rem,"NA" if q is None else show(q,4),int(k in buckets),int(k in buckets and q is not None)])
for k,(hours,ratios) in buckets.items():
    groups.append([k,len(hours),show(st.mean(hours)),len(ratios),show(st.mean(ratios),1)])
assert sum(r[1] for r in groups[1:])==76 and sum(r[3] for r in groups[1:])==56
mx,my=st.mean(x),st.mean(y)
xx=sum((u-mx)**2 for u in x); yy=sum((v-my)**2 for v in y)
xy=sum((u-mx)*(v-my) for u,v in zip(x,y))
save("定稿排序映射.csv",mapping)
save("A3食性与REM.csv",groups)
save("A3体重与睡眠.csv",[["n","平均睡眠_h","Pearson_r","拟合截距_h","拟合斜率_h每十倍体重"],[len(data),round(my,8),round(xy/math.sqrt(xx*yy),8),round(my-xy/xx*mx,8),round(xy/xx,8)]])
