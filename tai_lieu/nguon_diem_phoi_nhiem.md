# `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`  có tài liệu chính thức là file `WP140_web.pdf`

# Bối cảnh

## 1. Sơ đồ tổng quát 10 bước (Trang 26–27 — Hình 11)

* **Dịch - tóm tắt:** Quy trình 10 bước đi từ $29.753$ nhiệm vụ 6 chữ số của Ba Lan $\rightarrow$ rút mẫu $2.861$ nhiệm vụ khảo sát người lao động $\rightarrow$ phân cụm ngữ nghĩa và rút $608$ nhiệm vụ để chuyên gia thẩm định $\rightarrow$ dùng AI hiệu chỉnh $608$ nhiệm vụ rồi nhân rộng ra $2.253$ nhiệm vụ còn lại thành **Kho tri thức 1 ($\mathcal{R}_1$)** $\rightarrow$ dự đoán điểm cho $3.265$ nhiệm vụ quốc tế ISCO-08 $\rightarrow$ rà soát thủ công $364$ nhiệm vụ biến động mạnh để lập **Kho tri thức 2 ($\mathcal{R}_2$)** $\rightarrow$ dự đoán điểm cuối cùng cho toàn bộ danh mục.
* **Giải thích:** Quy trình vận hành theo mô hình **"đồng hồ cát"**: thu hẹp dữ liệu để con người và chuyên gia tinh lọc ra một bộ lõi chuẩn xác, sau đó dùng AI nhân rộng có kiểm soát ngữ cảnh ra hàng chục nghìn nhiệm vụ còn lại.
* **Công thức:**
  $$\mathcal{T}_{\text{PL}}\,(29.753) \xrightarrow{\text{Khảo sát}} \mathcal{T}_{\text{survey}}\,(2.861) \xrightarrow{\text{Chuyên gia}} \mathcal{T}_{\text{expert}}\,(608) \xrightarrow{\text{Nhân rộng}} \mathcal{R}_1\,(2.861) \xrightarrow{\text{Rà soát}} \mathcal{R}_2\,(3.265) \longrightarrow \text{score}_{2025}$$

---

## 2. Hiệu chỉnh 608 nhiệm vụ mẫu bằng AI trọng tài (Trang 30–31 — Mục 5)

* **Dịch - tóm tắt:** Với $608$ nhiệm vụ mẫu có cả điểm khảo sát người lao động và điểm chuyên gia, nhóm nghiên cứu dùng **GPT-4o** và **Gemini Flash 1.5** làm "trọng tài độc lập" để phân tích bản chất công việc và chốt điểm mới (tương quan hai mô hình đạt $r = 0,96$). Điểm hiệu chỉnh cuối cùng là trung bình cộng của hai mô hình.
* **Giải thích:** Bước này triệt tiêu thiên kiến từ cả hai phía: hạ điểm các việc tay chân mà người lao động chấm quá cao do nhầm GenAI với robot vật lý (như *hàn kim loại* giảm từ $0,43 \rightarrow 0,05$), đồng thời nâng điểm các việc xử lý văn bản/số liệu mà người lao động đánh giá thấp (như *lập ngân sách hộ gia đình* tăng từ $0,37 \rightarrow 0,64$).
* **Công thức:**
  $$s_{i,\text{adj}} = \frac{f_{\text{GPT-4o}}\big(\text{task}_i,\, s_{i,\text{survey}},\, s_{i,\text{expert}}\big) + f_{\text{Gemini}}\big(\text{task}_i,\, s_{i,\text{survey}},\, s_{i,\text{expert}}\big)}{2} \quad (i = 1, \dots, 608)$$
  *(Trong đó $s_{i,\text{survey}},\, s_{i,\text{expert}} \in [0, 1]$ là điểm trung bình của khảo sát và chuyên gia).*

---

## 3. Nhân rộng điểm cho toàn bộ 2.861 nhiệm vụ khảo sát (Trang 34 — Mục 6)

* **Dịch - tóm tắt:** Với $2.253$ nhiệm vụ khảo sát chưa qua chuyên gia, hai mô hình GPT-4o và Gemini Flash 1.5 dự đoán điểm điều chỉnh dựa trên điểm khảo sát gốc của nhiệm vụ đó kèm bộ điểm chuẩn ($s_{\text{adj}}$) của các nhiệm vụ nằm cùng cụm ngữ nghĩa và cùng nhóm nghề ($r = 0,95$). Gộp $608$ nhiệm vụ đã hiệu chỉnh và $2.253$ nhiệm vụ vừa dự đoán tạo thành **Kho tri thức 1 ($\mathcal{R}_1$)**.
* **Giải thích:** Ép AI **"soi gương"** vào các nhiệm vụ tương đồng đã được chuyên gia nắn chỉnh trong cùng cụm ngữ nghĩa, giúp tự động điều chỉnh các điểm khảo sát lệch chuẩn theo đúng quy luật chung mà không cần chuyên gia chấm lại từ đầu.
* **Công thức:**
  $$s_{j,\text{pred}} = \frac{g_{\text{GPT-4o}}\big(\text{task}_j,\, s_{j,\text{survey}},\, \mathcal{C}_j\big) + g_{\text{Gemini}}\big(\text{task}_j,\, s_{j,\text{survey}},\, \mathcal{C}_j\big)}{2}, \qquad s_k^{(\mathcal{R}_1)} = \begin{cases} s_{k,\text{adj}} & \text{nếu } k \in 608 \\ s_{k,\text{pred}} & \text{nếu } k \in 2.253 \end{cases}$$
  *(Trong đó $\mathcal{C}_j$ là tập các nhiệm vụ và điểm chuẩn cùng cụm ngữ nghĩa với nhiệm vụ $j$).*

---

## 4. Dự đoán điểm ISCO-08 & chốt giá trị `score_2025` (Trang 35–36 — Mục 7)

* **Dịch - tóm tắt:** Nạp $\mathcal{R}_1$ vào cơ sở dữ liệu vector làm ngữ cảnh (RAG) cho GPT-4o dự đoán điểm $3.265$ nhiệm vụ ISCO-08 (ẩn biến `score_2023` để tránh thiên kiến). Sau đó lọc ra $364$ nhiệm vụ lệch quá $25\%$ so với năm 2023 để nhóm tác giả rà soát đồng thuận thủ công, tạo thành **Kho tri thức 2 ($\mathcal{R}_2$)**. Cuối cùng, hệ thống chạy lại dự đoán dựa trên cả $\mathcal{R}_1$ và $\mathcal{R}_2$ để xuất ra cột `score_2025`.
* **Giải thích:** Mỗi lần chấm điểm, AI được cấp đồng thời mốc sàn ($50$ việc điểm thấp nhất), mốc trần ($50$ việc điểm cao nhất) và $30$ việc gần nhất về ngữ nghĩa. Vòng rà soát thủ công các ca biến động $>25\%$ giúp kiểm soát chặt các nghề thay đổi mạnh giai đoạn 2023–2025 (như lập trình viên tăng điểm, thư ký văn phòng giảm điểm).
* **Công thức:**
  $$\text{Điều kiện lọc rà soát: } \frac{\left|s_{x,2025}^{(1)} - s_{x,2023}\right|}{s_{x,2023}} > 0,25 \implies \text{Xây dựng } \mathcal{R}_2$$
  $$\text{score}_{2025}(x) = \Phi_{\text{LLM}}\Big(\text{task}_x,\, \text{ISCO}_x \;\Big|\; \mathcal{B}_{50}(\mathcal{R}_1),\, \mathcal{T}_{50}(\mathcal{R}_1),\, \mathcal{N}_{30}(x; \mathcal{R}_1),\, \mathcal{N}_{k}(x; \mathcal{R}_2)\Big)$$
  *(Trong đó $\mathcal{B}_{50}, \mathcal{T}_{50}$ là $50$ nhiệm vụ đáy/trần của $\mathcal{R}_1$; $\mathcal{N}_{30}, \mathcal{N}_k$ là các nhiệm vụ gần nhất về ngữ nghĩa truy xuất từ $\mathcal{R}_1$ và $\mathcal{R}_2$).*

---

## 5. `mean_score_2023` và `mean_score_2025` (Trang 36–38, 40–42, 48 — Mục 7, 8, 9 & Phụ lục)

* **Dịch - tóm tắt:** Trung bình cộng không trọng số điểm tự động hóa của toàn bộ nhiệm vụ thuộc một nghề 4 chữ số ISCO-08. `mean_score_2023` tổng hợp từ điểm năm 2023 (chỉ dùng GPT-4), còn `mean_score_2025` tổng hợp từ `score_2025` (đã hiệu chỉnh qua khảo sát lao động, chuyên gia và hệ thống RAG). Tính chung toàn bộ danh mục ISCO-08, chỉ số này giảm nhẹ từ $0,30$ (2023) xuống $0,29$ (2025).
* **Giải thích:** Đo **cường độ tiếp xúc trung bình** của cả nghề với GenAI trên thang $[0, 1]$ (mọi đầu việc có trọng số ngang nhau). Đối chiếu 2 năm cho thấy nhóm văn thư giảm điểm (do thực tế GenAI chưa thay thế hoàn toàn như kỳ vọng năm 2023), trong khi nhóm CNTT, lập trình, tài chính tăng mạnh điểm nhờ AI bổ sung năng lực đa phương tiện và tự hành (*agentic*).
* **Công thức:**
  $$\text{mean\_score}_{j,t} = \mu_{j,t} = \frac{1}{N_j} \sum_{i=1}^{N_j} s_{i,t} \qquad (t \in \{2023, 2025\})$$
  *(Với $N_j$ là tổng số nhiệm vụ của nghề $j$, và $s_{i,t} \in [0, 1]$ là điểm nhiệm vụ $i$ tại năm $t$).*

---

## 6. `SD_2023` và `SD_2025` (Trang 37–38, 40 — Mục 8, 9 & Bảng 5)

* **Dịch - tóm tắt:** Độ lệch chuẩn (*Standard Deviation*) của tập điểm nhiệm vụ trong cùng một nghề 4 chữ số ISCO-08 tại năm 2023 và 2025. Sang năm 2025, độ phân tán `SD_2025` thu hẹp đáng kể so với năm 2023 (Hình 17).
* **Giải thích:** Đo **mức độ đồng đều hay phân hóa giữa các đầu việc trong cùng một nghề**:
  * **SD thấp ($\sigma$ nhỏ):** Các đầu việc chịu tác động đồng nhất — cùng khó tự động hóa (thợ nề `7112`: $\mu = 0,09,\, \sigma = 0,01$) hoặc cùng dễ tự động hóa (nhập liệu `4132`: $\mu = 0,70,\, \sigma = 0,03$).
  * **SD cao ($\sigma$ lớn):** Nghề pha trộn mạnh giữa đầu việc AI làm được và đầu việc bắt buộc cần con người (tài xế taxi `8322`: $\mu = 0,28,\, \sigma = 0,23$).
* **Công thức:**
  $$\text{SD}_{j,t} = \sigma_{j,t} = \sqrt{\frac{1}{N_j} \sum_{i=1}^{N_j} \left(s_{i,t} - \mu_{j,t}\right)^2} \qquad (t \in \{2023, 2025\})$$

---

## Cột ĐẠI DIỆN NHẤT cho mức độ một nghề bị AI thay thế (Trang 11, 37–38, 40, 44, 47)

Tài liệu đo **tiềm năng tiếp xúc kỹ thuật (*exposure*)** chứ chưa đo tỷ lệ sa thải thực tế. Đại diện chuẩn xác nhất cho nguy cơ bị AI thay thế là **tổ hợp `mean_score_2025` cao đi kèm `SD_2025` thấp — được mã hóa thành nhóm `Gradient 4` (ở cột `Exposure`)**; xét riêng một biến số liên tục đơn lẻ thì **`mean_score_2025`** là chỉ số đại diện nhất:

* **Tính toàn diện cấp nghề nghiệp:** Một nghề là một "gói nhiệm vụ" (*bundle of tasks*), nên phải dùng trung bình cấp nghề (`mean_score`) thay vì điểm từng việc (`score_2025`), và bản `2025` chính xác hơn `2023` nhờ đã hiệu chỉnh bằng dữ liệu khảo sát con người và chuyên gia.
* **Vai trò quyết định của `SD_2025`:** Nếu `SD_2025` cao (`Gradient 1–3`), các đầu việc khó tự động hóa sẽ đóng vai trò **"vùng đệm" (*buffer*)** giữ chân người lao động phối hợp cùng AI. Chỉ khi `mean_score_2025` cao **đồng thời** `SD_2025` đủ thấp ($\mu - \sigma \ge 0,5$), nghề đó mới mất vùng đệm và đối mặt rủi ro tự động hóa thay thế cao nhất (`Gradient 4` — gồm $13$ nghề như nhập liệu, đánh máy, kế toán ghi sổ, phân tích tài chính).
* **Công thức nhận diện (`Gradient 4`):**
  $$\text{Rủi ro thay thế cao nhất (Gradient 4)} \iff \begin{cases} \text{mean\_score}_{2025} \ge 0,6 \\ \text{mean\_score}_{2025} - \text{SD}_{2025} \ge 0,5 \end{cases}$$


---


# Từ điển dữ liệu

(mỗi hàng là một nhiệm vụ, 3.265 hàng, 427 nghề nghiệp)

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