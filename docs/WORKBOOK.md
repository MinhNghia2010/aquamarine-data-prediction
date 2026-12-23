# Kiểm tra dữ liệu gốc Quảng Ninh và tái lập KNN V4

| Năm | Trạm | Dòng trạm–quý | Đủ 21 biến đích |
|---|---:|---:|---:|
| 2021 | 99 | 396 | 395 |
| 2022 | 99 | 396 | 396 |
| 2023 | 99 | 396 | 396 |
| 2024 | 99 | 396 | 396 |
| 2025 | 90 | 360 | 0 |
| Toàn kỳ | 99 mã riêng biệt | 1.944 | 1.583 |

NB10 quý III/2021 thiếu Fe. Năm 2025 có 180 dòng quý I–II thiếu một số chỉ tiêu và 180 dòng quý III–IV không có số đọc được trong 24 cột đang xét. Các dòng không đủ nhãn bị loại. Ô dưới giới hạn phát hiện dùng nửa ngưỡng. Để tái lập phiên bản cũ, DO 60,5 và 596 được quy đổi thành 6,05 và 5,96 theo quy tắc chia 10 đến khi không vượt 20. Cần xác nhận hai ô này với đơn vị đo trước khi diễn giải. Không sửa Excel.

## Đối chiếu bằng bản xuất riêng

Đặt Excel tại data/Tong hop NB.2021-2025.IN.xlsx và JSON tại private/lib/model-data.json. Sau khi cài requirements.txt, chạy từ thư mục dự án.

```bash
python3 src/workbook.py "data/Tong hop NB.2021-2025.IN.xlsx" --model private/lib/model-data.json
```

Bỏ tùy chọn --model để chỉ thống kê Excel. Mã dùng 1.579 khóa duy nhất gồm ba thông số, năm, quý mã hóa và 21 nhãn để tra tọa độ 99 trạm trong bản xuất V4. Bốn dòng trùng khóa được phân biệt bằng tọa độ suy ra cho trạm. Sau khi ghép, 1.583/1.583 mẫu khớp một đối một trên 8 đặc trưng và 21 nhãn khi làm tròn 10 chữ số thập phân. Đây là đối chiếu hồi cứu có dùng nhãn để tìm lại liên kết trạm. Không dùng cách này để ghép trạm mới hoặc coi là xác minh địa lý độc lập.

## Tái lập phép chia theo mã trạm

Seed 20260711, giữ riêng 20 trạm (320 mẫu), huấn luyện trên 79 trạm (1.263 mẫu). KNN có trọng số nghịch đảo khoảng cách, K = 3. Cả 20 R² có nghĩa khớp báo cáo V4 trong sai số 0,000001. Trung vị là 0,2734 sau khi bỏ R² của biến hằng. Số 0,2842 trong báo cáo cũ tính cả biến hằng. Thí nghiệm so sánh bốn mô hình trong [results.ipynb](../notebooks/results.ipynb) dùng cách chia khác. Các kết quả dưới đây không đánh giá khả năng dự báo cho năm 2025.

| Chỉ tiêu | MAE | RMSE | R² |
|---|---:|---:|---:|
| DO | 0.14042 | 0.22421 | 0.6177 |
| Độ mặn | 1.3384 | 2.3304 | 0.5187 |
| Độ trong | 0.28705 | 0.44288 | 0.0675 |
| Độ đục | 1.7306 | 2.8609 | 0.8001 |
| Amoni | 0.03138 | 0.045391 | 0.0308 |
| Phosphat | 0.0031383 | 0.0092987 | -0.0731 |
| Florua | 0.038984 | 0.048403 | 0.4115 |
| Tổng xianua | 2.6058e-05 | 9.384e-05 | 0.9530 |
| Coliform | 15.347 | 43.176 | -0.2547 |
| As | 0.00040697 | 0.00060058 | 0.4286 |
| Hg | 3.7979e-05 | 0.00015178 | 0.1570 |
| Pb | 0.00034382 | 0.0026096 | 0.1853 |
| Cd | 9.7666e-06 | 6.8289e-05 | 0.2842 |
| Cu | 0.0002032 | 0.00072032 | 0.2625 |
| Zn | 0.0056346 | 0.015025 | 0.0273 |
| Cr | 0.00021749 | 0.0011575 | 0.2233 |
| Cr(VI) | 2.6058e-05 | 9.384e-05 | 0.9530 |
| Mn | 0.0026857 | 0.0086226 | 0.0602 |
| Fe | 0.019389 | 0.038837 | 0.6369 |
| Tổng dầu, mỡ khoáng | 9.541e-18 | 1.6273e-17 | Không xác định |
| Tổng phenol | 5.6286e-05 | 0.00018548 | 0.9436 |
