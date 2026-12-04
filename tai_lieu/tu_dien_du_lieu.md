
# Từ điển dữ liệu

Tài liệu này mô tả nguồn, cấu trúc, kiểu dữ liệu, đơn vị, miền giá trị, ý nghĩa, quy tắc xử lý giá trị thiếu và quy trình tạo ra dữ liệu của ba nguồn: ILOSTAT, ILO–NASK và World Bank. Tài liệu được cập nhật cùng các pull request liên quan đến tải, đọc, kiểm tra và chuẩn hóa dữ liệu.

## 1. Dữ liệu việc làm ILOSTAT

### 1.1. Thông tin nguồn

| Thuộc tính              | Nội dung                                                                                      |
| ------------------------- | ---------------------------------------------------------------------------------------------- |
| Tổ chức                 | International Labour Organization (ILO)                                                        |
| Nguồn                    | ILOSTAT                                                                                        |
| Mã chỉ tiêu            | `EMP_TEMP_SEX_OC2_NB_A`                                                                      |
| Nội dung                 | Việc làm theo giới tính và nhóm nghề nghiệp                                            |
| Phân loại nghề nghiệp | ISCO-08, cấp 2                                                                                |
| API                       | `https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_OC2_NB_A&type=code&format=.csv.gz` |
| Đường dẫn lưu        | `data/raw/EMP_TEMP_SEX_OC2_NB_A.csv.gz` nếu tải trực tiếp từ API                        |
| Định dạng API          | CSV nén GZIP                                                                                  |
| Mục đích sử dụng     | Cung cấp số liệu việc làm theo quốc gia, năm, giới tính và nhóm nghề nghiệp       |

### 1.2. Các trường dữ liệu

Các trường cần kiểm tra trực tiếp từ header của tệp tải về trước khi chốt tên cột:

| Trường dữ liệu     | Kiểu dữ liệu       | Ý nghĩa                                                            | Đơn vị / miền giá trị                                      |
| ---------------------- | --------------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `ref_area`           | Chuỗi                | Mã quốc gia hoặc khu vực thống kê                              | Mã ILOSTAT                                                      |
| `sex`                | Chuỗi                | Nhóm giới tính được thống kê                                 | Mã phân loại giới tính                                      |
| `isco2`              | Chuỗi                | Mã nhóm nghề nghiệp ISCO-08 cấp 2                               | Mã nghề nghiệp                                                |
| `time`               | Số nguyên           | Năm thống kê                                                      | Năm dương lịch                                               |
| `obs_value`          | Số thực             | Giá trị quan sát về việc làm                                   | Theo đơn vị được quy định trong metadata của chỉ tiêu |
| Các trường bổ sung | Theo dữ liệu nguồn | Thông tin nguồn, trạng thái và chất lượng quan sát nếu có | Theo metadata ILOSTAT                                            |

### 1.3. Quy tắc xử lý

- Giữ nguyên dữ liệu gốc trong thư mục `data/raw/`.
- Giữ các mã quốc gia, giới tính và nghề nghiệp dưới dạng chuỗi.
- Chuyển năm thống kê sang số nguyên khi hợp lệ.
- Chuyển giá trị quan sát sang kiểu số phù hợp.
- Không tự động thay giá trị thiếu bằng 0.
- Kiểm tra bản ghi trùng theo các chiều phân loại và năm thống kê.
- Giữ các trường trạng thái hoặc chất lượng quan sát nếu chúng có trong dữ liệu nguồn.

## 2. Dữ liệu điểm phơi nhiễm GenAI ILO–NASK

### 2.1. Thông tin nguồn

| Thuộc tính          | Nội dung                                                                                                    |
| --------------------- | ------------------------------------------------------------------------------------------------------------ |
| Tổ chức             | International Labour Organization (ILO) và NASK                                                             |
| Công trình          | Generative AI and Jobs: A Refined Global Index of Occupational Exposure                                      |
| Năm công bố        | 2025                                                                                                         |
| Tệp nguồn           | `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`                                                               |
| Đường dẫn lưu    | `data/external/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`                                                 |
| Định dạng          | Excel (`.xlsx`)                                                                                            |
| Nguồn tải           | `https://github.com/pgmyrek/2025_GenAI_scores_ISCO08/blob/main/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` |
| Mục đích sử dụng | Cung cấp điểm phơi nhiễm GenAI theo nghề nghiệp để kết hợp với số liệu việc làm              |

### 2.2. Các trường dữ liệu

Các trường dưới đây là những trường dự kiến sử dụng trong quá trình nối dữ liệu; cần xác nhận tên cột thực tế trong workbook.

| Trường dữ liệu              | Kiểu dữ liệu       | Ý nghĩa                                                                     | Đơn vị / miền giá trị                   |
| ------------------------------- | --------------------- | ----------------------------------------------------------------------------- | --------------------------------------------- |
| Mã nghề nghiệp ISCO-08       | Chuỗi                | Mã nghề nghiệp tương ứng với điểm phơi nhiễm                       | Mã ISCO-08                                   |
| Điểm phơi nhiễm GenAI       | Số thực             | Mức độ phơi nhiễm kỹ thuật của nghề nghiệp trước năng lực GenAI | Thang điểm theo phương pháp nghiên cứu |
| Các trường phân loại khác | Theo dữ liệu nguồn | Thông tin phân nhóm hoặc điểm thành phần nếu có                     | Theo tài liệu nghiên cứu                  |

### 2.3. Quy tắc xử lý

- Đọc tệp bằng `pandas.read_excel()`.
- Giữ mã nghề nghiệp dưới dạng chuỗi.
- Chuyển các trường điểm sang kiểu số.
- Kiểm tra giá trị thiếu và các mã nghề nghiệp trùng lặp.
- Không tự thay điểm thiếu bằng 0.
- Không diễn giải điểm phơi nhiễm kỹ thuật thành xác suất mất việc.
- Giữ nguyên tệp Excel nguồn, chỉ thực hiện chuẩn hóa trên dữ liệu đọc vào bộ nhớ hoặc dữ liệu trung gian.

## 3. Dữ liệu quốc gia World Bank

### 3.1. Thông tin nguồn

| Thuộc tính                            | Nội dung                                                                               |
| --------------------------------------- | --------------------------------------------------------------------------------------- |
| Tổ chức                               | World Bank                                                                              |
| Nguồn                                  | World Bank API – Country                                                               |
| API                                     | `https://api.worldbank.org/v2/country?format=json&per_page=400`                       |
| Đường dẫn lưu                      | `data/external/world_bank_countries.json`                                             |
| Định dạng                            | JSON                                                                                    |
| Số bản ghi theo phản hồi hiện tại | 296                                                                                     |
| Mục đích sử dụng                   | Cung cấp thông tin định danh, khu vực địa lý và nhóm thu nhập của quốc gia |

### 3.2. Cấu trúc dữ liệu

Phản hồi API gồm hai phần:

- Phần tử thứ nhất: thông tin phân trang, gồm `page`, `pages`, `per_page`, `total`.
- Phần tử thứ hai: danh sách đối tượng quốc gia và khu vực.

### 3.3. Từ điển các trường

| Trường dữ liệu       | Kiểu dữ liệu                      | Ý nghĩa                                                              |
| ------------------------ | ------------------------------------ | ---------------------------------------------------------------------- |
| `id`                   | Chuỗi                               | Mã quốc gia hoặc khu vực theo World Bank                           |
| `iso2Code`             | Chuỗi                               | Mã định danh ISO hai ký tự hoặc mã tương ứng của World Bank |
| `name`                 | Chuỗi                               | Tên quốc gia hoặc khu vực                                          |
| `region.id`            | Chuỗi                               | Mã khu vực địa lý                                                 |
| `region.iso2code`      | Chuỗi                               | Mã khu vực                                                           |
| `region.value`         | Chuỗi                               | Tên khu vực địa lý                                                |
| `adminregion.id`       | Chuỗi                               | Mã khu vực hành chính phục vụ phân loại của World Bank        |
| `adminregion.iso2code` | Chuỗi                               | Mã khu vực hành chính                                              |
| `adminregion.value`    | Chuỗi                               | Tên khu vực hành chính                                             |
| `incomeLevel.id`       | Chuỗi                               | Mã nhóm thu nhập                                                    |
| `incomeLevel.iso2code` | Chuỗi                               | Mã nhóm thu nhập                                                    |
| `incomeLevel.value`    | Chuỗi                               | Tên nhóm thu nhập                                                   |
| `lendingType.id`       | Chuỗi                               | Mã loại hình cho vay                                                |
| `lendingType.iso2code` | Chuỗi                               | Mã loại hình cho vay                                                |
| `lendingType.value`    | Chuỗi                               | Tên loại hình cho vay                                               |
| `capitalCity`          | Chuỗi                               | Tên thủ đô                                                         |
| `longitude`            | Chuỗi / số thực sau chuyển đổi | Kinh độ                                                              |
| `latitude`             | Chuỗi / số thực sau chuyển đổi | Vĩ độ                                                               |

### 3.4. Quy tắc xử lý

- Đọc dữ liệu JSON bằng thư viện `json`.
- Tách danh sách quốc gia khỏi phần metadata phân trang.
- Giữ các mã quốc gia và mã phân loại dưới dạng chuỗi.
- Chuyển kinh độ và vĩ độ sang kiểu số khi giá trị hợp lệ.
- Một số đối tượng là vùng tổng hợp, không phải quốc gia riêng lẻ.
- Các trường như thủ đô, kinh độ, vĩ độ hoặc thông tin phân loại có thể để trống.
- Không tự điền các giá trị thiếu nếu không có nguồn bổ sung đáng tin cậy.

## 4. Nguyên tắc quản lý và kiểm tra dữ liệu

| Nguồn     | Thư mục          | Định dạng               | Cách đọc             |
| ---------- | ------------------ | -------------------------- | ----------------------- |
| ILOSTAT    | `data/raw/`      | CSV GZIP nếu tải từ API | `pandas.read_csv()`   |
| ILO–NASK  | `data/external/` | XLSX                       | `pandas.read_excel()` |
| World Bank | `data/external/` | JSON                       | `json.load()`         |

Các nguyên tắc chung:

1. Phân biệt dữ liệu gốc với dữ liệu trung gian và dữ liệu đã làm sạch.
2. Không chỉnh sửa trực tiếp các tệp dữ liệu nguồn.
3. Kiểm tra định dạng thực tế của tệp trước khi lựa chọn hàm đọc.
4. Giữ nguyên các mã định danh dưới dạng chuỗi.
5. Ghi nhận nguồn, giấy phép sử dụng và SHA-256 của từng tệp.
6. Không mặc định giá trị thiếu đồng nghĩa với giá trị bằng 0.
7. Cập nhật từ điển dữ liệu khi thay đổi tên cột, kiểu dữ liệu hoặc quy tắc xử lý.



## 5. Quy trình nạp và kiểm tra dữ liệu trong chương trình

Việc nạp dữ liệu được tổ chức thông qua lớp cơ sở `NguonDuLieu` trong module `lop_co_so.py`.

### 5.1. Chức năng chung

| Thành phần       | Vai trò                                                                        |
| ------------------ | ------------------------------------------------------------------------------- |
| `NguonDuLieu`    | Lớp cơ sở định nghĩa cấu trúc chung cho các nguồn dữ liệu           |
| `nap()`          | Phương thức trừu tượng, được lớp con triển khai để đọc dữ liệu |
| `kiem_tra_cot()` | Kiểm tra sự tồn tại của các cột bắt buộc                               |
| `ten_nguon`      | Xác định tên lớp nguồn dữ liệu                                          |
| `__repr__()`     | Cung cấp thông tin đại diện của đối tượng nguồn dữ liệu            |

### 5.2. Quy trình thực hiện

1. Khởi tạo đối tượng nguồn dữ liệu với đường dẫn tệp và cấu hình dự án.
2. Lớp con triển khai phương thức `nap()` để đọc dữ liệu từ định dạng tương ứng.
3. Kiểm tra các cột bắt buộc bằng `kiem_tra_cot()`.
4. Nếu thiếu cột bắt buộc, chương trình phát sinh `ThieuCotError`.
5. Nếu cấu trúc dữ liệu hợp lệ, trả về DataFrame để chuyển sang các bước xử lý tiếp theo.

### 5.3. Phạm vi kiểm tra

Lớp `NguonDuLieu` chỉ thực hiện kiểm tra sự tồn tại của các cột bắt buộc. Việc kiểm tra kiểu dữ liệu, giá trị thiếu, miền giá trị, bản ghi trùng và chuẩn hóa dữ liệu được thực hiện ở các bước xử lý chuyên biệt tiếp theo.
