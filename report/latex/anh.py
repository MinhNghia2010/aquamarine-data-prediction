"""Ảnh minh họa từ dữ liệu và lệnh chạy thật. Dùng: python anh.py"""
import subprocess, sys, os, textwrap
from pathlib import Path
import openpyxl
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
here=Path(__file__).resolve().parent; repo=here.parents[1]; fig=here/'figures'
sys.path.insert(0,str(repo/'src'))
from station_xy import coordinates
BOOK='data/Tong hop NB.2021-2025.IN.xlsx'; XY='data/BangToaDo_2021_cleaned.xlsx'
# trích bảng tính
ws=openpyxl.load_workbook(repo/BOOK,read_only=True,data_only=True)['năm 2021']
rows=[['' if v is None else str(v) for v in r[:13]] for r in ws.iter_rows(min_row=2,max_row=9,values_only=True)]
rows=[r[:12] for r in rows]
rows[0][0]=rows[0][0] or 'Vị trí'
for r in rows: r[0]=textwrap.shorten(r[0],24,placeholder='…')
f,a=plt.subplots(figsize=(14,3)); a.axis('off')
t=a.table(cellText=rows,loc='center',cellLoc='center',colWidths=[.19,.05,.1]+[.072]*9); t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1,1.5)
for (i,j),c in t.get_celld().items():
    if i<2: c.set_facecolor('#e8e8e8'); c.set_text_props(weight='bold',fontsize=8)
f.savefig(fig/'excel_mau.png',dpi=180,bbox_inches='tight'); plt.close(f)
# màn hình dòng lệnh: đầu ra thật
font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',22)
def term(cmds,name):
    lines=[]
    for c in cmds:
        r=subprocess.run([sys.executable]+c,cwd=repo,capture_output=True,text=True,encoding='utf8',env={**os.environ,'PYTHONUTF8':'1'},check=True)
        lines.append('> python '+' '.join(f'"{x}"' if ' ' in x else x for x in c))
        lines+=(r.stdout+r.stderr).rstrip().replace('np.float64(','(').splitlines()+['']
    lines=[w for l in lines for w in (textwrap.wrap(l,96,subsequent_indent='  ') or [''])]
    im=Image.new('RGB',(1200,len(lines)*30+30),'#1e1e1e'); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((20,15+i*30),l,font=font,fill='#8fd18f' if l.startswith('>') else '#e6e6e6')
    im.save(fig/name)
term([['src/predict.py'],['-m','unittest','-v']],'chay_demo.png')
term([['src/station_xy.py',BOOK,XY]],'chay_excel.png')
# vị trí trạm nghi lệch
p=coordinates(repo/XY); num=p.station.str[2:].astype(int); late=num>=70
plt.figure(figsize=(8,6)); plt.scatter(p.Y[~late],p.X[~late],s=18,color='#9aa0a8',label='NB01–NB69'); plt.scatter(p.Y[late],p.X[late],s=22,color='#c00000',label='NB70–NB99')
for r in p[late].itertuples(): plt.annotate(r.station[2:],(r.Y,r.X),fontsize=6)
plt.xlabel('Y'); plt.ylabel('X'); plt.legend(); plt.tight_layout(); plt.savefig(fig/'lech_toado.png',dpi=180); plt.close()
