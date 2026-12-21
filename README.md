# Aquamarine Data Prediction

Đồ án khoa học dữ liệu về ước tính 21 chỉ tiêu môi trường nước tại thời điểm quan trắc bằng KNN đa đầu ra. Bản Python này triển khai bước suy luận dựa trên cấu trúc xuất của AquaMerge V4.

## Chạy nhanh

Dùng Python 3.9 trở lên, chỉ cần thư viện chuẩn.

```bash
python3 predict.py
python3 -m unittest -v
```

Ví dụ tính DO từ ba khoảng cách và ba giá trị DO đã biết cho kết quả 5,89 mg/L. Ba kiểm thử kiểm tra phép tính này, trường hợp trùng điểm và bản ghi giả lập 31 trường tại ranh giới năm theo giờ Việt Nam.

## Chạy trên dữ liệu riêng

Đặt bản xuất JSON và CSV được phép sử dụng trong thư mục private/ của máy cá nhân.

```bash
python3 predict.py --model private/model-data.json --input private/prediction_input_merged.csv --output predictions.csv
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
python3 audit.py private
```

## Khảo sát và huấn luyện

Chạy từ thư mục gốc, khuyến nghị Python 3.11. Mặc định chương trình tạo 400 mẫu giả lập để kiểm tra quy trình. Không sử dụng kết quả giả lập để báo cáo chất lượng thực tế.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python experiment.py
jupyter lab analysis.ipynb
```

Nếu được phép dùng bản xuất V4, chạy `python experiment.py --model private/lib/model-data.json` hoặc đổi MODEL trong notebook. Kết quả cho từng chỉ tiêu lưu tại outputs/v4/metrics.csv. Dữ liệu mô phỏng ghi vào outputs/demo/metrics.csv.

### Thử nghiệm trên bản xuất V4

Bộ huấn luyện gồm 1.583 dòng, 99 cặp tọa độ. Mã chia nhóm theo tọa độ với seed 42, giữ riêng 20 nhóm (320 dòng) để đánh giá. Mỗi mô hình dùng cùng một phân hoạch. Báo cáo trung vị R² của 21 chỉ tiêu để tránh gộp sai số khác đơn vị.

| Mô hình | R² trung vị |
|---|---:|
| Trung vị tập huấn luyện | -0,059 |
| Hồi quy tuyến tính | 0,161 |
| Random Forest | 0,158 |
| KNN có trọng số, K = 3 | 0,401 |

KNN đạt trung vị cao nhất trên lần chia này. Kết quả chỉ mang tính thăm dò. Bản xuất đã được điền thiếu từ trước, không thể phục hồi vị trí thiếu gốc. Thí nghiệm đảo chuẩn hóa rồi học lại bộ chuẩn hóa trên tập huấn luyện. Việc tách theo tọa độ chỉ xấp xỉ tách theo mã trạm. Đây là lần chia mới, khác quy trình chọn mô hình gốc với R² trung vị 0,284. Cần dữ liệu lịch sử thô và mã trạm để kiểm chứng độc lập. Không dùng các cột merged_ làm nhãn huấn luyện.
