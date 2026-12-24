# Aquamarine Data Prediction

Đồ án khoa học dữ liệu về ước tính 21 chỉ tiêu môi trường nước tại thời điểm quan trắc bằng KNN đa đầu ra. Bản Python này triển khai bước suy luận dựa trên cấu trúc xuất của AquaMerge V4.

**[Ước tính chất lượng nước biển Quảng Ninh bằng KNN](notebooks/water_quality_knn.ipynb)** — Chọn **Run All** để đọc hai tệp Excel, khảo sát dữ liệu, so sánh bốn mô hình và kiểm định chéo theo trạm. Mục 4.4 dùng thêm bảng điểm V4 nếu có.

[Bảng điểm TN1 đã lưu](notebooks/results.ipynb) · [Ví dụ mô phỏng mặc định](notebooks/analysis.ipynb) · [Ghi chú đối chiếu bản PDF](docs/DOAN_CHECK.md)

[Slide thuyết trình](docs/Ghep_data.pptx) · [Dữ liệu Excel](data/) · [Mã nguồn](src/) · [Kiểm thử](tests/)

Chạy các lệnh từ thư mục gốc của dự án.

## Chạy nhanh

Dùng Python 3.9 trở lên, chỉ cần thư viện chuẩn.

```bash
python3 src/predict.py
python3 -m unittest -v
```

Ví dụ tính DO từ ba khoảng cách và ba giá trị DO đã biết cho kết quả 5,89 mg/L. Ba kiểm thử kiểm tra phép tính này, trường hợp trùng điểm và bản ghi giả lập 31 trường tại ranh giới năm theo giờ Việt Nam.

## Chạy trên dữ liệu riêng

Đặt bản xuất JSON và CSV được phép sử dụng trong thư mục private/ của máy cá nhân.

```bash
python3 src/predict.py --model private/model-data.json --input private/prediction_input_merged.csv --output predictions.csv
```

Dùng tên đầu ra mới mỗi lần. CSV cần có 10 cột dưới đây. Chương trình bỏ qua các cột dự đoán cũ. Thời gian dùng ISO 8601 kèm múi giờ. Nhập số hợp lệ cho pH, Temp, TSS và tọa độ.

| Nhóm | Trường |
|---|---|
| Ngữ cảnh | deviceSerialNumber, latestReceivedDate, latitude, longitude, region |
| Đo trực tiếp | COD, NH4, pH, Temp, TSS |
| Ước tính | 21 cột có tiền tố merged_ theo targetColumns trong JSON |

Mô hình dùng pH, nhiệt độ, TSS, vĩ độ, kinh độ, năm và hai thành phần sin/cos của quý. COD và NH4 được giữ nguyên. Sau chuẩn hóa theo tham số đã lưu, chương trình tìm 3 mẫu gần nhất theo khoảng cách Euclid, lấy trung bình theo trọng số nghịch đảo khoảng cách và giới hạn kết quả trong miền từng chỉ tiêu. Nếu có điểm trùng, chỉ lấy trung bình các điểm trùng trong ba mẫu.

## Phạm vi kiểm chứng

Đã so sánh các đầu ra theo tên cột với 19.996 bản ghi đã ghép. Với sai số tuyệt đối cho phép 0,000001, các trạm 1, 2, 4 khớp 18/21 chỉ tiêu trên mỗi dòng, lệch DO, độ mặn và phosphat. Trạm 3 khớp 19/21, lệch độ mặn và độ trong. Chưa xác định nguyên nhân. CSV lưu các ước tính, không phải nhãn thực. Chạy lại bằng lệnh dưới đây nếu đã có thư mục private/lib và private/outputs.

```bash
python3 src/audit.py private
```

## Khảo sát và huấn luyện

Chạy từ thư mục gốc, khuyến nghị Python 3.11. Mặc định chương trình tạo 400 mẫu giả lập để kiểm tra quy trình. Không sử dụng kết quả giả lập để báo cáo chất lượng thực tế.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/experiment.py
jupyter lab notebooks/analysis.ipynb
```

Nếu được phép dùng bản xuất V4, chạy `python src/experiment.py --model private/lib/model-data.json` hoặc đổi MODEL trong notebook. Kết quả cho từng chỉ tiêu lưu tại outputs/v4/metrics.csv. Dữ liệu mô phỏng ghi vào outputs/demo/metrics.csv.

### Thử nghiệm trên bản xuất V4

Bộ huấn luyện gồm 1.583 dòng, 99 cặp tọa độ. Mã chia nhóm theo tọa độ với seed 42, giữ riêng 20 nhóm (320 dòng) để đánh giá. Mỗi mô hình dùng cùng một phân hoạch. Báo cáo trung vị R² của 20 chỉ tiêu có biến thiên để tránh gộp sai số khác đơn vị.

| Mô hình | R² trung vị |
|---|---:|
| Trung vị tập huấn luyện | -0,070 |
| Hồi quy tuyến tính | 0,134 |
| Random Forest | 0,208 |
| KNN có trọng số, K = 3 | 0,371 |

KNN đạt trung vị cao nhất trên lần chia này. Kết quả chỉ mang tính thăm dò. Bản xuất đã được điền thiếu từ trước, không thể phục hồi vị trí thiếu gốc. Thí nghiệm đảo chuẩn hóa rồi học lại bộ chuẩn hóa trên tập huấn luyện. Việc tách theo tọa độ chỉ xấp xỉ tách theo mã trạm. Đây là lần chia mới, khác quy trình chọn mô hình gốc với R² trung vị 0,284. Cần dữ liệu lịch sử thô và mã trạm để kiểm chứng độc lập. Không dùng các cột merged_ làm nhãn huấn luyện.

**Cách tính R².** Tổng dầu, mỡ khoáng chỉ có một giá trị trong cả 1.583 mẫu. R² của biến này không xác định. Bản trước tính cả giá trị do sai số số học nên cho trung vị KNN 0,401. Sau khi loại chỉ tiêu hằng khỏi phép tính trung vị, kết quả là 0,371. MAE và RMSE vẫn được báo cáo đủ 21 chỉ tiêu. Xem [results/benchmark.json](results/benchmark.json) để đọc 84 dòng kết quả tổng hợp, không chứa bản ghi gốc.

## Huấn luyện từ số liệu Quảng Ninh

Đây là tùy chọn dành cho thành viên có quyền truy cập dữ liệu và mã nguồn AquaMerge. Đã thử luồng đọc Excel trên dữ liệu giả lập. Chưa chạy với Excel gốc. Chạy từ thư mục dự án đã cài requirements.txt.

1. Đặt demo_merge_strategy.py, train_optimized_merge_model.py và model_estimators.py trong private/scripts/. Chỉ sử dụng các module nội bộ đã kiểm tra.
2. Đặt Tong hop NB.2021-2025.IN.xlsx và BangToaDo_2021_cleaned.csv trong private/Data Quảng Ninh/. Nếu thiếu Excel, bộ đọc sẽ dùng bộ BangToaDo_*_cleaned.csv theo năm. Kiểm tra đủ năm trước khi chạy.
3. Cung cấp private/station_coordinates.csv với các cột station_id, latitude, longitude và một hàng cho mỗi mã trạm. Xác minh mã với nguồn tọa độ. Không mặc định thứ tự trạm trùng thứ tự tọa độ trong tệp thời tiết.
4. Chạy python src/raw_qn.py. Kết quả lưu tại private/results/qn_metrics.csv. Mã chuẩn hóa tên chỉ tiêu, mã hóa quý, bỏ dòng trùng và dòng thiếu nhãn, chia nhóm theo mã trạm và huấn luyện bốn mô hình. Đây là thử nghiệm của đồ án, chưa tái lập bước dò tham số của hệ thống.

## Chạy từ hai file Excel, không cần bản xuất mô hình

Hai tệp đã có trong `data/`. Chạy lệnh sau trong môi trường đã cài requirements.txt.

```bash
python3 src/station_xy.py "data/Tong hop NB.2021-2025.IN.xlsx" data/BangToaDo_2021_cleaned.xlsx
```

Xem [kiểm tra ghép tọa độ và kết quả từng chỉ tiêu](docs/STATIONS.md). Kết quả được ghi vào outputs/xy_metrics.csv. [Phép tái lập V4](docs/WORKBOOK.md) dùng tọa độ lấy từ bản xuất nên có mục đích khác.
