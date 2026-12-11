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
## Xóa
Bước 1 — Xác định hai mốc năm và lọc lát cắt dữ liệu:

Kiểm tra xem người dùng có truyền đối tượng cấu hình vào hay không để lấy hai giá trị năm đầu và năm cuối; nếu không truyền thì tự lấy giá trị nhỏ nhất và lớn nhất từ cột năm của dữ liệu.

Gọi lại hàm lọc tập cân bằng đã viết ở bước trước để đảm bảo chỉ làm việc với các nước có mặt ở cả hai mốc năm.

Lọc tiếp bảng dữ liệu theo hai điều kiện đồng thời: cột giới tính chỉ bằng nhãn tổng hợp (SEX_T), và cột năm chỉ nằm trong danh sách gồm đúng hai mốc năm đầu – cuối (loại bỏ các năm ở giữa nếu có).

Bước 2 — Tính điểm phơi nhiễm cho từng quốc gia theo từng năm:

Gom nhóm bảng dữ liệu đã lọc theo bộ 4 cột định danh của quốc gia và thời gian: mã nước, mã vùng, nhóm thu nhập, và năm (vì mã vùng và nhóm thu nhập gắn cố định với từng nước nên đưa luôn vào khóa gom nhóm sẽ giữ lại được hai cột này mà không làm tách nhỏ nhóm).

Với mỗi nhóm con vừa gom, trích xuất hai chuỗi số liệu là số việc làm và điểm phơi nhiễm nghề rồi truyền vào hàm tính điểm có trọng số bạn đã viết từ trước.

Kết quả thu được là một bảng dạng dài, trong đó mỗi dòng đại diện cho một quốc gia tại một năm kèm theo điểm phơi nhiễm tổng hợp của năm đó.

Bước 3 — Xoay bảng từ dạng dài sang dạng rộng (pivot):

Thực hiện thao tác xoay bảng để đưa các giá trị ở cột năm lên làm tên cột mới: giữ bộ 3 cột thông tin quốc gia (mã nước, mã vùng, nhóm thu nhập) làm chỉ số dòng, cột năm làm tiêu đề cột, và cột điểm vừa tính làm giá trị bên trong các ô.

Đưa chỉ số dòng trở lại thành các cột bình thường, đồng thời đổi tên hai cột năm (ví dụ từ số năm sang dạng tên có tiền tố điểm kèm năm) để dễ đọc và tránh nhầm lẫn tên cột là số nguyên.

Bước 4 — Xử lý trường hợp thiếu và tính cột chênh lệch:

Loại bỏ các dòng quốc gia nếu một trong hai cột điểm năm đầu hoặc năm cuối bị rỗng (có thể xảy ra nếu một nước tuy có tên trong dữ liệu nhưng toàn bộ số việc làm ở năm đó bằng 0 nên điểm trả về bị khuyết).

Tạo cột biến động mới bằng phép trừ trực tiếp giữa cột điểm năm cuối và cột điểm năm đầu.

Bước 5 — Sắp xếp thứ tự cột và hoàn thiện:

Sắp xếp lại thứ tự các cột đầu ra cho mạch lạc (thông tin định danh quốc gia đứng trước, tiếp đến là điểm năm đầu, điểm năm cuối, và cột chênh lệch ở cuối cùng) rồi trả về bảng kết quả mới.