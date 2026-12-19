# Các cột


| Cột | Ý nghĩa | Ví dụ |
| :--- | :--- | :--- |
| `ref_area` | Mã nước (3 chữ cái) | `VNM` |
| `source` | Nguồn khảo sát của số liệu việc làm | `SURVEY_A` |
| `sex` | Giới: `SEX_T` là tổng, `SEX_M` là nam, `SEX_F` là nữ | `SEX_T` |
| `isco2` | Nhóm nghề 2 chữ số, kiểu chuỗi, giữ số 0 đầu | `"25"`, `"01"` |
| `time` | Năm | `2022` |
| `obs_value` | Số việc làm (đơn vị ghi trong từ điển dữ liệu, Triều kiểm lại với file thật) | `100.0` |
| `diem_phoi_nhiem_isco2` | Điểm phơi nhiễm GenAI của nghề, từ 0 đến 1 | `0.8` |
| `ma_vung`, `ma_thu_nhap` | Mã vùng và nhóm thu nhập của nước (World Bank) | `EAS`, `LMC` |



# diem_co_trong_so

**Điểm phơi nhiễm có trọng số** của một nước trong một năm là trung bình của điểm các nghề, trọng số là số việc làm:

$$\text{diem} = \frac{\sum (\text{so\_viec\_lam} \times \text{diem\_nghe})}{\sum \text{so\_viec\_lam}}$$

---

# chon_nguon_dai_dien

## 1. Ý nghĩa của nhiều `source` trong cùng một nước – năm

Trong ILOSTAT, `source` là **cuộc khảo sát hoặc hệ thống thống kê** cung cấp số liệu việc làm. Trong cùng một năm, một quốc gia có thể công bố số liệu từ nhiều nguồn khác nhau:

* **Điều tra Lực lượng Lao động (LFS):** Khảo sát hộ gia đình toàn quốc (bao phủ cả lao động chính thức lẫn phi chính thức).
* **Điều tra doanh nghiệp:** Chỉ thống kê lao động tại các cơ sở có đăng ký kinh doanh.
* **Hồ sơ hành chính / Bảo hiểm:** Chỉ đếm người tham gia đóng bảo hiểm bắt buộc.
* **Tổng điều tra dân số (Census):** Thực hiện định kỳ 5–10 năm/lần.

Do phạm vi bao phủ khác nhau, cùng một nghề `isco2` ở hai `source` khác nhau sẽ cho ra `obs_value` khác nhau. Nếu giữ nguyên tất cả nguồn khi tổng hợp sẽ gây **đếm lặp** lực lượng lao động và làm sai lệch trọng số.

---

## 2. Yêu cầu của hàm `chon_nguon_dai_dien`

* **Chọn 1 `source` duy nhất cho mỗi cặp `(ref_area, time)`:** Nếu có nhiều nguồn, áp dụng tiêu chí nhất quán — ưu tiên nguồn có **tổng `obs_value` lớn nhất** trong năm đó (thường là khảo sát toàn quốc bao phủ đầy đủ nhất).
* **Lọc dữ liệu:** Loại bỏ các dòng thuộc những `source` không được chọn để mỗi tổ hợp `(ref_area, time, sex, isco2)` là duy nhất.
* **Ghi lý do chọn:** Mô tả rõ quy tắc lựa chọn trong docstring của hàm và phần thuyết minh của dự án.


**Lưu ý kỹ thuật:** Khi tính tổng việc làm để xếp hạng `source`, cần tính trên cùng một lát cắt giới tính (ưu tiên `SEX_T` nếu có) để tránh nguồn báo cáo tách `SEX_M`/`SEX_F` bị tính tổng gấp đôi so với nguồn chỉ có `SEX_T`.



---

# tap_can_bang

## Tại sao phải lọc tập cân bằng và logic hoạt động

* **Tránh sai lệch mẫu (*composition bias*):** Trong dữ liệu ILOSTAT, nhiều quốc gia chưa kịp công bố số liệu năm mới nhất (ví dụ năm 2022 có 120 nước báo cáo, nhưng năm 2025 mới có 60 nước). Nếu tính trung bình trên toàn bộ dữ liệu thô, sự thay đổi điểm phơi nhiễm giữa hai năm có thể chỉ do danh sách quốc gia bị hụt đi chứ không phản ánh xu hướng thực tế.
* **Logic lọc 2 bước:**
  1. Lấy tập hợp mã nước (`ref_area`) xuất hiện ở `nam_dau` và tập hợp mã nước xuất hiện ở `nam_cuoi`.
  2. Lấy phần giao (`&`) của hai tập hợp trên để ra danh sách quốc gia có đủ cả 2 mốc năm, sau đó lọc `df` theo danh sách này.


  ---

# thay_doi_theo_nuoc

Hàm dùng để đo lường **mức độ biến động phơi nhiễm AI của từng quốc gia** giữa năm đầu (`nam_dau`) và năm cuối (`nam_cuoi`) trên tập dữ liệu cân bằng.

## 1. Các yêu cầu xử lý cốt lõi

1. **Chỉ lọc lấy các dòng `SEX_T` (Tổng hợp cả hai giới):**
   * Trong dữ liệu ILOSTAT, `SEX_T` đã bao gồm cả `SEX_M` (nam) và `SEX_F` (nữ). Nếu không lọc trước, phép tính trọng số sẽ cộng dồn cả 3 nhãn này, làm phình quy mô việc làm và gây sai lệch trọng số.
2. **Tính điểm phơi nhiễm có trọng số cho từng nước tại hai mốc năm:**
   * Gom nhóm theo từng cặp `(ref_area, time)` tại hai mốc năm đầu và cuối, áp dụng công thức `diem_co_trong_so` để gộp toàn bộ các mã nghề `isco2` thành một điểm duy nhất cho mỗi nước trong năm đó.
   * **Ý nghĩa:** Vì bảng điểm nghề `isco2` cố định qua các năm, biến động điểm của một quốc gia phản ánh **sự dịch chuyển cơ cấu nghề nghiệp** (tỷ trọng việc làm đang tăng lên ở các ngành dễ bị AI tác động hay các ngành ít chịu tác động hơn).
3. **Lấy hiệu giữa năm cuối và năm đầu:**
   * Tính theo chiều thời gian:
     $$\text{thay\_doi} = \text{diem}_{\text{nam\_cuoi}} - \text{diem}_{\text{nam\_dau}}$$
   * **Hiệu dương ($> 0$):** Lực lượng lao động dịch chuyển sang các nghề có mức phơi nhiễm AI cao hơn.
   * **Hiệu âm ($< 0$):** Mức độ phơi nhiễm AI chung giảm xuống.



## 2. Cấu trúc bảng kết quả đầu ra

Chuyển từ bảng chi tiết theo nghề (*long format*) sang bảng tổng hợp theo quốc gia (*wide format*), giữ kèm phân loại vùng và nhóm thu nhập của World Bank:

| `ref_area` | `ma_vung` | `ma_thu_nhap` | `diem_2022` | `diem_2025` | `thay_doi` | Ý nghĩa đọc nhanh |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `VNM` | `EAS` | `LMC` | `0.240` | `0.265` | `+0.025` | Mức phơi nhiễm AI tăng 0.025 điểm |
| `USA` | `NAC` | `HIC` | `0.380` | `0.372` | `-0.008` | Mức phơi nhiễm AI giảm nhẹ 0.008 điểm |


--- 

# Quy trình xử lý hàm `top_nghe`

1. **Chuẩn hóa nguồn và phạm vi mẫu:**
   * Gọi `chon_nguon_dai_dien` và `tap_can_bang` để đảm bảo mỗi quốc gia chỉ có một nguồn khảo sát duy nhất và đồng nhất tập quốc gia.

2. **Chốt lát cắt giới tính và thời gian:**
   * Chỉ giữ các dòng tổng hợp `SEX_T` (loại bỏ `SEX_M`, `SEX_F` để tránh đếm lặp).
   * Lọc tại một mốc năm cụ thể (mặc định nên lấy `nam_cuoi` — năm mới nhất trong cấu hình, hoặc cho phép truyền tham số `nam` tùy chọn) để không cộng dồn số lượng việc làm của cùng một người qua nhiều năm.

3. **Gom nhóm theo mã nghề (`isco2`):**
   * Cộng tổng `obs_value` theo từng mã nghề `isco2` (kèm tên nghề nếu bảng có cột mô tả). Vì `diem_phoi_nhiem_isco2` gắn cố định với từng mã `isco2`, giá trị điểm kỹ thuật của mỗi nghề được giữ nguyên không đổi.

4. **Tính toán, sắp xếp độc lập và cắt `top_n`:**
   * Từ bảng đã gom theo nghề, tính tích `diem × tong_viec_lam` rồi chia cho tổng để ra `ty_le_dong_gop`:
     $$\text{ty\_le\_dong\_gop}_i = \frac{\text{diem}_i \times \text{tong\_viec\_lam}_i}{\sum_{j} (\text{diem}_j \times \text{tong\_viec\_lam}_j)}$$
   * Tách làm hai luồng sắp xếp giảm dần độc lập (một bảng theo `diem_phoi_nhiem_isco2`, một bảng theo `ty_le_dong_gop`), lấy `top_n` dòng đầu (ví dụ `top_n=10`, có thể đọc từ `cau_hinh.yaml` nếu có) và trả về cặp 2 DataFrame riêng biệt.

   ---

# Cách tính của `co_cau_gioi_theo_nghe` và cách đọc biểu đồ `ve_co_cau_gioi_theo_nghe`

## 1. Cách tính trong hàm `co_cau_gioi_theo_nghe`

1. **Lọc dữ liệu năm cuối (`nam_cuoi`) cho đủ hai giới:**
   - Chọn nguồn đại diện, tạo tập cân bằng và lấy năm cuối cùng (`nam_cuoi`).
   - Giữ lại các dòng có giới tính là Nữ (`SEX_F`) hoặc Nam (`SEX_M`) và đầy đủ `ref_area`, `isco2`, `Title`, `obs_value`, `diem_phoi_nhiem_isco2`.
   - Chỉ giữ các quốc gia (`ref_area`) có đủ cả 2 giới (`so_gioi == 2`) để phép so sánh Nữ – Nam cùng tập quốc gia (`so_nuoc`).

2. **Tính tổng lao động và tỷ trọng theo từng giới:**
   - Cộng `obs_value` theo `(isco2, sex)` rồi xoay bảng (`pivot`) thành 2 cột `SEX_F` và `SEX_M`.
   - Tính tỷ trọng của mỗi nghề trong **tổng lao động của chính giới đó** trên toàn bộ các nghề:
     $$\text{ty\_trong\_nu}_i = \frac{\text{SEX\_F}_i}{\sum_j \text{SEX\_F}_j} \times 100\%$$
     $$\text{ty\_trong\_nam}_i = \frac{\text{SEX\_M}_i}{\sum_j \text{SEX\_M}_j} \times 100\%$$
   - Lấy tên nghề đầu tiên (`Title`) và điểm phơi nhiễm AI trung bình (`diem`) theo từng mã `isco2`.

3. **Tính độ chênh lệch và mức đóng góp vào khoảng cách phơi nhiễm AI:**
   - Chênh lệch tỷ trọng (đơn vị: điểm phần trăm, *percentage point*):
     $$\text{lech\_pct}_i = \text{ty\_trong\_nu}_i - \text{ty\_trong\_nam}_i$$
   - Mức đóng góp của nghề $i$ vào chênh lệch điểm phơi nhiễm AI trung bình giữa Nữ và Nam:
     $$\text{dong\_gop}_i = \frac{\text{lech\_pct}_i}{100} \times \text{diem}_i$$
   - Cộng $\text{dong\_gop}_i$ qua **toàn bộ** các nghề sẽ đúng bằng hiệu điểm phơi nhiễm AI trung bình giữa Nữ và Nam:
     $$\bar{E}_{\text{Nữ}} - \bar{E}_{\text{Nam}} = \sum_i \text{dong\_gop}_i$$

4. **Chọn và sắp xếp top nghề:**
   - Chọn `top_n` nghề (mặc định `10`) có giá trị tuyệt đối $|\text{dong\_gop}_i|$ lớn nhất.
   - Sắp xếp tăng dần theo `lech_pct` (giá trị âm mạnh nhất ở đầu, giá trị dương lớn nhất ở cuối) trước khi trả về bảng.

---

## 2. Liên kết với biểu đồ của hàm `ve_co_cau_gioi_theo_nghe`

- **Ý nghĩa từng cặp thanh ngang:**
  - Mỗi nghề hiển thị `ty_trong_nu` (thanh đỏ) và `ty_trong_nam` (thanh xanh), cùng điểm phơi nhiễm AI `diem` trong ngoặc sau tên nghề.
  - Ví dụ với *Domestic Cleaners and Helpers (0.12)*: **6.5%** nghĩa là trong 100 lao động Nữ nói chung (trên 37 nước) có 6.5 người làm nghề này; **1.2%** nghĩa là trong 100 lao động Nam nói chung có 1.2 người làm nghề này.

- **Vì sao phần trăm không cộng lại bằng 100%?**
  - **Cộng từng cặp Nữ + Nam không bằng 100%:** Mẫu số là *tổng lao động của từng giới trên toàn bộ các nghề* (`SEX_F.sum()` và `SEX_M.sum()`), không phải tổng số người làm riêng nghề đó (`SEX_F + SEX_M`).
  - **Cộng riêng toàn bộ thanh đỏ (hoặc xanh) trên hình không bằng 100%:** Biểu đồ chỉ vẽ `top_n = 10` nghề có $|\text{dong\_gop}|$ lớn nhất; phần còn lại nằm ở các nghề khác không hiển thị. Nếu cộng đủ mọi nghề trước bước `head(top_n)`, tổng cột `ty_trong_nu` và tổng cột `ty_trong_nam` đều đúng bằng **100%**.

- **Ý nghĩa việc tách 2 biểu đồ con (subplot):**
  - **Biểu đồ trên (`Nữ cao hơn Nam`):** gồm các nghề có `lech_pct >= 0`, giữ nguyên thứ tự tăng dần của bảng nên nghề có chênh lệch dương lớn nhất nằm trên cùng.
  - **Biểu đồ dưới (`Nam cao hơn Nữ`):** gồm các nghề có `lech_pct < 0`, đảo thứ tự bằng `.iloc[::-1]` nên nghề có chênh lệch âm mạnh nhất (Nam vượt trội nhất) nằm trên cùng.
  - Hai biểu đồ dùng chung trục X (`sharex=True`) nên có thể so sánh trực tiếp độ dài thanh giữa hai nhóm; chênh lệch giữa độ dài thanh đỏ và xanh (`lech_pct`) nhân với điểm trong ngoặc (`diem`) chính là mức đóng góp (`dong_gop`) của nghề đó vào khoảng cách phơi nhiễm AI Nữ – Nam.