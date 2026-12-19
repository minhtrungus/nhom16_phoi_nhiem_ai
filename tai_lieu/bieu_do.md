# Ý nghĩa của diem_co_trong_so

Nếu chỉ lấy `mean(diem_nghe)`, một nghề chỉ có **5.000 người** và một nghề có **5 triệu người** sẽ bị tính ngang nhau. Nhân thêm `so_viec_lam` vào tử số và chia cho tổng việc làm ở mẫu số đảm bảo **nghề càng đông người làm thì càng chi phối điểm chung**.

Viết lại dưới dạng tỷ trọng:

$$\text{diem} = \sum \left(\underbrace{\frac{\text{so\_viec\_lam}_i}{\sum \text{so\_viec\_lam}_i}}_{\text{tỷ trọng nghề } i} \times \text{diem\_nghe}_i\right)$$

Đây cũng chính là cơ sở để phân rã chênh lệch phơi nhiễm AI giữa Nữ và Nam bằng:

$$\bar{E}_{\text{Nữ}} - \bar{E}_{\text{Nam}} = \sum \left(\text{ty\_trong\_nu}_i - \text{ty\_trong\_nam}_i\right) \times \text{diem\_nghe}_i$$

- **Điểm càng cao:** Cơ cấu việc làm của nhóm đó đang nghiêng mạnh hơn về các nghề có nhiều tác vụ chồng lấn với năng lực của AI (ví dụ: văn phòng, kế toán, giảng dạy).
- **Khi `diem` tăng theo thời gian:** Vì `diem_nghe` của từng nghề thường cố định, nên nếu điểm chung tăng nghĩa là **lao động đang dịch chuyển dần sang các nghề có điểm phơi nhiễm cao hơn** (chuyển dịch cơ cấu).
- **Không đồng nghĩa với tỷ lệ mất việc:** Con số như `0.29` **không** có nghĩa là *"29% lao động sẽ mất việc"*. Nó chỉ đo mức độ **phơi nhiễm/chồng lấn tác vụ** với AI, chưa phân biệt AI sẽ *thay thế* hay *bổ trợ* công việc đó.

---

# I. chenh_lech_gioi

Biểu đồ thể hiện **điểm phơi nhiễm AI trung bình** theo từng giới tính (`SEX_F` và `SEX_M`) qua các năm **2022–2025**, được tính bằng trung bình giữa các quốc gia có đủ dữ liệu của cả hai giới.

### 1. Tóm tắt cách tính và đọc biểu đồ
- **Loại trừ đếm lặp:** Chỉ giữ `SEX_F` (Nữ) và `SEX_M` (Nam), bỏ `SEX_T` (tổng).
- **Tính điểm theo từng nước – năm – giới:** Dùng `diem_co_trong_so` cho từng cặp `(ref_area, ma_vung, ma_thu_nhap, time, sex)`, sau đó xoay bảng và **chỉ giữ các dòng có đủ cả Nữ lẫn Nam** (`dropna`).
- **Tổng hợp theo năm:** Trong `ve_chenh_lech_gioi`, lấy **trung bình theo quốc gia** (`groupby("time").mean()`), tức mỗi nước đóng góp trọng số như nhau (khác với cách cộng tổng số người `sum()` ở hàm `co_cau_gioi_theo_nghe`).

### 2. Phân tích số liệu chính
| Năm | Nữ (`diem_SEX_F`) | Nam (`diem_SEX_M`) | Chênh lệch (Nữ − Nam) |
| --- | :---: | :---: | :---: |
| 2022 | `0.2873` | `0.2475` | `+0.0398` |
| 2023 | `0.2887` | `0.2486` | `+0.0401` |
| 2024 | `0.2895` | `0.2498` | `+0.0397` |
| 2025 | `0.2900` | `0.2500` | `+0.0400` |

- **Nữ luôn có mức phơi nhiễm AI cao hơn Nam rõ rệt và hơn không nhiều:** Khoảng cách gần như đi ngang quanh **`+0.040` điểm** suốt 4 năm (tương đương Nữ cao hơn Nam khoảng **`16%`**).
- **Cả hai giới cùng tăng rất nhẹ:** Từ 2022 đến 2025, điểm trung bình của Nữ tăng `+0.0027` (`+0.9%`), của Nam tăng `+0.0025` (`+1.0%`). Do tốc độ tăng gần như song song nên **chênh lệch giới không thu hẹp** trong giai đoạn này.

### 3. Ý nghĩa và lưu ý khi diễn giải
- **Khoảng cách mang tính cấu trúc:** Sự chênh lệch ổn định quanh `0.04` điểm cho thấy vấn đề không phải biến động nhất thời theo năm mà xuất phát từ **cơ cấu phân công nghề nghiệp theo giới** (Nữ tập trung nhiều hơn vào các nhóm nghề văn phòng, kế toán, giảng dạy, dịch vụ vốn có điểm phơi nhiễm AI cao hơn).
- **Lý do cho sự ổn định** là vì điểm có trọng số được tính dựa vào lượng lao động của nghề và điểm phơi nhiễm của nghề đó. Vì có task bị AI thay thế có task không nên trung bình lại điểm phơi nhiễm của nghề không thay đổi nhiều. Chỉ có lượng lao động obs_value mới ảnh hưởng mạnh tới điểm phơi nhiễm. Mà lực lượng lao động thì thay đổi chậm, dẫn đến sự ổn định của điểm có trọng số của nam/nữ.

---

# II. co_cau_gioi_theo_nghe

## Phân tích cơ cấu giới theo nghề và chênh lệch phơi nhiễm AI (2025, `n=37` nước)

Biểu đồ thể hiện **tỷ trọng lao động Nữ và Nam** (tính theo tổng lao động của từng giới trên mẫu `n=37` nước năm 2025) tại **10 nghề tạo ra mức đóng góp tuyệt đối lớn nhất vào chênh lệch điểm phơi nhiễm AI trung bình giữa hai giới**.

### 1. Tóm tắt cách tính và cách đọc biểu đồ
- **Mẫu dữ liệu:** Lấy năm cuối (`nam_cuoi = 2025`) trên các quốc gia có đủ cả 2 giới (`SEX_F`, `SEX_M`).
- **Tỷ trọng theo từng giới:** Với mỗi mã nghề `isco2`, chia số lao động từng giới cho **tổng lao động của chính giới đó trên toàn bộ các nghề**:
  $$\text{ty\_trong\_nu}_i = \frac{\text{SEX\_F}_i}{\sum_j \text{SEX\_F}_j} \times 100\%, \qquad \text{ty\_trong\_nam}_i = \frac{\text{SEX\_M}_i}{\sum_j \text{SEX\_M}_j} \times 100\%$$
  - Do đó, từng cặp Nữ + Nam **không** cộng bằng `100%` (mẫu số khác nhau và không phải tổng lao động riêng của nghề đó).
  - Ví dụ *Domestic Cleaners and Helpers (`0.12`)*: `6.5%` nghĩa là trong 100 lao động Nữ nói chung có `6.5` người làm nghề này; `1.2%` là trong 100 lao động Nam nói chung.
- **Mức đóng góp vào chênh lệch phơi nhiễm AI:**
  $$\text{lech\_pct}_i = \text{ty\_trong\_nu}_i - \text{ty\_trong\_nam}_i, \qquad \text{dong\_gop}_i = \frac{\text{lech\_pct}_i}{100} \times \text{diem}_i$$
  Tổng $\text{dong\_gop}_i$ qua **tất cả** các nghề bằng đúng hiệu điểm phơi nhiễm AI trung bình Nữ − Nam ($\bar{E}_{\text{Nữ}} - \bar{E}_{\text{Nam}}$).
- **Lọc & hiển thị:** Chọn `top_n = 10` nghề có $|\text{dong\_gop}_i|$ lớn nhất (nên tổng các thanh cùng màu trên hình cũng chưa tới `100%`), tách thành 2 biểu đồ con dùng chung trục X:
  - **Trên (`Nữ cao hơn Nam`):** `lech_pct >= 0`, nghề lệch dương lớn nhất nằm trên cùng.
  - **Dưới (`Nam cao hơn Nữ`):** `lech_pct < 0`, đảo thứ tự để nghề lệch âm mạnh nhất nằm trên cùng.

### 2. Phân tích và ý nghĩa rút ra
Biểu đồ cho thấy khoảng cách phơi nhiễm AI giữa Nữ và Nam đến từ **cơ cấu phân công lao động theo giới** theo 2 cơ chế đối lập:

- **Nhóm Nữ cao hơn Nam (6 nghề — điểm AI cao, chênh lệch tỷ trọng vừa phải):**
  - Đa số thuộc lĩnh vực giảng dạy, văn phòng, kế toán, bán hàng và dịch vụ với điểm phơi nhiễm AI khá cao (`0.22–0.63`, trừ *Domestic Cleaners and Helpers* `0.12`).
  - Nổi bật nhất là *University and Higher Education Teachers (`0.33`)*: lệch `+4.0` điểm phần trăm (`5.9%` so với `1.9%`), ước tính `dong_gop ≈ +0.013` — cao nhất nhóm trên.
  - *General Office Clerks (`0.63`)* và *Accountants (`0.49`)* tuy chỉ lệch `1.3–1.4` điểm phần trăm nhưng vẫn lọt top 10 nhờ **điểm phơi nhiễm AI rất cao**.

- **Nhóm Nam cao hơn Nữ (4 nghề — điểm AI thấp, chênh lệch tỷ trọng rất lớn):**
  - Cả 4 nghề đều mang tính chất vận hành, lao động thể chất và xây dựng với điểm phơi nhiễm AI thấp (`0.12–0.19`).
  - Lọt top 10 chủ yếu do **độ lệch tỷ trọng áp đảo** (`3.8–8.2` điểm phần trăm): *Locomotive Engine Drivers (`0.19`)* lệch `-8.2` điểm phần trăm (`0.3%` so với `8.5%`, `dong_gop ≈ -0.016`) và *Mining and Quarrying Labourers (`0.14`)* lệch `-7.3` điểm phần trăm (`2.8%` so với `10.1%`, `dong_gop ≈ -0.010`).

### 3. Lưu ý về quy mô của nghề trên biểu đồ
Ở góc độ dữ liệu thực tế: nghề lái tàu hỏa (Locomotive Engine Drivers) chiếm tới 8.5% tổng lao động Nam hay tiếp viên (Travel Attendants and Travel Stewards) chiếm 5.5% tổng lao động Nữ trên 37 nước là rất cao so với thực tế. Lý do có thể là vì khi merge thì số nghề nghiệp giảm từ hơn 400 xuống còn 40 nên mỗi nghề sẽ có đóng góp lớn hơn vào % lao động Nam/Nữ (mẫu số nhỏ hơn dẫn đến điểm % cao).

---

# III. chuyen_dich_theo_diem_phoi_nhiem

## Các bước vẽ:
+ Lấy điểm phơi nhiễm của tất cả chia làm ba phần, nhóm Cao có điểm >= 2/3 tất cả (quantile 2/3), nhóm Trung bình có điểm >= 1/3 tất cả (quantile 1/3), nhóm Thấp là phần còn lại.
+ Tính % thay đổi obs_value so với năm 2022 theo từng nhóm (lấy obs_value năm đó trừ obs_value năm 2022 rồi lấy phần trăm).
+ Vẽ biểu đồ đường của 4 nhóm lên một fig.

## Ý nghĩa về chuyển dịch việc làm theo 3 tầng phơi nhiễm AI (2022–2025)


Biểu đồ thể hiện **phần trăm thay đổi tổng số lao động** của 3 nhóm nghề (phân tầng theo điểm phơi nhiễm AI trên mẫu `n=36` nước, `k=40` nghề), lấy năm **2022 làm mốc gốc `0%`**.

### 1. Xu hướng số liệu chính
- **Nhóm Cao (0.35–0.63):** Tăng mạnh và đều nhất qua từng năm (~`+4.8%` năm 2023, ~`+7.1%` năm 2024), đạt **`+9.5%`** vào năm 2025.
- **Nhóm Trung bình (0.19–0.33):** Tăng chậm năm 2023 (~`+2.1%`), bứt lên năm 2024 (~`+5.1%`) và đạt **`+6.0%`** vào năm 2025.
- **Nhóm Thấp (0.11–0.19):** Tăng trong giai đoạn 2022–2024 (đỉnh ~`+5.6%`), sau đó **quay đầu giảm trong năm 2024–2025** xuống còn **`+4.3%`**.

### 2. Ý nghĩa
- **Chưa ghi nhận suy giảm việc làm tổng thể:** Đến năm 2025, tổng số lao động ở cả 3 tầng đều cao hơn mốc 2022.
- **Đi ngược giả thuyết "phơi nhiễm cao = mất việc mạnh":** Nhóm phơi nhiễm AI **Cao** tăng trưởng nhanh nhất (`+9.5%`), cao gấp ~1.6 lần nhóm Trung bình (`+6.0%`) và hơn 2.2 lần nhóm Thấp (`+4.3%`). Điều này cho thấy **phơi nhiễm AI không đồng nghĩa với bị thay thế** — điểm phơi nhiễm chỉ phản ánh mức độ tác vụ *chồng lấn* với năng lực của AI, trong khi thực tế AI có thể đóng vai trò *bổ trợ* hoặc các nghề thuộc nhóm Cao vốn đang mở rộng tự nhiên.
- **Khoảng cách nới rộng ở năm 2024–2025:** Nhóm Thấp là nhóm duy nhất suy giảm so với năm liền trước (từ ~`+5.6%` xuống `+4.3%`), đẩy chênh lệch với nhóm Cao từ ~`1.5` điểm phần trăm (2024) lên ~`5.2` điểm phần trăm (2025).

### 3. Giới hạn diễn giải
Biểu đồ chỉ mang tính **tương quan mô tả**, chưa chứng minh quan hệ nhân quả giữa AI và biến động việc làm. Diễn biến trên còn chịu ảnh hưởng bởi chu kỳ kinh tế sau năm 2022 và xu hướng dịch chuyển cơ cấu lao động dài hạn sang nhóm nghề dịch vụ/chuyên môn. Bên cạnh đó, vì trục Y đo tổng số người làm việc nên chưa phản ánh các tác động sâu hơn như tốc độ tuyển mới, giờ làm hay mức lương.

---


# IV. chuyen_dich_theo_ma_thu_nhap

## Các bước vẽ:
+ Lấy điểm phơi nhiễm của tất cả chia theo mã thu nhập.
+ Tính % thay đổi obs_value so với năm 2022 theo từng nhóm (lấy obs_value năm đó trừ obs_value năm 2022 rồi lấy phần trăm).
+ Vẽ biểu đồ đường của 4 nhóm lên một fig.

## Ý nghĩa chuyển dịch việc làm theo nhóm thu nhập (2022–2025)

Biểu đồ thể hiện **phần trăm thay đổi tổng số lao động** so với mốc gốc năm **2022 (`0%`)** trên mẫu `n=36` quốc gia, phân theo 4 nhóm thu nhập (chuẩn Ngân hàng Thế giới):

### 1. Ý nghĩa các nhóm viết tắt
- **HIC** (*High-Income Countries* — `12` nước): Nhóm nước **thu nhập cao**.
- **UMC** (*Upper-Middle-Income Countries* — `17` nước): Nhóm nước **thu nhập trung bình cao**.
- **LMC** (*Lower-Middle-Income Countries* — `5` nước): Nhóm nước **thu nhập trung bình thấp**.
- **LIC** (*Low-Income Countries* — `2` nước): Nhóm nước **thu nhập thấp**.

### 2. Diễn biến số liệu
- **HIC (`12` nước):** Tăng chậm và ổn định (~`+2.0%` năm 2023, ~`+2.4%` năm 2024), đạt **`+3.1%`** vào năm 2025.
- **UMC (`17` nước):** Đi rất sát HIC và nhỉnh hơn nhẹ (~`+2.0%` năm 2023, ~`+3.2%` năm 2024), đạt **`+3.9%`** vào năm 2025.
- **LMC (`5` nước):** Tăng nhanh hơn hai nhóm trên trong giai đoạn 2022–2024 (đạt đỉnh ~`+8.3%`), sau đó giảm nhẹ về **`+7.5%`** năm 2025.
- **LIC (`2` nước):** Biến động mạnh bất thường — giảm xuống ~`-6.2%` năm 2023, bật vọt lên ~`+20.9%` năm 2024 và đạt **`+33.2%`** năm 2025.

### 3. Ý nghĩa và lưu ý khi diễn giải
- **Xu hướng đáng tin cậy nhất nằm ở HIC và UMC:** Chiếm **29/36 nước (~81% mẫu)**, cả hai nhóm đều không ghi nhận suy giảm việc làm tổng thể mà tăng trưởng ổn định quanh mức `3–4%` sau 3 năm.
- **Thận trọng với nhóm LIC (`n=2` nước):** Cỡ mẫu quá nhỏ khiến số liệu dễ bị chi phối bởi biến động riêng lẻ, cú sốc kinh tế hoặc thay đổi phương pháp/mẫu điều tra lao động ở từng nước. Con số **`+33.2%`** không đại diện cho xu hướng chung của toàn bộ các nước thu nhập thấp.
- **Hiệu ứng thang đo:** Mức tăng vọt của LIC kéo trục Y lên đến `40%`, làm hai đường HIC và UMC bị nén sát nhau ở phần dưới biểu đồ. Nên kiểm tra riêng dữ liệu gốc của 2 nước LIC (hoặc vẽ thêm phiên bản loại LIC) khi cần so sánh rõ hơn giữa HIC, UMC và LMC.


---


# V. diem_theo_nhom_tn_theo_nam

Biểu đồ thể hiện **điểm phơi nhiễm AI trung bình có trọng số** của từng nhóm thu nhập (`HIC`, `UMC`, `LMC`, `LIC`) qua các năm **2022–2025**, được tính trên tổng lao động (`SEX_T`) và lấy trung bình giản đơn giữa các quốc gia trong từng nhóm.

### 1. Tóm tắt cách tính
- **Lọc dữ liệu:** Chỉ giữ nhãn tổng `SEX_T` và danh sách các nước hợp lệ (`thay_doi_theo_nuoc()["ref_area"]`).
- **Tính điểm theo từng nước – năm:** Dùng `tinh_diem_theo_nhom` tính điểm trung bình có trọng số theo quy mô việc làm (`obs_value`) cho từng `(ref_area, ma_thu_nhap, time)`.
- **Tổng hợp theo nhóm thu nhập:** Lấy **trung bình cộng theo quốc gia** (`mean()`) trong mỗi nhóm thu nhập ở từng năm (mỗi nước có trọng số ngang nhau).

### 2. Phân tích số liệu chính
- **Phân tầng rõ rệt theo bậc thu nhập xuyên suốt cả 4 năm:**
  - **HIC** (thu nhập cao): duy trì quanh **`~0.31`** (`~0.309` năm 2022 → `~0.314` năm 2024 → `~0.311` năm 2025).
  - **UMC** (thu nhập trung bình cao): duy trì quanh **`~0.26`** (`~0.257` → `~0.260`).
  - **LMC** (thu nhập trung bình thấp): duy trì quanh **`~0.21`** (`~0.210` → `~0.214` → `~0.212`).
  - **LIC** (thu nhập thấp): thấp nhất, dao động quanh **`~0.19`** (riêng năm 2023 vọt lên `~0.208`).
- Khoảng cách giữa **HIC** và **LIC** lên tới **`~0.12` điểm** — lao động ở nhóm nước giàu có mức phơi nhiễm AI cao hơn khoảng **60%** so với nhóm nước nghèo.

### 3. Ý nghĩa và liên kết giữa các biểu đồ
- **Phản ánh cấu trúc nền kinh tế:** Nước thu nhập cao tập trung mạnh vào các ngành dịch vụ tri thức, tài chính, văn phòng và chuyên môn (nhiều tác vụ chồng lấn với AI → điểm cao), trong khi nước thu nhập thấp chủ yếu dựa vào nông nghiệp và lao động thủ công (ít chồng lấn hơn → điểm thấp).
- **Cơ cấu ít thay đổi trong ngắn hạn:** Với 3 nhóm có cỡ mẫu ổn định hơn (`HIC`, `UMC`, `LMC`), các đường đều rất phẳng (biến động chỉ `0.002–0.005` điểm), cho thấy phân bổ lao động theo mức độ phơi nhiễm AI mang tính cấu trúc và khó dịch chuyển nhanh trong 3 năm.
- **Giải thích cú nhảy năm 2023 của LIC:** Trong biểu đồ chuyển dịch việc làm theo nhóm thu nhập trước đó, nhóm **LIC chỉ có `n=2` nước** và tổng việc làm giảm mạnh (`~-6.2%`) đúng năm 2023 trước khi bật tăng lại (`~+20.9%`) năm 2024. Khi việc làm ở nhóm nghề ít phơi nhiễm biến động mạnh, tỷ trọng tương đối thay đổi khiến điểm trung bình thay đổi lớn, nên thận trọng khi diễn giải đường này là xu hướng chung.


---

# VI. nhom_thu_nhap

Điểm ở đây vẫn là điểm có trọng số.
Nhóm LIC thay đổi nhiều do chỉ có 2 nước.
Nhìn chung thay đổi vẫn là nhỏ.

---

# VII. top_nghe

Biểu đồ so sánh **2 cách xếp hạng 7 nhóm nghề đứng đầu** (trên tổng lao động `SEX_T` ở năm cuối của tập cân bằng): một bảng xếp theo **điểm phơi nhiễm kỹ thuật** của riêng từng nghề (trên) và một bảng xếp theo **tỷ lệ đóng góp thực tế** vào tổng phơi nhiễm AI của toàn thị trường lao động (dưới).

### 1. Tóm tắt cách tính
- **Lọc dữ liệu:** Chọn nguồn đại diện, tạo tập cân bằng, lấy năm phân tích (`nam`, mặc định `nam_cuoi`) và chỉ giữ nhãn tổng `SEX_T`.
- **Xếp hạng 2 tiêu chí độc lập:**
  - **Biểu đồ trên (`top_ky_thuat`):** Sắp giảm dần theo `diem_phoi_nhiem_isco2` (ưu tiên phụ theo `tong_viec_lam`). Trả lời câu hỏi: *“Nếu xét từng công việc riêng lẻ, nghề nào chồng lấn với AI nhiều nhất?”*
  - **Biểu đồ dưới (`top_dong_gop`):** Sắp giảm dần theo `ty_le_dong_gop` (ưu tiên phụ theo `diem_phoi_nhiem_isco2`). Trả lời câu hỏi: *“Khi nhân thêm quy mô số lượng lao động, nhóm nghề nào chiếm tỷ trọng lớn nhất trong tổng phơi nhiễm AI của cả nền kinh tế?”*

### 2. Phân tích số liệu chính
- **Top 7 theo điểm phơi nhiễm (thang 0–1):** Đều là nhóm nghề **văn phòng, dữ liệu, tài chính, kế toán và thư viện** có cường độ xử lý thông tin cao — dẫn đầu là *General Office Clerks* (`0.6325`), *Systems Analysts* (`0.5433`), *Accounting and Bookkeeping Clerks* (`0.5333`), thấp nhất trong top 7 vẫn ở mức `0.4646` (*Securities and Finance Dealers and Brokers*).
- **Top 7 theo đóng góp thực tế (%):**
  - Hai nhóm dẫn đầu áp đảo là *Stall and Market Salespersons* (**`14.93%`**) và *Field Crop and Vegetable Growers* (**`13.22%`**) — chỉ riêng 2 nhóm này đã chiếm **`28.15%`** tổng đóng góp.
  - Cộng cả 7 nhóm đứng đầu chiếm **`50.25%`** (hơn một nửa) tổng phơi nhiễm AI của toàn bộ mẫu.
- **Chỉ có 2/7 nhóm nghề xuất hiện ở cả hai bảng:**
  - *General Office Clerks* (`#1` điểm kỹ thuật: `0.6325` → `#3` đóng góp: `4.68%`).
  - *Securities and Finance Dealers and Brokers* (`#7` điểm kỹ thuật: `0.4646` → `#5` đóng góp: `4.47%`).

### 3. Ý nghĩa cốt lõi
- **“Rủi ro cao nhất” ≠ “Tác động lớn nhất”:** Các nghề văn phòng/công nghệ như *Systems Analysts*, *Accounting and Bookkeeping Clerks*, *Bank Tellers*, *Library Clerks* hay *Accountants* có điểm kỹ thuật rất cao nhưng **không lọt top 7 đóng góp thực tế** vì quy mô lao động nhỏ hơn.
- **Quy mô lao động chi phối tác động vĩ mô:** Ngược lại, các nhóm bán hàng, nông nghiệp, giảng dạy, khai khoáng và vận hành có điểm phơi nhiễm trung bình hoặc thấp hơn nhưng lại đứng đầu về tổng đóng góp chỉ nhờ **số lượng người làm rất lớn**. Vì vậy, khi hoạch định chính sách lao động hoặc đào tạo lại kỹ năng, không thể chỉ nhìn mỗi bảng xếp hạng điểm kỹ thuật.






