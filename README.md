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

Chưa đối chiếu toàn bộ 21 đầu ra với mô hình thật. Dữ liệu lịch sử, ma trận huấn luyện và bản xuất mô hình được giữ riêng. Các cột merged_ là giá trị ước tính, không dùng làm nhãn thực để đánh giá. Các bước tiếp theo gồm khảo sát dữ liệu lịch sử, huấn luyện lại và so sánh MAE, RMSE, R² theo từng chỉ tiêu trên tập đo độc lập.
