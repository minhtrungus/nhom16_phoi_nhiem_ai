# Cột incomelevel.value

`incomeLevel.value` là cột phân loại mức thu nhập theo chuẩn của **Ngân hàng Thế giới (World Bank)** dựa trên Tổng thu nhập quốc dân bình quân đầu người (GNI per capita). Trong 296 bản ghi của bảng, chỉ có **217 nền kinh tế độc lập** và **79 bản ghi tổng hợp**.

---

## 1. Ý nghĩa từng giá trị

* **`High income` (86):** Nhóm các nền kinh tế thu nhập cao (tương ứng nhóm *HIC* trong báo cáo của ILO).
* **`Upper middle income` (59):** Nhóm các nền kinh tế thu nhập trung bình cao.
* **`Lower middle income` (47):** Nhóm các nền kinh tế thu nhập trung bình thấp.
* **`Low income` (25):** Nhóm các nền kinh tế thu nhập thấp (tương ứng nhóm *LIC* trong báo cáo của ILO).
* **`Aggregates` (79):** Các bản ghi tổng hợp theo khu vực địa lý, khối kinh tế hoặc phân nhóm thu nhập — **không phải quốc gia độc lập**.

---

## 2. Nguyên tắc xử lý trước khi ghép dữ liệu

Bắt buộc loại bỏ toàn bộ 79 dòng `Aggregates` trước khi nối (`merge`) với bảng dữ liệu lao động ILOSTAT để tránh cộng trùng số liệu cấp quốc gia với số liệu tổng hợp toàn vùng:

```python
df_quoc_gia_sach = df_quoc_gia[df_quoc_gia["incomeLevel.value"] != "Aggregates"].copy()
```


---

# Cột lendingType.value

`lendingType.value` là cột phân loại **cơ chế cấp vốn vay và viện trợ của Ngân hàng Thế giới (World Bank)**, phản ánh mức độ phát triển và khả năng trả nợ của từng nền kinh tế.

---

## 1. Ý nghĩa từng giá trị

* **`Aggregates` (79):** Trùng khớp với 79 bản ghi tổng hợp khu vực và khối kinh tế ở cột `incomeLevel.value` — không phải quốc gia độc lập.
* **`Not classified` (72):** Các nền kinh tế không thuộc diện vay vốn phát triển của World Bank — chủ yếu là nhóm nước phát triển thu nhập cao và các vùng lãnh thổ tự trị.
* **`IBRD` (67 — *International Bank for Reconstruction and Development*):** Ngân hàng Quốc tế về Tái thiết và Phát triển — nhóm các nước thu nhập trung bình có độ tín nhiệm tài chính tốt, vay vốn theo điều kiện gần với lãi suất thị trường.
* **`IDA` (59 — *International Development Association*):** Hiệp hội Phát triển Quốc tế — nhóm các quốc gia nghèo nhất (thu nhập thấp, hạn chế khả năng vay thương mại), nhận viện trợ không hoàn lại (*grants*) hoặc tín dụng ưu đãi lãi suất bằng $0$ / rất thấp.
* **`Blend` (19):** Nhóm chuyển tiếp ("lai") — được tiếp cận đồng thời cả nguồn vốn ưu đãi lãi suất thấp từ **IDA** lẫn nguồn vốn vay điều kiện thị trường từ **IBRD**.

---

## 2. Lưu ý khi ghép dữ liệu với ILOSTAT

Khi nối (`merge`) bảng quốc gia với dữ liệu lao động ILOSTAT để đối chiếu với báo cáo của ILO, cần ưu tiên phân nhóm theo **`incomeLevel.value`** vì cột này khớp trực tiếp với 4 bậc thu nhập trong nghiên cứu của ILO (*High, Upper-middle, Lower-middle, Low income*), thay vì dùng `lendingType.value` vốn gộp chung các nước phát triển vào nhãn `Not classified`.