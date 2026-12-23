"""Sinh chương phân tích theo từng chỉ tiêu từ benchmark.json."""
import json
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import numpy as np
here=Path(__file__).resolve().parent; repo=here.parents[1]; fig=here/'figures'
R={}
for r in json.load(open(repo/'results/benchmark.json',encoding='utf8')): R.setdefault(r['model'],{})[r['target']]=r
M=['Median','Linear','Forest','KNN-3']; L=['Trung vị','Tuyến tính','Rừng ngẫu nhiên','KNN']
COL=['#bfc3c9','#5a5f68','#e09a0b','#c00000']
plt.rcParams.update({'font.family':'Times New Roman','font.size':11})
def n(v,k=3): return '--' if v is None else ('$-$' if v<-5e-4 else '')+f'{abs(v):.{k}f}'.replace('.',',')
def g(v):
    if v<1e-12: return '0'
    return n(v,3 if v>=1 else 4 if v>=.01 else 6 if v>=1e-4 else 7)
# (tên, nhóm, ý nghĩa, nhận xét)
G=[('Nhóm vật lý và hóa lý',[
('DO','Lượng oxy hòa tan trong nước, quyết định khả năng sống của thủy sinh. DO phụ thuộc nhiệt độ, độ mặn, quang hợp và quá trình phân hủy chất hữu cơ.',
 'Thứ tự bốn mô hình rất rõ: KNN, rừng ngẫu nhiên, hồi quy tuyến tính rồi trung vị. Quan hệ của DO với đầu vào có phần phi tuyến nên hai mô hình phi tuyến hơn hẳn. Đây là chỉ tiêu phù hợp nhất để minh họa cách suy luận, vì có đơn vị quen thuộc và sai số tuyệt đối trung bình chỉ khoảng 0,14 mg/L. Cần lưu ý hai giá trị DO bất thường đã được quy đổi ở bước tiền xử lý.'),
('Độ mặn','Tổng lượng muối hòa tan, phản ánh mức pha trộn giữa nước sông và nước biển. Độ mặn thay đổi mạnh theo khoảng cách tới cửa sông và theo mùa mưa.',
 'KNN đạt 0,78 và hồi quy tuyến tính đạt 0,75, hai cách tiếp cận rất khác nhau nhưng cùng cho kết quả tốt. Điều này cho thấy thông tin vị trí và thời gian đã giải thích phần lớn biến thiên. Rừng ngẫu nhiên kém hơn, chỉ 0,51. Vì độ mặn gắn chặt với vị trí, chỉ tiêu này cũng nhạy với sai lệch tọa độ: khi đổi sang tọa độ X/Y, $R^2$ giảm đáng kể.'),
('Độ trong','Độ sâu còn nhìn thấy được vật chuẩn thả xuống nước. Giá trị càng thấp nước càng đục.',
 'KNN (0,51) và rừng ngẫu nhiên (0,50) gần như ngang nhau, cao hơn hẳn hồi quy tuyến tính (0,28). Quan hệ giữa độ trong và chất rắn lơ lửng thường có dạng nghịch đảo, không thẳng, nên mô hình tuyến tính bị hạn chế. Biến đổi logarit là hướng đáng thử.'),
('Độ đục','Mức tán xạ ánh sáng do các hạt lơ lửng, liên quan trực tiếp đến TSS.',
 'Đây là chỉ tiêu mà hồi quy tuyến tính thắng rõ: 0,92 so với 0,80 của KNN. Độ đục và TSS cùng đo ảnh hưởng của hạt lơ lửng nên quan hệ gần tuyến tính, và mô hình tuyến tính còn ngoại suy được cho những đợt đục bất thường. Nếu triển khai, nên dùng hồi quy tuyến tính riêng cho chỉ tiêu này.')]),
('Nhóm dinh dưỡng, anion và vi sinh',[
('Amoni','Dạng nitơ thường liên quan đến nước thải sinh hoạt, chăn nuôi và nuôi trồng thủy sản. Nồng độ có thể thay đổi nhanh theo nguồn thải.',
 'Chỉ hồi quy tuyến tính nhích trên 0 (0,09); KNN và rừng ngẫu nhiên đều âm khoảng $-0{,}19$. Ba thông số đầu vào không mang thông tin về nguồn thải, yếu tố có khả năng chi phối amoni. Không nên trả về ước tính cho chỉ tiêu này.'),
('Phosphat','Dạng phốt pho hòa tan, là chất dinh dưỡng có thể gây phú dưỡng khi dư thừa.',
 'Cả bốn mô hình đều có $R^2$ không dương. KNN ($-0{,}13$) còn thấp hơn hồi quy tuyến tính. Đây là trường hợp đặc trưng đầu vào gần như không liên quan đến nhãn, nên mô hình càng linh hoạt càng dễ học theo nhiễu.'),
('Florua','Anion có sẵn tự nhiên trong nước biển, cũng có thể đến từ nguồn công nghiệp.',
 'Kết quả tăng dần theo thứ tự tuyến tính (0,22), rừng ngẫu nhiên (0,30), KNN (0,40). Florua trong nước ven bờ có xu hướng biến thiên cùng độ mặn, nên thông tin vị trí giúp ích phần nào. Mức này chỉ đủ để tham khảo xu hướng.'),
('Coliform','Nhóm vi khuẩn chỉ thị ô nhiễm phân. Số lượng có phân bố rất lệch, phần lớn thấp nhưng thỉnh thoảng tăng vọt.',
 '$R^2$ âm hàng nghìn đến hàng chục nghìn ở cả ba mô hình học. Tới 94\\% ô ghi dưới ngưỡng và cả năm 2024 đều là \\texttt{<2}, nên tập kiểm tra gần như không biến thiên và mẫu số của $R^2$ rất nhỏ. Với chỉ tiêu dạng này nên chuyển sang bài toán phân loại vượt ngưỡng, hoặc ít nhất biến đổi logarit và đánh giá bằng MAE.')]),
('Nhóm độc chất hữu cơ và xianua',[
('Tổng xianua','Gồm các hợp chất chứa nhóm CN, độc tính cao, thường ở nồng độ rất thấp trong môi trường.',
 '$R^2$ lần lượt 0,60, 0,70 và 0,95. Kết quả này là giả: 100\\% ô (làm tròn) ghi dưới ngưỡng, và ngưỡng đổi từ 0,001 thành 0,003 năm 2024, nên mô hình chỉ đoán năm lấy mẫu. Không dùng con số này làm bằng chứng cho khả năng ước tính xianua.'),
('Tổng phenol','Nhóm hợp chất hữu cơ có vòng thơm gắn nhóm hydroxyl, có nguồn gốc từ công nghiệp và phân hủy hữu cơ.',
 'Hành vi giống xianua: ngay cả hồi quy tuyến tính cũng đạt 0,54, KNN đạt 0,95. Nguyên nhân là ngưỡng phát hiện đổi từ 0,004 thành 0,0004 năm 2024, trong khi gần như mọi ô đều dưới ngưỡng. Đây cũng là kết quả giả.'),
('Tổng dầu, mỡ khoáng','Đại diện cho ô nhiễm dầu từ tàu thuyền, cảng và kho xăng dầu.',
 'Toàn bộ 1.583 mẫu chỉ có một giá trị. MAE và RMSE gần 0 vì mọi mô hình chỉ cần lặp lại giá trị đó, còn $R^2$ không xác định. Chỉ tiêu này không mang thông tin học máy và nên được loại khỏi đầu ra, hoặc thay bằng thông báo dưới ngưỡng phát hiện.')]),
('Nhóm kim loại và á kim',[
('As','Asen, á kim độc, có thể có nguồn tự nhiên từ địa chất hoặc từ khai khoáng.',
 'KNN đạt 0,47, cao hơn rừng ngẫu nhiên (0,26) và hồi quy tuyến tính (0,16). Trong nhóm kim loại, đây là một trong số ít chỉ tiêu có tín hiệu, có thể vì nồng độ As gắn với đặc điểm từng khu vực.'),
('Hg','Thủy ngân, độc tính cao, tích lũy sinh học qua chuỗi thức ăn.',
 'Cả ba mô hình học đều gần 0: tuyến tính 0,11, rừng 0,04, KNN 0,01. MAE rất nhỏ chỉ phản ánh nồng độ vốn thấp, không phải mô hình tốt.'),
('Pb','Chì, kim loại nặng từ giao thông thủy, công nghiệp và nước thải.',
 'Rừng ngẫu nhiên đạt 0,10, hai mô hình còn lại xấp xỉ 0. RMSE lớn gấp nhiều lần MAE cho thấy sai số tập trung ở một vài mẫu có giá trị đột biến mà không mô hình nào bắt được.'),
('Cd','Cadimi, kim loại nặng độc ở nồng độ rất thấp.',
 'Cả ba mô hình học đều âm, KNN âm nhiều nhất ($-0{,}40$). Phần lớn mẫu nằm ở mức rất thấp; khi KNN lấy phải một láng giềng đột biến, sai số bình phương tăng mạnh.'),
('Cu','Đồng, nguyên tố vi lượng cần thiết nhưng độc với thủy sinh khi nồng độ cao.',
 '$R^2$ của KNN xấp xỉ 0, rừng ngẫu nhiên nhỉnh hơn với 0,15. Đầu vào hiện tại chưa đủ để ước tính đồng.'),
('Zn','Kẽm, nguyên tố vi lượng, nguồn từ công nghiệp, chống ăn mòn tàu thuyền và nước thải.',
 'KNN đạt 0,34, tuyến tính 0,08, rừng 0,16. Có tín hiệu yếu theo vị trí và thời gian, chưa đủ để sử dụng.'),
('Cr','Tổng crom, gồm các trạng thái hóa trị khác nhau, liên quan đến mạ kim loại và thuộc da.',
 'Đây là chỉ tiêu kim loại tệ nhất: KNN $-11{,}7$, rừng ngẫu nhiên $-4{,}5$. Phương sai tập kiểm tra nhỏ kết hợp với vài giá trị lớn trong tập huấn luyện làm $R^2$ giảm sâu. Mô hình trung vị ($-0{,}06$) an toàn hơn mọi mô hình học.'),
('Cr(VI)','Crom hóa trị sáu, dạng độc và linh động hơn của crom.',
 'Mọi độ đo trùng khít với tổng xianua ở cả bốn mô hình, dù là hai chất không liên quan. Đây là dấu hiệu rõ nhất về một vấn đề trong dữ liệu chứ không phải quan hệ môi trường.'),
('Mn','Mangan, thường giải phóng từ trầm tích trong điều kiện thiếu oxy.',
 'Hồi quy tuyến tính đạt 0,10, KNN $-0{,}45$. Mangan phụ thuộc điều kiện oxy hóa khử ở đáy, thông tin không có trong đầu vào.'),
('Fe','Sắt, thường đi cùng hạt lơ lửng và nước từ lục địa đổ ra.',
 'KNN đạt 0,67, rừng ngẫu nhiên 0,46, tuyến tính 0,31. Sắt liên quan đến vật chất lơ lửng và vị trí gần cửa sông, hai yếu tố có trong đầu vào. Đây là kim loại duy nhất đạt mức tham khảo tốt.')])]
def fn(i): return f'ct{i:02d}.png'
s=['\\documentclass[../DoAn.tex]{subfiles}\n\\begin{document}\nChương này xem xét lần lượt 21 chỉ tiêu đầu ra của TN1. Mỗi mục gồm ý nghĩa của chỉ tiêu, bảng và biểu đồ so sánh bốn mô hình, và nhận xét. MAE, RMSE theo đơn vị gốc của chỉ tiêu. Trong biểu đồ, RMSE được chia cho RMSE của mô hình trung vị: cột thấp hơn 1 nghĩa là tốt hơn mốc.\n']
# tổng quan
T=list(R['KNN-3']); V=[t for t in T if R['KNN-3'][t]['R2'] is not None]
A=np.array([[R[m][t]['R2'] for m in M] for t in V])
plt.figure(figsize=(6,7)); plt.imshow(np.clip(A,-1,1),aspect='auto',cmap='RdBu',vmin=-1,vmax=1); plt.colorbar(label='R² (cắt tại ±1)')
plt.xticks(range(4),L); plt.yticks(range(len(V)),V)
for i in range(len(V)):
    for j in range(4): plt.text(j,i,f'{A[i,j]:.2f}' if A[i,j]>-100 else f'{A[i,j]:.0f}',ha='center',va='center',fontsize=8,color='white' if abs(np.clip(A[i,j],-1,1))>.55 else 'black')
plt.tight_layout(); plt.savefig(fig/'nhiet.png',dpi=200); plt.close()
best={m:[t for t in V if max(M,key=lambda k:R[k][t]['R2'])==m] for m in M}
s.append('\\section{Bức tranh tổng thể}\nHình \\ref{fig:nhiet} đặt $R^2$ của bốn mô hình cạnh nhau, Bảng \\ref{tab:best} cho biết mô hình nào có $R^2$ cao nhất ở từng chỉ tiêu. Không có mô hình nào thắng ở mọi chỉ tiêu.\n\\chohinh{nhiet}{$R^2$ của bốn mô hình trên 20 chỉ tiêu}\n')
s.append('\\begin{table}[!htbp]\\centering\\small\\begin{tabular}{|l|c|p{8.5cm}|}\\hline\\textbf{Mô hình} & \\textbf{Số chỉ tiêu} & \\textbf{Danh sách}\\\\\\hline\n'+''.join(f"{L[i]} & {len(best[m])} & {'; '.join(best[m]) or '--'}\\\\\\hline\n" for i,m in enumerate(M))+'\\end{tabular}\\caption{Mô hình có $R^2$ cao nhất theo chỉ tiêu}\\label{tab:best}\\end{table}\n')
i=0
for group,items in G:
    s.append(f'\\section{{{group}}}\n')
    for name,mean,note in items:
        i+=1
        base=R['Median'][name]['RMSE']
        s.append(f'\\subsection{{{name}}}\n{mean}\n\n')
        s.append('\\begin{center}\\small\\begin{tabular}{|l|r|r|r|}\\hline\\textbf{Mô hình} & \\textbf{MAE} & \\textbf{RMSE} & \\textbf{$R^2$}\\\\\\hline\n'+''.join(f"{L[j]} & {g(R[m][name]['MAE'])} & {g(R[m][name]['RMSE'])} & {n(R[m][name]['R2'])}\\\\\\hline\n" for j,m in enumerate(M))+f'\\end{{tabular}}\\captionof{{table}}{{Kết quả của chỉ tiêu {name}}}\\end{{center}}\n')
        if base>0:
            v=[R[m][name]['RMSE']/base for m in M]
            f,a=plt.subplots(figsize=(5.5,2.3)); lg=max(v)>5
            b=a.bar(L,v,color=COL,width=.6); a.axhline(1,color='black',lw=.8,ls='--')
            if lg: a.set_yscale('log')
            a.bar_label(b,[f'{x:.2f}'.replace('.',',') for x in v],padding=2); a.margins(y=.2); a.set_ylabel('RMSE / trung vị'+(' (log)' if lg else '')); a.spines[['top','right']].set_visible(False)
            f.tight_layout(); f.savefig(fig/fn(i),dpi=180); plt.close(f)
            s.append(f'\\begin{{center}}\\includegraphics[width=0.72\\textwidth]{{figures/{fn(i)}}}\\captionof{{figure}}{{RMSE tương đối của chỉ tiêu {name}}}\\end{{center}}\n')
        s.append(note+'\n\n')
assert i==21
s.append('\\section{Khuyến nghị sử dụng}\nTổng hợp các phân tích trên, nhóm đề xuất chia đầu ra thành ba mức như Bảng \\ref{tab:muc}. Phân mức này dựa trên một lần chia của TN1 và cần được xác nhận lại bằng GroupKFold.\n\\begin{table}[!htbp]\\centering\\begin{tabular}{|p{3cm}|p{5.5cm}|p{5cm}|}\\hline\\textbf{Mức} & \\textbf{Chỉ tiêu} & \\textbf{Cách dùng}\\\\\\hline Tham khảo được & DO, độ mặn, độ trong, độ đục, Fe & Hiển thị kèm cảnh báo là giá trị ước tính\\\\\\hline Cần xác minh & As, florua, Zn & Chỉ dùng nội bộ để phân tích thêm\\\\\\hline Không sử dụng & Các chỉ tiêu còn lại & Không trả về giá trị ước tính\\\\\\hline\\end{tabular}\\caption{Ba mức sử dụng đề xuất}\\label{tab:muc}\\end{table}\n\\end{document}\n')
(here/'Chuong'/'5_Phan_tich_chi_tieu.tex').write_text(''.join(s),encoding='utf8')
