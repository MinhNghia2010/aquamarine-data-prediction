"""Sinh bảng và biểu đồ kết quả từ benchmark.json và STATIONS.md."""
import json
from pathlib import Path
from statistics import median
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent; repo=here.parents[1]
R={}
for r in json.load(open(repo/'results/benchmark.json',encoding='utf8')): R.setdefault(r['model'],{})[r['target']]=r
T=list(R['KNN-3']); V=[t for t in T if R['KNN-3'][t]['R2'] is not None]
n=lambda v,k: '--' if v is None else ('$-$' if v<-5e-4 else '')+f'{abs(v):.{k}f}'.replace('.',',')
def g(v): 
    if v<1e-12: return '0'
    return n(v,3 if v>=1 else 4 if v>=.01 else 6 if v>=1e-4 else 7)
names={'Median':'Trung vị','Linear':'Tuyến tính','Forest':'Rừng ngẫu nhiên','KNN-3':'KNN'}
out=here/'Chuong'
rows=''
for m,l in names.items():
    v=[R[m][t]['R2'] for t in V]
    w=['--','--'] if m=='KNN-3' else [str(sum(R['KNN-3'][t][k]<R[m][t][k] for t in V)) for k in ('MAE','RMSE')]
    rows+=f'{l} & {n(median(v),3)} & {sum(x>=.5 for x in v)} & {sum(x<0 for x in v)} & {w[0]} & {w[1]}\\\\\\hline\n'
(out/'bang_sosanh.tex').write_text('\\begin{table}[!htbp]\\centering\\small\n\\begin{tabular}{|p{3.3cm}|p{1.6cm}|p{1.5cm}|p{1.4cm}|p{1.8cm}|p{1.8cm}|}\\hline\n\\textbf{Mô hình} & \\textbf{Trung vị $R^2$} & \\textbf{$R^2\\ge0{,}5$} & \\textbf{$R^2<0$} & \\textbf{KNN hơn MAE} & \\textbf{KNN hơn RMSE}\\\\\\hline\n'+rows+'\\end{tabular}\n\\caption{So sánh bốn mô hình trên 20 chỉ tiêu}\\label{tab:sosanh}\n\\end{table}\n',encoding='utf8')
st=[[c.strip() for c in l.strip().strip('|').split('|')] for l in open(repo/'docs/STATIONS.md',encoding='utf8') if l.startswith('| ')][1:]
rows=''.join(f"{r[0]} & {r[1]} & {r[2]} & {r[3].replace('N/A','--')} & {r[4].replace('N/A','--')}\\\\\\hline\n".replace('.',',') for r in st)
(out/'bang_tn23.tex').write_text('\\begin{table}[!htbp]\\centering\\small\\renewcommand{\\arraystretch}{0.9}\n\\begin{tabular}{|l|r|r|r|r|}\\hline\n\\textbf{Chỉ tiêu} & \\textbf{MAE (X/Y)} & \\textbf{RMSE (X/Y)} & \\textbf{$R^2$ (X/Y)} & \\textbf{$R^2$ (V4)}\\\\\\hline\n'+rows+'\\end{tabular}\n\\caption{Kết quả TN3 và $R^2$ của TN2 theo chỉ tiêu}\\label{tab:tn23}\n\\end{table}\n',encoding='utf8')
s=['\\documentclass[../DoAn.tex]{subfiles}\n\\begin{document}\nPhụ lục này liệt kê đầy đủ 84 kết quả của TN1 (bốn mô hình, 21 chỉ tiêu). MAE và RMSE theo đơn vị gốc của từng chỉ tiêu; dấu -- nghĩa là không xác định.\n']
for m,l in names.items():
    head='\\hline\n\\textbf{Chỉ tiêu} & \\textbf{MAE} & \\textbf{RMSE} & \\textbf{$R^2$}\\\\\\hline\n'
    rows=''.join(f"{t} & {g(R[m][t]['MAE'])} & {g(R[m][t]['RMSE'])} & {n(R[m][t]['R2'],3)}\\\\\\hline\n" for t in T)
    s.append('{\\small\\begin{longtable}{|l|r|r|r|}\n\\caption{Kết quả chi tiết: '+l+'}\\\\\n'+head+'\\endfirsthead\n\\multicolumn{4}{r}{\\itshape (tiếp theo)}\\\\\n'+head+'\\endhead\n'+rows+'\\end{longtable}}\n')
(out/'Phu_luc_A.tex').write_text(''.join(s)+'\\end{document}\n',encoding='utf8')
fig=here/'figures'; plt.rcParams.update({'font.family':'Times New Roman','font.size':12})
def barh(names_,vals,col,fn,k,h):
    f,a=plt.subplots(figsize=(6.5,h)); b=a.barh(names_,vals,color=col); a.axvline(0,color='black',lw=.8)
    a.bar_label(b,[f'{v:.{k}f}'.replace('.',',') for v in vals],padding=3); a.margins(x=.15); a.set_xlabel('R²'); a.spines[['top','right']].set_visible(False)
    f.tight_layout(); f.savefig(fig/fn,dpi=200); plt.close(f)
barh(list(names.values()),[median(R[m][t]['R2'] for t in V) for m in names],['#bfc3c9']*3+['#c00000'],'f1.png',3,2.8)
it=sorted([(t,R['KNN-3'][t]['R2']) for t in V if t not in ('Cr','Coliform')],key=lambda z:z[1])
barh([a for a,_ in it],[b for _,b in it],['#c00000' if b>=.5 else '#bfc3c9' for _,b in it],'f2.png',2,5.8)
