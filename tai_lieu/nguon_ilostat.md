# Cột classif1.label


Trong dữ liệu của **ILOSTAT**, `classif1` là viết tắt của *Classification 1* (tiêu chí phân tổ chính — ở đây là **Nghề nghiệp**), còn `.label` là nhãn mô tả đầy đủ. ILOSTAT gộp **3 tầng thông tin** vào cùng một chuỗi theo cấu trúc:

`[Tên tiêu chí (Chuẩn phân loại)], [Độ chi tiết]: [Mã nghề] - [Tên nhóm nghề]`

---

## 1. Giải mã từng thành phần trong chuỗi

* **`Occupation (ISCO-08)` vs `Occupation (ISCO-88)`:** Cho biết bộ chuẩn phân loại nghề nghiệp quốc tế đang áp dụng. `ISCO-08` là chuẩn hiện hành (ban hành năm 2008 — dùng trong nghiên cứu AI của ILO), còn `ISCO-88` là chuẩn cũ (ban hành năm 1988, thường gặp ở dữ liệu trước năm 2012 hoặc quốc gia chưa chuyển đổi chuẩn).
* **`2 digit level`:** Cấp độ chi tiết của mã nghề (cấp 2 chữ số — nhóm nghề lớn trung gian, gồm $40$ nhóm trong ISCO-08).
* **`51 - Personal service workers`:** `51` là mã định danh của nhóm nghề, `Personal service workers` là tên nhóm nghề.
* **Các mã đặc biệt (`Total`, `01`, `X`):** `Total` là dòng tổng cộng của tất cả các nghề (trong cùng lát cắt quốc gia/năm/giới tính); `01 - Armed forces` là lực lượng vũ trang; `X - Not elsewhere classified` là các trường hợp không phân loại được vào nhóm nào khác.

---

## 2. Ba "bẫy" dữ liệu cần tránh khi xử lý cột này

* **Nhân đôi số liệu vì dòng `Total`:** ILOSTAT để dòng `Total` nằm chung cột với các nghề thành phần. Nếu dùng `.sum()` hoặc vẽ biểu đồ mà không lọc bỏ `Total`, tổng số lao động sẽ bị cộng gấp đôi.
* **Lẫn lộn chuẩn cũ `ISCO-88` và chuẩn mới `ISCO-08`:** Hai chuẩn đánh mã khác nhau (ví dụ mã `13` ở ISCO-88 là *General managers*, nhưng ở ISCO-08 là *Production and specialized services managers*). Cần lọc riêng `ISCO-08` trước khi phân tích.
* **Lệch cấp độ mã khi ghép với bộ điểm AI (`mean_score_2025`):** Nghiên cứu ILO Working Paper 140 tính điểm AI ở cấp **4 chữ số** ($423$ nghề), trong khi bảng ILOSTAT này ở cấp **2 chữ số** ($40$ nhóm nghề). Muốn nối (`merge`) hai bảng, cần lấy **2 chữ số đầu** của mã nghề bên bảng AI rồi `groupby` tính trung bình cấp 2 chữ số trước.

---

## 3. Code Pandas tách chuỗi thành các cột riêng biệt

```python
pattern = r'Occupation \((?P<isco_ver>ISCO-\d+)\), (?P<digit_level>\d+) digit level: (?P<occ_code>\w+)(?: - (?P<occ_name>.*))?'

# Tách thành 4 cột mới: isco_ver, digit_level, occ_code, occ_name
df[['isco_ver', 'digit_level', 'occ_code', 'occ_name']] = df['classif1.label'].str.extract(pattern)

# Lọc sạch: chỉ lấy chuẩn ISCO-08 và bỏ dòng Total
df_clean = df[(df['isco_ver'] == 'ISCO-08') & (df['occ_code'] != 'Total')].copy()
```

### a. Biểu thức gốc

```python
pattern = r'Occupation \((?P<isco_ver>ISCO-\d+)\), (?P<digit_level>\d+) digit level: (?P<occ_code>\w+)(?: - (?P<occ_name>.*))?'
```

* **Tiền tố `r'...'` (Raw String):** Báo cho Python giữ nguyên các dấu gạch chéo ngược `\` thay vì hiểu nhầm là ký tự thoát (như `\n`, `\t`), giúp biểu thức regex không bị lỗi cú pháp.
* **Cú pháp `(?P<tên_cột>...)` (Named Capturing Group):** Là nhóm bắt giữ có đặt tên của Python. Khi truyền vào `df['classif1.label'].str.extract(pattern)`, Pandas tự động lấy `<tên_cột>` làm tên cột mới trong DataFrame kết quả.

---

### b. Phân tích chi tiết từng thành phần từ trái sang phải

| Thành phần Regex | Loại cú pháp | Ý nghĩa và cách khớp chuỗi | Ví dụ khớp |
| :--- | :--- | :--- | :--- |
| `Occupation ` | Chuỗi tĩnh (Literal) | Khớp chính xác từ `Occupation` kèm 1 dấu cách ở đầu chuỗi. | `Occupation ` |
| `\(` và `\)` | Ký tự thoát (Escaped) | Dấu ngoặc đơn `(` `)` trong regex vốn dùng để gom nhóm; thêm `\` để ép khớp ký tự ngoặc đơn thật trong văn bản. | `(` ... `)` |
| `(?P<isco_ver>ISCO-\d+)` | Nhóm bắt giữ có tên | Khớp chữ `ISCO-` theo sau bởi **1 hoặc nhiều chữ số** (`\d+`), lưu vào cột `isco_ver`. | `ISCO-08`, `ISCO-88` |
| `, ` | Chuỗi tĩnh (Literal) | Khớp dấu phẩy và 1 dấu cách ngay sau dấu ngoặc đóng `)`. | `, ` |
| `(?P<digit_level>\d+)` | Nhóm bắt giữ có tên | Khớp **1 hoặc nhiều chữ số** (`\d+`) chỉ cấp độ mã nghề, lưu vào cột `digit_level`. | `2` (hoặc `1`, `4`) |
| ` digit level: ` | Chuỗi tĩnh (Literal) | Khớp chính xác cụm từ cố định ngăn cách giữa cấp độ và mã nghề. | ` digit level: ` |
| `(?P<occ_code>\w+)` | Nhóm bắt giữ có tên | `\w+` khớp **1 hoặc nhiều ký tự chữ, số hoặc gạch dưới** (`[a-zA-Z0-9_]`), lưu vào cột `occ_code`. Dùng `\w+` thay vì `\d+` để bắt được cả mã số lẫn mã chữ. | `51`, `01`, `Total`, `X` |
| `(?: - (?P<occ_name>.*))?` | Nhóm không bắt giữ, tùy chọn | Xử lý phần tên nghề phía sau (xem giải thích kỹ ở Mục 3). | ` - Personal service workers` |

---

### c. Cơ chế xử lý ca đặc biệt của cụm `(?: - (?P<occ_name>.*))?`

Cụm cuối cùng quyết định việc code chạy mượt mà trên toàn bộ dataset mà không bị trả về `NaN` ở các dòng tổng hợp:

1. **`(?: ... )` (Non-capturing group — Nhóm không bắt giữ):**
   * Dùng dấu ngoặc đơn để gom cụm ` - ` và `(?P<occ_name>.*)` thành một khối thống nhất, nhưng thêm `?:` ở đầu để **không tạo thêm cột rác** chứa dấu gạch ngang ` - ` trong Pandas.
2. **`(?P<occ_name>.*)`:**
   * Dấu chấm `.` khớp với mọi ký tự bất kỳ (chữ cái, dấu cách, dấu phẩy, dấu gạch nối, ngoặc đơn...), dấu `*` nghĩa là lặp lại **0 hoặc nhiều lần** cho tới hết chuỗi, lưu toàn bộ tên nghề vào cột `occ_name`.
3. **Dấu `?` ở cuối cùng `(?: ... )?` (Quantifier 0 hoặc 1 lần):**
   * Biến toàn bộ cụm phía sau mã nghề thành **tùy chọn (có cũng được, không có cũng khớp)**.
   * Nếu không có dấu `?` này, các dòng tổng cộng như `Occupation (ISCO-08), 2 digit level: Total` (không có chuỗi ` - Tên nghề` ở đuôi) sẽ bị khớp trượt toàn bộ và biến thành `NaN` ở cả 4 cột.

---

### d. Minh họa luồng tách trên 2 trường hợp thực tế

#### Trường hợp 1: Dòng nghề nghiệp thông thường
* **Input:** `"Occupation (ISCO-08), 2 digit level: 51 - Personal service workers"`
* **Quá trình khớp:**
  * `isco_ver` $\rightarrow$ `'ISCO-08'`
  * `digit_level` $\rightarrow$ `'2'`
  * `occ_code` $\rightarrow$ `'51'`
  * Cụm `(?: - ...)?` xuất hiện 1 lần $\rightarrow$ bỏ qua ` - `, lưu `occ_name` $\rightarrow$ `'Personal service workers'`

#### Trường hợp 2: Dòng tổng cộng (`Total`)
* **Input:** `"Occupation (ISCO-08), 2 digit level: Total"`
* **Quá trình khớp:**
  * `isco_ver` $\rightarrow$ `'ISCO-08'`
  * `digit_level` $\rightarrow$ `'2'`
  * `occ_code` $\rightarrow$ `'Total'` (nhờ dùng `\w+` thay vì `\d+`)
  * Cụm `(?: - ...)?` xuất hiện 0 lần (hợp lệ nhờ dấu `?`) $\rightarrow$ `occ_name` nhận giá trị `NaN`


---

# Cột sex.label

`sex.label` là cột phân tổ theo **Giới tính** (*Sex*) trong ILOSTAT. Số dòng của `Total`, `Male` và `Female` gần bằng nhau vì bảng dùng cấu trúc **dài (long format)**: mỗi tổ hợp `[Quốc gia + Năm + Nghề nghiệp]` được tách thành các dòng riêng cho từng lát cắt giới tính.

---

## 1. Ý nghĩa từng giá trị và lý do chênh lệch số dòng

* **`Total` (52.358 dòng):** Dòng tổng hợp chung của tất cả giới tính cho từng lát cắt dữ liệu (đây là số bản ghi, không phải số lao động).
* **`Male` (52.356 dòng) & `Female` (52.274 dòng):** Gần bằng `Total` do đa số quốc gia báo cáo tách biệt nam và nữ. `Female` ít hơn `Male` 82 dòng và ít hơn `Total` 84 dòng vì:
  * Một số nghề đặc thù ở các nước nhỏ (thợ mỏ, thủy thủ, lực lượng vũ trang) không ghi nhận lao động nữ hoặc bị ẩn số liệu do cỡ mẫu quá nhỏ không đạt độ tin cậy thống kê.
  * Một vài kỳ báo cáo chỉ công bố số tổng (`Total`) mà không tách giới tính.
* **`Other` (35 dòng):** Chỉ xuất hiện ở một số ít quốc gia (như Canada, New Zealand, một vài nước châu Âu gần đây) có thu thập phân nhóm giới tính thứ ba / phi nhị nguyên giới trong Điều tra Lực lượng Lao động (LFS).

---

## 2. Nguyên tắc lọc dữ liệu để tránh nhân đôi số liệu

Nếu giữ đồng thời `Total`, `Male` và `Female` khi tính tổng số lao động (`obs_value`), kết quả sẽ bị **nhân đôi** (vì `Total` $\approx$ `Male` + `Female`). Cần chọn lát cắt phù hợp ngay từ đầu:

| Mục tiêu phân tích | Giá trị `sex.label` cần giữ | Lý do |
| :--- | :--- | :--- |
| Tính tổng quy mô lao động theo nghề / quốc gia | Chỉ giữ `Total` | Dùng số tổng chính thức của ILOSTAT, tránh thiếu hụt ở 84 ô bị khuyết dữ liệu giới tính. |
| So sánh mức độ phơi nhiễm AI giữa Nam và Nữ | Chỉ giữ `Male` và `Female` | Khớp với cách phân tích tách giới tính trong báo cáo ILO Working Paper 140 (bỏ qua `Other` vì mẫu quá thưa). |