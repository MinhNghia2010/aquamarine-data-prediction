"""Vẽ ảnh khám phá dữ liệu cho báo cáo.
Dùng: python eda.py <quan_trac.xlsx> [toa_do.xlsx]   (chạy trong thư mục report/latex)"""
import re, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import numpy as np, pandas as pd
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here.parents[1]/'src'))
from workbook import load_book, SENSORS, TARGETS
fig=here/'figures'
def save(n): plt.tight_layout(); plt.savefig(fig/n,dpi=180); plt.close()
df,_=load_book(sys.argv[1])
df[SENSORS].hist(bins=30,figsize=(10,3.2),layout=(1,3),color='#c00000'); save('eda_dauvao.png')
# tỷ lệ ô "<" theo năm
lod={}
for name,fr in pd.read_excel(sys.argv[1],header=1,sheet_name=None).items():
    y=re.search(r'20\d\d',name)
    if not y: continue
    fr.columns=[' '.join(str(c).split()) for c in fr.columns]
    fr=fr.rename(columns={'Độ muối':'Độ mặn'})
    lod[y[0]]={t:fr[t].dropna().astype(str).str.strip().str.startswith('<').mean() for t in TARGETS if t in fr}
m=pd.DataFrame(lod).reindex(TARGETS)
def heat(a,xl,yl,n,size,cmap,lo,hi):
    plt.figure(figsize=size); plt.imshow(a,aspect='auto',cmap=cmap,vmin=lo,vmax=hi); plt.colorbar()
    plt.xticks(range(len(xl)),xl,rotation=90); plt.yticks(range(len(yl)),yl); save(n)
heat(m.values,list(m.columns),TARGETS,'eda_lod.png',(6,7),'Reds',0,1)
c=df[SENSORS+TARGETS].corr(method='spearman')
heat(c.values,list(c.columns),list(c.index),'eda_tuongquan.png',(9,8),'coolwarm',-1,1)
key=['DO','Độ mặn','Độ đục','Tổng xianua','Cr(VI)','Tổng phenol']
g=df.groupby(['year','quarter'])[key].median(); x=[f'{y}-Q{q}' for y,q in g.index]
f,ax=plt.subplots(3,2,figsize=(10,8))
for a,k in zip(ax.flat,key): a.plot(x,g[k],marker='.',color='#c00000'); a.set_title(k); a.tick_params(axis='x',rotation=90,labelsize=7)
save('eda_thoigian.png')
if len(sys.argv)>2:
    from station_xy import coordinates
    p=coordinates(sys.argv[2]); plt.figure(figsize=(8,6)); plt.scatter(p.Y,p.X,s=14,color='#c00000')
    for r in p.itertuples(): plt.annotate(r.station[2:],(r.Y,r.X),fontsize=6)
    plt.xlabel('Y'); plt.ylabel('X'); save('eda_tram.png')
print('Đã ghi ảnh vào',fig)
