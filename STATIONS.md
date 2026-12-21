# Đối chiếu mã trạm và thử nghiệm X/Y

Ghép cột KHM với maHieu sau khi chuẩn hóa NB7 thành NB07. Bảng tọa độ có 99 mã riêng biệt, đủ cho toàn bộ 1.583 mẫu đủ nhãn. Không ghép theo số thứ tự dòng. Dùng X và Y của bảng 2021 cho mọi năm, giả định trạm không di chuyển. Chưa xác nhận hệ quy chiếu hoặc vị trí qua các năm.

## Kiểm tra liên kết trong V4

Tùy chọn thêm `--audit-model private/lib/model-data.json` vào lệnh trong README để tạo outputs/station_check.csv. Mã kiểm tra lấy vị trí V4 theo cách đối chiếu hồi cứu trong WORKBOOK.md. Phần huấn luyện X/Y không đọc JSON hay dùng nhãn để ghép tọa độ.

Kiểm tra thực nghiệm dùng phép khớp affine giữa X/Y và vĩ độ, kinh độ quy đổi gần đúng, lặp với các ngưỡng trong station_xy.py. Đây là phép phát hiện bất thường nội bộ. Các khoảng cách dưới đây là phần dư ước lượng, không phải sai số trắc địa.

- NB01–NB69 có phần dư cùng mã dưới 42 m. NB70–NB99 đều trên 1,2 km.
- Vị trí X/Y của NB70 và NB71 gần nhất với NB98 và NB99 trong V4. NB72–NB99 gần nhất với NB70–NB97 tương ứng. Cần xác minh thứ tự ghép bảng, hệ tọa độ và hai giá trị X thấp bất thường ở NB74 và NB78 trước khi sửa dữ liệu.
- Giữ nguyên tọa độ trong hai nguồn. Không tự hoán đổi mã.

## Kết quả theo mã trạm

Cùng 79 trạm huấn luyện và 20 trạm kiểm tra như WORKBOOK.md. KNN dùng K = 3, trọng số nghịch đảo khoảng cách và chuẩn hóa riêng từng đặc trưng trên tập huấn luyện. Trung vị R² của 20 chỉ tiêu có biến thiên là 0,147 khi dùng X/Y và 0,273 khi tái lập V4. Cả biểu diễn tọa độ lẫn liên kết trạm có thể thay đổi nên chưa thể quy chênh lệch cho một nguyên nhân.

| Chỉ tiêu | MAE (X/Y) | RMSE (X/Y) | R² (X/Y) | R² (V4) |
|---|---:|---:|---:|---:|
| DO | 0.16646 | 0.2571 | 0.4973 | 0.6177 |
| Độ mặn | 1.5003 | 2.8209 | 0.2948 | 0.5187 |
| Độ trong | 0.25945 | 0.43493 | 0.1007 | 0.0675 |
| Độ đục | 2.3486 | 5.3961 | 0.2889 | 0.8001 |
| Amoni | 0.029711 | 0.041437 | 0.1923 | 0.0308 |
| Phosphat | 0.0034889 | 0.010045 | -0.2522 | -0.0731 |
| Florua | 0.039729 | 0.049584 | 0.3824 | 0.4115 |
| Tổng xianua | 3.4834e-05 | 0.00012162 | 0.9211 | 0.9530 |
| Coliform | 13.39 | 38.312 | 0.0121 | -0.2547 |
| As | 0.00043932 | 0.00063203 | 0.3672 | 0.4286 |
| Hg | 4.5369e-05 | 0.00016309 | 0.0268 | 0.1570 |
| Pb | 0.00043032 | 0.0034161 | -0.3960 | 0.1853 |
| Cd | 1.0723e-05 | 8.55e-05 | -0.1220 | 0.2842 |
| Cu | 0.00028463 | 0.0010518 | -0.5724 | 0.2625 |
| Zn | 0.0055421 | 0.01562 | -0.0513 | 0.0273 |
| Cr | 0.00023032 | 0.0014261 | -0.1790 | 0.2233 |
| Cr(VI) | 3.4834e-05 | 0.00012162 | 0.9211 | 0.9530 |
| Mn | 0.0028864 | 0.0090315 | -0.0310 | 0.0602 |
| Fe | 0.020545 | 0.043665 | 0.5410 | 0.6369 |
| Tổng dầu, mỡ khoáng | 9.3675e-18 | 1.6125e-17 | N/A | N/A |
| Tổng phenol | 6.6863e-05 | 0.0002267 | 0.9157 | 0.9436 |
