# Từ điển phân tích




## `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` (mỗi hàng là một nhiệm vụ, 3.265 hàng, 427 nghề nghiệp)

| Biến số | Ý nghĩa |
|---|---|
| `label4d`, `label1d` | Nhãn nghề nghiệp (bốn chữ số) và nhóm chính (một chữ số), định dạng "mã - tên gọi" |
| `ISCO_08`, `Title` | Mã bốn chữ số ISCO-08 và tên nghề nghiệp |
| `taskID` | Số thứ tự nhiệm vụ trong nghề nghiệp |
| `Task_ISCO` | Mô tả nhiệm vụ từ ISCO-08 |
| `score_2023` | Điểm số nhiệm vụ từ chỉ số năm 2023 (Tài liệu nghiên cứu ILO số 96) |
| `Weaviate Status` | Trạng thái (thành công hoặc thất bại) của quá trình truy xuất cơ sở dữ liệu vector Weaviate cho lần chạy GPT-4o. Xem phương pháp luận trong tài liệu nghiên cứu |
| `predicted_score_2025_gpt4o`, `prediction_justification_gpt4o` | Điểm số năm 2025 do GPT-4o dự đoán và phần lập luận bằng văn bản của mô hình |
| `weaviate_status_gemini` | Trạng thái truy xuất tương tự cho lần chạy Gemini |
| `predicted_score_2025_gemini`, `prediction_justification_gemini` | Điểm số năm 2025 do Gemini Flash 1.5 dự đoán và phần lập luận của mô hình |
| `score_2025` | Điểm số nhiệm vụ cuối cùng năm 2025. Đối với các nhiệm vụ có `source` = predicted, đây là giá trị trung bình của hai dự đoán từ mô hình. Đối với `source` = reconciled, đây là điểm số được ấn định sau khi chuyên gia đối chiếu |
| `source` | `predicted` (3.219 nhiệm vụ) hoặc `reconciled` (46 nhiệm vụ) |
| `mean_score_2023`, `mean_score_2025` | Giá trị trung bình điểm số các nhiệm vụ của nghề nghiệp (cùng một giá trị trên mọi hàng nhiệm vụ của nghề nghiệp đó) |
| `SD_2023`, `SD_2025` | Độ lệch chuẩn của điểm số các nhiệm vụ thuộc nghề nghiệp |
| `potential25` | Phân loại mức độ tiếp xúc năm 2025 của nghề nghiệp (xem bên dưới) |
| `potential23` | Phân loại từ chỉ số năm 2023: Automation Potential (Tiềm năng tự động hóa), Augmentation Potential (Tiềm năng tăng cường), The Big Uknown (sic) (Ẩn số lớn), Not affected (Không bị ảnh hưởng) |


---

## Các công thức và ký hiệu:

### 1. Điểm tiềm năng tự động hóa cấp độ nhiệm vụ ($s_i$)

* **Công thức:**
  $$s_i = \frac{s_{i,\text{GPT-4o}} + s_{i,\text{Gemini}}}{2}$$

* **Ý nghĩa các biến:**
  * $s_i$: Điểm tiềm năng tự động hóa cuối cùng của nhiệm vụ thứ $i$ (thang đo không đơn vị từ $0$ đến $1$).
  * $s_{i,\text{GPT-4o}}$: Điểm điều chỉnh do mô hình GPT-4o đề xuất sau khi đối chiếu đánh giá của người lao động và chuyên gia.
  * $s_{i,\text{Gemini}}$: Điểm điều chỉnh do mô hình Gemini Flash 1.5 đề xuất sau khi đối chiếu đánh giá của người lao động và chuyên gia.

* **Ý nghĩa số đo:** Đo lường tính khả thi về mặt kỹ thuật trong việc tự động hóa một nhiệm vụ cụ thể bằng GenAI ($0$ = hoàn toàn không thể tự động hóa; $1$ = GenAI tự động hóa hoàn toàn mà không cần sự can thiệp của con người).

---

### 2. Các số đo phân phối cấp độ nghề nghiệp ($\mu$ và $\sigma$)

* **Công thức:**
  $$\mu = \frac{1}{K} \sum_{i=1}^{K} s_i$$
  $$\sigma = \sqrt{\frac{1}{K} \sum_{i=1}^{K} (s_i - \mu)^2}$$

* **Ý nghĩa các biến:**
  * $K$: Tổng số nhiệm vụ cấu thành nên nghề nghiệp đang xét (các nhiệm vụ được tính với trọng số bằng nhau).
  * $s_i$: Điểm tiềm năng tự động hóa của nhiệm vụ thứ $i$ thuộc nghề đó.
  * $\mu$ ($\text{Mean}$): Điểm trung bình cộng mức độ tiếp xúc GenAI của nghề (thang $[0, 1]$).
  * $\sigma$ ($\text{SD}$): Độ lệch chuẩn điểm số giữa các nhiệm vụ trong cùng một nghề (thang $[0, 1]$).

* **Ý nghĩa số đo:**
  * **$\mu$:** Phản ánh mức độ tiếp xúc trung bình chung của cả nghề nghiệp ($\mu$ càng cao, tỷ trọng công việc có khả năng bị GenAI thực hiện càng lớn).
  * **$\sigma$:** Phản ánh mức độ phân hóa tác động giữa các nhiệm vụ trong nghề ($\sigma$ cao = nghề vừa có nhiệm vụ dễ tự động hóa vừa có nhiệm vụ cần con người; $\sigma$ thấp = các nhiệm vụ chịu tác động đồng đều nhau).

---

### 3. Ý nghĩa hai thành phần kết hợp phân loại mức độ tiếp xúc

* **Cận dưới ($\mu - \sigma$):** Đại diện cho **mức sàn tự động hóa** của phần lớn nhiệm vụ trong nghề. Thành phần này dùng để nhận diện các nghề có rủi ro tự động hóa cao và đồng đều (khi $\mu - \sigma$ đạt ngưỡng cao, ngay cả nhóm nhiệm vụ ít chịu tác động nhất vẫn có khả năng bị tự động hóa đáng kể).
* **Cận trên ($\mu + \sigma$):** Đại diện cho **mức trần tự động hóa** của nhóm nhiệm vụ dễ bị tác động nhất trong nghề. Thành phần này dùng để phát hiện các nghề tuy có điểm trung bình $\mu$ thấp hoặc trung bình nhưng vẫn tồn tại những nhiệm vụ cụ thể chịu tác động rõ rệt từ GenAI (nơi GenAI đóng vai trò công cụ hỗ trợ, tăng cường năng suất).

---

## Phân loại mức độ tiếp xúc (`potential25`)

`potential25` là phân loại mức độ tiếp xúc của **nghề nghiệp**, được lặp lại trên mọi hàng nhiệm vụ của nghề nghiệp đó. Đây không phải là giá trị ở cấp độ nhiệm vụ. Giá trị này được xác định dựa trên giá trị trung bình (μ) và độ lệch chuẩn (σ) của điểm số các nhiệm vụ thuộc nghề nghiệp, như được định nghĩa trong Bảng 5 của tài liệu nghiên cứu (GenAI Exposure Gradients: Definition and Interpretation).

| Mức độ tiếp xúc với GenAI | Định nghĩa (giá trị trung bình và độ lệch chuẩn của điểm số nhiệm vụ) | Diễn giải |
|---|---|---|
| Exposed: Gradient 4 (Tiếp xúc cấp độ 4: Mức độ tiếp xúc cao nhất, độ biến thiên nhiệm vụ thấp) | μ ≥ 0.6 và μ − σ ≥ 0.5 | Mức độ tiếp xúc với GenAI cao và đồng đều giữa các nhiệm vụ trong nghề nghiệp. Hầu hết các nhiệm vụ hiện tại trong những công việc này đều có tiềm năng tự động hóa cao, với ít sự biến thiên về mức độ tiếp xúc ở cấp độ nhiệm vụ. |
| Exposed: Gradient 3 (Tiếp xúc cấp độ 3: Mức độ tiếp xúc đáng kể, độ biến thiên nhiệm vụ cao) | 0.5 ≤ μ < 0.6 và μ + σ ≥ 0.5 | Mức độ tiếp xúc của nghề nghiệp trên mức trung bình: mặc dù một số nhiệm vụ vẫn ít chịu tác động hơn, nhưng tiềm năng tự động hóa tổng thể của các nhiệm vụ hiện tại bằng GenAI đang gia tăng trong các nghề nghiệp này. |
| Exposed: Gradient 2 (Tiếp xúc cấp độ 2: Mức độ tiếp xúc trung bình, độ biến thiên nhiệm vụ cao) | 0.4 ≤ μ < 0.5 và μ + σ ≥ 0.5 | Mức độ tiếp xúc với AI của nghề nghiệp ở mức trung bình, với độ biến thiên cao ở cấp độ nhiệm vụ. Các nghề nghiệp này bao gồm sự pha trộn giữa một số nhiệm vụ tiếp xúc với GenAI và những nhiệm vụ khác không có rủi ro, khiến tác động diễn ra không đồng đều. |
| Exposed: Gradient 1 (Tiếp xúc cấp độ 1: Mức độ tiếp xúc thấp, độ biến thiên nhiệm vụ cao) | μ < 0.4 và μ + σ ≥ 0.5 | Mức độ tiếp xúc tổng thể với GenAI thấp ở cấp độ nghề nghiệp, nhưng độ biến thiên giữa các nhiệm vụ cao. Một số nhiệm vụ trong các nghề nghiệp này có tiềm năng tự động hóa cao, ngay cả khi xét trên tổng thể, nghề nghiệp đó vẫn phụ thuộc nhiều vào các nhiệm vụ có tiềm năng tự động hóa thấp. |
| Minimal Exposure (Tiếp xúc tối thiểu: Mức độ tiếp xúc thấp, độ biến thiên nhiệm vụ trung bình) | μ < 0.5 và μ + σ > 0.4 | Các nghề nghiệp có mức độ tiếp xúc với GenAI thấp, trong đó một số nhiệm vụ cho thấy tiềm năng tự động hóa ở mức trung bình, nhưng mức độ tiếp xúc tổng thể của nghề nghiệp vẫn còn hạn chế. |
| Not Exposed (Không tiếp xúc) | Các nghề nghiệp không đáp ứng bất kỳ điều kiện nào nêu trên. | Các nghề nghiệp mà hầu hết các nhiệm vụ tương đối không bị ảnh hưởng bởi GenAI, với độ biến thiên nhiệm vụ thấp và điểm số tiếp xúc trung bình ổn định ở mức thấp. |

Vì phân loại này được lặp lại trên mỗi hàng nhiệm vụ, nên việc đếm số hàng sẽ cho ra số lượng nhiệm vụ chứ không phải số lượng nghề nghiệp.