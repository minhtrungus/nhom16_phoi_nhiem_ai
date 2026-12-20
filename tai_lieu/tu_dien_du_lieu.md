
# Từ điển dữ liệu

Tài liệu này mô tả nguồn, cấu trúc, kiểu dữ liệu, đơn vị, miền giá trị, ý nghĩa, quy tắc xử lý giá trị thiếu và quy trình tạo ra dữ liệu của ba nguồn: ILOSTAT, ILO–NASK và World Bank.

Từ điển được cập nhật dựa trên cấu trúc thực tế của các tệp dữ liệu đã tải và kết quả kiểm tra bằng Python. Những ý nghĩa chưa được xác nhận bằng metadata hoặc tài liệu nghiên cứu được ghi chú rõ ràng, tránh diễn giải vượt quá thông tin nguồn.

## 1. Dữ liệu việc làm ILOSTAT

### 1.1. Thông tin nguồn

| Thuộc tính               | Nội dung                                                                                    |
| ------------------------ | ------------------------------------------------------------------------------------------- |
| Tổ chức                  | International Labour Organization (ILO)                                                     |
| Nguồn                    | ILOSTAT                                                                                     |
| Mã chỉ tiêu              | `EMP_TEMP_SEX_OC2_NB_A`                                                                     |
| Nội dung                 | Việc làm theo giới tính và nhóm nghề nghiệp                                                 |
| Phân loại nghề nghiệp    | ISCO-08, cấp 2                                                                              |
| API                      | `https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_OC2_NB_A&type=code&format=.csv`   |
| Đường dẫn lưu            | `data/raw/EMP_TEMP_SEX_OC2_NB_A.csv`                                                        |
| Định dạng tệp lưu        | CSV                                                                                         |
| Mục đích sử dụng         | Cung cấp số liệu việc làm theo quốc gia, năm, giới tính và nhóm nghề nghiệp                 |
| Kích thước               | 61.681.624 bytes                                                                            |

### 1.2. Cấu trúc thực tế

Kết quả kiểm tra DataFrame:

- Số dòng: 222.107
- Số cột: 11
- Các cột thực tế:

| Trường dữ liệu         | Kiểu dữ liệu    |  Số giá trị thiếu |                                            Ý nghĩa                                         |
| ---------------------- | --------------- | ----------------: | ------------------------------------------------------------------------------------------ |
| `ref_area.label`       | Chuỗi           |                 0 | Nhãn quốc gia hoặc khu vực thống kê                                                        |
| `source.label`         | Chuỗi           |                 0 | Nhãn nguồn cung cấp số liệu                                                                |
| `indicator.label`      | Chuỗi           |                 0 | Nhãn chỉ tiêu thống kê                                                                     |
| `sex.label`            | Chuỗi           |                 0 | Nhãn nhóm giới tính                                                                        |
| `classif1.label`       | Chuỗi           |                 0 | Nhãn phân loại thứ nhất, phân loại nhóm nghề nghiệp của ILOSTAT                            |
| `time`                 | Số nguyên       |                 0 | Năm thống kê                                                                               |
| `obs_value`            | Số thực         |             9.487 | Giá trị quan sát                                                                           |
| `obs_status.label`     | Chuỗi           |           184.773 | Nhãn trạng thái quan sát                                                                   |
| `note_classif.label`   | Chuỗi           |           221.852 | Ghi chú về phân loại                                                                       |
| `note_indicator.label` | Chuỗi           |           203.186 | Ghi chú về chỉ tiêu                                                                        |
| `note_source.label`    | Chuỗi           |                 0 | Ghi chú về nguồn dữ liệu                                                                   |

**Thống kê cấu trúc:**

- Tổng số dòng: 222.107.
- Tổng số cột: 11.
- Không có giá trị thiếu ở các trường định danh và nhãn chính gồm `ref_area.label`, `source.label`, `indicator.label`, `sex.label`, `classif1.label`, `time`.
- `obs_value` có 9.487 giá trị thiếu.
- Tổng cộng có 619.298 giá trị thiếu, không có cột trùng tên, không có quan sát trùng nhau.
- Các trường trạng thái và ghi chú có tỷ lệ thiếu lớn; không được mặc định các giá trị thiếu này là lỗi dữ liệu.

Lưu ý: Khi đọc dữ liệu, pandas phát sinh `DtypeWarning` tại cột `note_classif.label` do cột có kiểu dữ liệu không đồng nhất. Có thể sử dụng `low_memory=False` để pandas suy luận kiểu dữ liệu trên toàn bộ tệp.

### 1.3. Quy tắc xử lý

- Giữ nguyên dữ liệu gốc trong thư mục `data/raw/`.
- Sử dụng tên cột thực tế từ tệp nguồn, không tự giả định các tên như `ref_area`, `sex` hoặc `isco2`.
- Giữ các mã định danh và mã phân loại dưới dạng chuỗi khi thực hiện chuẩn hóa.
- Chuyển năm thống kê sang số nguyên khi hợp lệ.
- Chuyển giá trị quan sát sang kiểu số phù hợp.
- Không tự động thay giá trị thiếu bằng 0.
- Kiểm tra bản ghi trùng theo các chiều phân loại và năm thống kê.
- Giữ các trường trạng thái hoặc chất lượng quan sát nếu chúng có trong dữ liệu nguồn.
- Theo nhãn chỉ tiêu trong metadata ILOSTAT, `obs_value` được tính bằng nghìn người (thousands). Vì vậy, các giá trị trong cột này phải được diễn giải theo đơn vị nghìn người, không phải số người.

## 2. Dữ liệu điểm phơi nhiễm GenAI ILO–NASK

### 2.1. Thông tin nguồn

| Thuộc tính          | Nội dung                                                                                                                    |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Tổ chức             | International Labour Organization (ILO) và NASK                                                                             |
| Công trình          | Generative AI and Jobs: A Refined Global Index of Occupational Exposure                                                     |
| Năm công bố         | 2025                                                                                                                        |
| Tệp nguồn           | `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`                                                                                |
| Đường dẫn lưu       | `data/external/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`                                                                  |
| Định dạng           | Excel (`.xlsx`)                                                                                                             |
| Nguồn tải           | `https://github.com/pgmyrek/2025_GenAI_scores_ISCO08/blob/main/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`                  |
| Mục đích sử dụng    | Cung cấp thông tin về nhiệm vụ và điểm phơi nhiễm GenAI theo nghề nghiệp để kết hợp với số liệu việc làm                    |
| Kích thước          | 2.039.901 bytes                                                                                                             |

### 2.2. Cấu trúc thực tế

Kết quả kiểm tra bằng `pandas.read_excel()`:

- Số dòng: 3.265.
- Số cột: 21.
- Có 427 mã nghề nghiệp `ISCO_08` duy nhất.
- Có 14 giá trị `taskID` duy nhất.

#### 2.2.1. Từ điển các trường

| Trường dữ liệu                    | Kiểu dữ liệu  | Số giá trị thiếu     | Ý nghĩa                                                                                        |
| --------------------------------- | ------------- | -------------------: | ---------------------------------------------------------------------------------------------- |
| `label4d`                         | Chuỗi         |                    0 | Trường nhãn phân loại cấp 4; cần đối chiếu tài liệu nguồn để xác nhận nội dung                 |
| `label1d`                         | Chuỗi         |                    0 | Trường nhãn phân loại cấp 1; cần đối chiếu tài liệu nguồn để xác nhận nội dung                 |
| `ISCO_08`                         | Số nguyên     |                    0 | Mã nghề nghiệp theo hệ thống ISCO-08                                                           |
| `Title`                           | Chuỗi         |                    0 | Tên nghề nghiệp tương ứng                                                                      |
| `taskID`                          | Số nguyên     |                    0 | Số thứ tự nhiệm vụ trong phạm vi một nghề nghiệp                                               |
| `Task_ISCO`                       | Chuỗi         |                    0 | Nội dung mô tả nhiệm vụ thuộc nghề nghiệp tương ứng                                            |
| `score_2023`                      | Số thực       |                    2 | Trường điểm năm 2023; cần đối chiếu phương pháp nghiên cứu để xác định cách tính               |
| `Weaviate Status`                 | Chuỗi         |                    0 | Trường trạng thái Weaviate                                                                     |
| `predicted_score_2025_gpt4o`      | Số thực       |                    3 | Điểm dự đoán năm 2025 từ GPT-4o                                                                |
| `prediction_justification_gpt4o`  | Chuỗi         |                    0 | Nội dung giải thích dự đoán từ GPT-4o                                                          |
| `weaviate_status_gemini`          | Chuỗi         |                    0 | Trường trạng thái Weaviate liên quan đến kết quả Gemini                                        |
| `predicted_score_2025_gemini`     | Số thực       |                    1 | Điểm dự đoán năm 2025 từ Gemini                                                                |
| `prediction_justification_gemini` | Chuỗi         |                    0 | Nội dung giải thích dự đoán từ Gemini                                                          |
| `score_2025`                      | Số thực       |                    0 | Trường điểm năm 2025; cần đối chiếu phương pháp nghiên cứu để xác định cách tính               |
| `source`                          | Chuỗi         |                    0 | Thông tin nguồn của dữ liệu                                                                    |
| `mean_score_2023`                 | Số thực       |                    0 | Trường điểm trung bình năm 2023                                                                |
| `mean_score_2025`                 | Số thực       |                    0 | Trường điểm trung bình năm 2025                                                                |
| `SD_2023`                         | Số thực       |                    0 | Trường độ lệch chuẩn năm 2023                                                                  |
| `SD_2025`                         | Số thực       |                    0 | Trường độ lệch chuẩn năm 2025                                                                  |
| `potential25`                     | Chuỗi         |                    0 | Nhóm phân loại tiềm năng phơi nhiễm năm 2025                                                   |
| `potential23`                     | Chuỗi         |                    0 | Nhóm phân loại tiềm năng tác động năm 2023                                                     |

#### 2.2.2. Miền giá trị của các trường phân loại

**Trường `potential25`:**

| Giá trị               |    Số bản ghi   |
| --------------------- | --------------: |
| `Not Exposed`         |           1.765 |
| `Minimal Exposure`    |             707 |
| `Exposed: Gradient 1` |             143 |
| `Exposed: Gradient 2` |             305 |
| `Exposed: Gradient 3` |             266 |
| `Exposed: Gradient 4` |              79 |
| **Tổng**         | **3.265** |

**Trường `potential23`:**

| Giá trị                  |    Số bản ghi   |
| ------------------------ | --------------: |
| `Not affected`           |           2.050 |
| `The Big Uknown`         |             594 |
| `Augmentation Potential` |             500 |
| `Automation Potential`   |             121 |
| **Tổng**                 |       **3.265** |

Các nhãn được giữ nguyên theo dữ liệu nguồn, kể cả cách viết `The Big Uknown`. Không tự ý sửa chính tả hoặc gộp nhóm khi chưa đối chiếu tài liệu gốc.

#### 2.2.3. Cấu trúc định danh và tính duy nhất

Dữ liệu có cấu trúc nghề nghiệp – nhiệm vụ:

- `ISCO_08` xác định nghề nghiệp.
- `taskID` đánh số thứ tự nhiệm vụ trong phạm vi nghề nghiệp.
- `Task_ISCO` mô tả nội dung nhiệm vụ tương ứng.
- `taskID` không phải mã định danh duy nhất trên toàn bộ bảng vì giá trị này được đánh số lại ở từng nghề nghiệp.

Kiểm tra tính duy nhất:

```python
df_diem.duplicated(["ISCO_08", "taskID"]).sum()
# 0
```

Kết quả cho thấy không có bản ghi trùng theo cặp (`ISCO_08`, `taskID`). Do đó, cặp trường này thỏa mãn tính duy nhất trên dữ liệu hiện tại và có thể được sử dụng làm khóa ứng viên (candidate key) cho từng bản ghi nhiệm vụ.

### 2.3. Quy tắc xử lý

- Đọc tệp bằng `pandas.read_excel()`.
- Giữ mã nghề nghiệp dưới dạng chuỗi khi chuẩn hóa để tránh xử lý nhầm mã phân loại như đại lượng số.
- Giữ `taskID` như mã thứ tự nhiệm vụ, không sử dụng như biến định lượng.
- Chuyển các trường điểm sang kiểu số khi cần thiết.
- Kiểm tra giá trị thiếu ở các trường điểm.
- Kiểm tra tính duy nhất theo cặp (`ISCO_08`, `taskID`).
- Không tự thay điểm thiếu bằng 0.
- Không diễn giải điểm phơi nhiễm kỹ thuật thành xác suất mất việc.
- Giữ nguyên tệp Excel nguồn, chỉ thực hiện chuẩn hóa trên dữ liệu đọc vào bộ nhớ hoặc dữ liệu trung gian.
- Đối chiếu tài liệu nghiên cứu trước khi xác định đơn vị, thang đo và công thức của các trường điểm.

## 3. Dữ liệu quốc gia World Bank

### 3.1. Thông tin nguồn

| Thuộc tính                            | Nội dung                                                                                                   |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Tổ chức                               | World Bank                                                                                                 |
| Nguồn                                 | World Bank API – Country                                                                                   |
| API                                   | `https://api.worldbank.org/v2/country?format=json&per_page=400`                                            |
| Đường dẫn lưu                         | `data/external/world_bank_countries.json`                                                                  |
| Định dạng                             | JSON                                                                                                       |
| Số bản ghi theo phản hồi hiện tại     | 296 bản ghi: 217 quốc gia và vùng lãnh thổ, 79 dòng tổng hợp vùng có `region.id` và `incomeLevel.id` bằng NA   |
| Mục đích sử dụng                      | Cung cấp thông tin định danh, khu vực địa lý và nhóm thu nhập của quốc gia                                 |
| Kích thước                            | 113.954 bytes                                                                                              |

### 3.2. Cấu trúc dữ liệu

Phản hồi API gồm hai phần:

- Phần tử thứ nhất: thông tin phân trang, gồm `page`, `pages`, `per_page`, `total`.
- Phần tử thứ hai: danh sách đối tượng quốc gia và khu vực.

### 3.3. Từ điển các trường

| Trường dữ liệu         | Kiểu dữ liệu                        | Ý nghĩa                                                             |
| ---------------------- | ----------------------------------- | ------------------------------------------------------------------- |
| `id`                   | Chuỗi                               | Mã quốc gia hoặc khu vực theo World Bank                            |
| `iso2Code`             | Chuỗi                               | Mã định danh ISO hai ký tự hoặc mã tương ứng của World Bank         |
| `name`                 | Chuỗi                               | Tên quốc gia hoặc khu vực                                           |
| `region.id`            | Chuỗi                               | Mã khu vực địa lý                                                   |
| `region.iso2code`      | Chuỗi                               | Mã khu vực                                                          |
| `region.value`         | Chuỗi                               | Tên khu vực địa lý                                                  |
| `adminregion.id`       | Chuỗi                               | Mã khu vực hành chính phục vụ phân loại của World Bank              |
| `adminregion.iso2code` | Chuỗi                               | Mã khu vực hành chính                                               |
| `adminregion.value`    | Chuỗi                               | Tên khu vực hành chính                                              |
| `incomeLevel.id`       | Chuỗi                               | Mã nhóm thu nhập                                                    |
| `incomeLevel.iso2code` | Chuỗi                               | Mã nhóm thu nhập                                                    |
| `incomeLevel.value`    | Chuỗi                               | Tên nhóm thu nhập                                                   |
| `lendingType.id`       | Chuỗi                               | Mã loại hình cho vay                                                |
| `lendingType.iso2code` | Chuỗi                               | Mã loại hình cho vay                                                |
| `lendingType.value`    | Chuỗi                               | Tên loại hình cho vay                                               |
| `capitalCity`          | Chuỗi                               | Tên thủ đô                                                          |
| `longitude`            | Chuỗi / số thực sau chuyển đổi      | Kinh độ                                                             |
| `latitude`             | Chuỗi / số thực sau chuyển đổi      | Vĩ độ                                                               |

### 3.4. Quy tắc xử lý

- Đọc dữ liệu JSON bằng thư viện `json`.
- Tách danh sách quốc gia khỏi phần metadata phân trang.
- Giữ các mã quốc gia và mã phân loại dưới dạng chuỗi.
- Chuyển kinh độ và vĩ độ sang kiểu số khi giá trị hợp lệ.
- Một số đối tượng là vùng tổng hợp, không phải quốc gia riêng lẻ.
- Các trường như thủ đô, kinh độ, vĩ độ hoặc thông tin phân loại có thể để trống.
- Không tự điền các giá trị thiếu nếu không có nguồn bổ sung đáng tin cậy.

## 4. Nguyên tắc quản lý và kiểm tra dữ liệu

| Nguồn      | Thư mục          | Định dạng                  | Cách đọc              |
| ---------- | ---------------- | -------------------------- | --------------------- |
| ILOSTAT    | `data/raw/`      | CSV theo định dạng API     | `pandas.read_csv()`   |
| ILO–NASK   | `data/external/` | XLSX                       | `pandas.read_excel()` |
| World Bank | `data/external/` | JSON                       | `json.load()`         |

Các nguyên tắc chung:

1. Phân biệt dữ liệu gốc với dữ liệu trung gian và dữ liệu đã làm sạch.
2. Không chỉnh sửa trực tiếp các tệp dữ liệu nguồn.
3. Kiểm tra định dạng thực tế của tệp trước khi lựa chọn hàm đọc.
4. Giữ nguyên các mã định danh dưới dạng chuỗi khi chuẩn hóa.
5. Ghi nhận nguồn, giấy phép sử dụng của từng tệp.
6. Không mặc định giá trị thiếu đồng nghĩa với giá trị bằng 0.
7. Cập nhật từ điển dữ liệu khi thay đổi tên cột, kiểu dữ liệu hoặc quy tắc xử lý.
8. Đối chiếu metadata và tài liệu phương pháp của nguồn trước khi diễn giải các trường điểm hoặc biến phân loại.

## 5. Quy trình nạp và kiểm tra dữ liệu trong chương trình

Việc nạp dữ liệu được tổ chức thông qua lớp cơ sở `NguonDuLieu` trong module `lop_co_so.py`.

### 5.1. Chức năng chung

| Thành phần       | Vai trò                                                                        |
| ---------------- | ------------------------------------------------------------------------------ |
| `NguonDuLieu`    | Lớp cơ sở định nghĩa cấu trúc chung cho các nguồn dữ liệu                      |
| `nap()`          | Phương thức trừu tượng, được lớp con triển khai để đọc dữ liệu                 |
| `kiem_tra_cot()` | Kiểm tra sự tồn tại của các cột bắt buộc                                       |
| `ten_nguon`      | Xác định tên lớp nguồn dữ liệu                                                 |
| `__repr__()`     | Cung cấp thông tin đại diện của đối tượng nguồn dữ liệu                        |

### 5.2. Quy trình thực hiện

1. Khởi tạo đối tượng nguồn dữ liệu với đường dẫn tệp và cấu hình dự án.
2. Lớp con triển khai phương thức `nap()` để đọc dữ liệu từ định dạng tương ứng.
3. Kiểm tra các cột bắt buộc bằng `kiem_tra_cot()`.
4. Nếu thiếu cột bắt buộc, chương trình phát sinh `ThieuCotError`.
5. Nếu cấu trúc dữ liệu hợp lệ, trả về DataFrame để chuyển sang các bước xử lý tiếp theo.

### 5.3. Phạm vi kiểm tra

Lớp `NguonDuLieu` chỉ thực hiện kiểm tra sự tồn tại của các cột bắt buộc. Việc kiểm tra kiểu dữ liệu, giá trị thiếu, miền giá trị, bản ghi trùng và chuẩn hóa dữ liệu được thực hiện ở các bước xử lý chuyên biệt tiếp theo.

## 6. Từ điển bảng dữ liệu sạch
Bảng dữ liệu sạch là đầu ra của lớp BoLamSach. Đầu vào là bảng đã nối từ ba nguồn do `BoNoiDuLieu` tạo; `BoLamSach` sửa kiểu, chuẩn hoá danh mục, bỏ bản ghi trùng và bỏ dòng thiếu cột bắt buộc.

Bảng dưới đây mô tả tên cột, nguồn dữ liệu, kiểu dữ liệu, đơn vị, miền giá trị, ý nghĩa và cách xử lý giá trị thiếu của từng trường.

| Cột	                  | Nguồn	                  | Kiểu          | Đơn vị        | Miền giá trị	                         | Ý nghĩa	                                            | Khi thiếu               |
| ----------------------- | ------------------------- | ------------- | ------------- | ---------------------------------------- | ---------------------------------------------------- |------------------------ |
| `ref_area`              | ILOSTAT ref_area.label	  | Chuỗi	      | —	          | 123 tên nước (2022–2025)	             | Tên nước tiếng Anh theo ILOSTAT	                    | Bỏ dòng                 |
| `source`                | ILOSTAT source.label	  | Chuỗi	      | —	          | 44 nguồn khảo sát	                     | Nguồn khảo sát cung cấp số liệu việc làm	            | Giữ dòng                |
| `sex`                   | ILOSTAT sex.label	      | Chuỗi	      | —	          | SEX_T, SEX_M, SEX_F, SEX_O	             | Tổng, nam, nữ, khác	                                | Bỏ dòng                 |
| `time`                  | ILOSTAT time	          | Số nguyên     | Năm           | 2022–2025	                             | Năm thống kê	                                        | Bỏ dòng                 |
| `isco2`	              | ILOSTAT classif1.label	  | Chuỗi 2 ký tự | —	          | 43 giá trị: 01–03, 11–96                 | Nhóm nghề ISCO-08 cấp 2, giữ số 0 đầu	            | Bỏ dòng                 |
| `Title`                 | ILO–NASK Title            | Chuỗi         | —             | Tên nhóm nghề ISCO-08 lấy theo mã 4 số đầu | Tên nghề dùng cho nhãn biểu đồ top nghề              | Giữ dòng, có thể trống với isco2 01–03 |
| `obs_value`             | ILOSTAT obs_value	      | Số thực	      | Nghìn người   | 0–153.371,533 trước làm sạch	         | Số việc làm theo nhóm phân loại	                    | Thiếu hoặc âm: bỏ dòng  |
| `diem_phoi_nhiem_isco2` | ILO–NASK	              | Số thực	      | Điểm	      | 0,107–0,632; 40 nhóm nghề                | Điểm phơi nhiễm GenAI tổng hợp theo nhóm nghề cấp 2  | Giữ dòng                |
| `ma_vung`	              | World Bank region.id	  | Chuỗi         | —	          | `EAS`, `ECS`, `LCN`, `MEA`, `SAS`, `SSF` | Mã vùng địa lý của quốc gia	                        | Giữ dòng                |
| `ma_thu_nhap`	          | World Bank incomeLevel.id | Chuỗi	      | —	          | `HIC`, `LIC`, `LMC`, `UMC`               | Mã nhóm thu nhập của quốc gia	                    | Giữ dòng                |

## 7. Quyết định làm sạch dữ liệu


| Khuyết tật                                     | Cách xử lý                                       | Lý do chọn cách đó                                                                                                                    |
| :--------------------------------------------- | :----------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------- |
| Dòng không phải ISCO-08 2 số (tổng, X, ISCO-88) | Bỏ ở khâu nạp, 2.330 dòng                        | Chỉ giữ các nhóm nghề ISCO-08 cấp 2 phù hợp với bảng điểm phơi nhiễm; ISCO-88 là hệ thống phân loại khác                               |
| Điểm lặp theo nhiệm vụ                         | Dùng trung bình đơn giản khi gộp theo nghề 4 số, rồi lên 2 số                  | Cần đưa điểm từ cấp nhiệm vụ lên cấp nghề; trung bình thẳng cân theo số nhiệm vụ có thể tạo kết quả khác với trung bình theo nghề 4 số. Dùng trung bình đơn giản vì ILOSTAT không có trọng số |
| `obs_value` thiếu                              | Bỏ dòng, 2.073 dòng                               | Không có căn cứ để suy đoán số việc làm; điền 0 sẽ làm sai tổng việc làm và trọng số phân tích                                         |
| `obs_value` âm                                 | Bỏ dòng, 0 trường hợp                             | Giá trị âm không phù hợp với ý nghĩa số lượng việc làm; giữ lại có thể làm giảm sai tổng việc làm                                      |
| Thiếu `ref_area`                               | Bỏ dòng, 4.592 dòng (tổng số dòng bị loại ở bước xử lý thiếu là 6.420 dòng) | Không xác định được quốc gia cho quan sát, cần thiết cho phân tích theo nước và nhóm thu nhập                   |
| Thiếu điểm hoặc nhóm thu nhập                  | Giữ dòng (isco2 01 02 03 không có điểm trong xlsx)| Loại bỏ sẽ làm mất các quan sát việc làm, khiến tổng việc làm theo quốc gia hoặc nhóm nghề bị sai lệch                                 |
| Bản ghi trùng                                  | `drop_duplicates` sau chuẩn hóa, 44 dòng          | Loại bỏ các quan sát lặp để tránh tính một bản ghi nhiều lần                                                                           |
| Kiểu sai                                       | `to_numeric(errors="coerce")`, 0 ô                | Chuyển các giá trị có thể đọc thành số; giá trị không hợp lệ trở thành thiếu để xử lý tiếp                                             |
| Danh mục chưa chuẩn                            | Bỏ khoảng trắng, đổi nhãn giới sang `SEX_*`, 41.007 ô | Đưa các giá trị phân loại về định dạng thống nhất để lọc, ghép và phân tích                                                            |
