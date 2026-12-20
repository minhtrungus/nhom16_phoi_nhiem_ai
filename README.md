# Mức độ phơi nhiễm với AI tạo sinh có liên quan như thế nào đến sự biến động việc làm giữa các nhóm nghề nghiệp trên thế giới giai đoạn 2022–2025?

## Cau hoi phan tich

Khi cố định chỉ số phơi nhiễm GenAI năm 2025 vào cơ cấu việc làm theo nghề, điểm phơi nhiễm có trọng số việc làm thay đổi bao nhiêu trong giai đoạn 2022–2025 và chênh lệch bao nhiêu giữa nam, nữ và các nhóm thu nhập quốc gia hiện hành?

## Nguon du lieu

| Nguồn                          | Tệp                                                         | Định dạng |    Kích thước |
| ------------------------------- | ------------------------------------------------------------ | ------------ | ---------------: |
| ILOSTAT                         | `data/raw/EMP_TEMP_SEX_OC2_NB_A.csv`                       | CSV          | 61.681.624 bytes |
| ILO–NASK (điểm phơi nhiễm) | `data/external/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` | XLSX         |  2.598.951 bytes |
| World Bank Country API          | `data/external/world_bank_countries.json`                  | JSON         |    113.954 bytes |

- ILOSTAT: [https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_OC2_NB_A&amp;type=code&amp;format=.csv](https://rplumber.ilo.org/data/indicator/?id=EMP_TEMP_SEX_OC2_NB_A&type=code&format=.csv) (CC BY 4.0).
- ILO–NASK: ILO Working Paper 140 (`tai_lieu/WP140_web.pdf`), bảng điểm `Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx` (tài liệu ILO, dùng cho mục đích học tập).
- World Bank: [https://api.worldbank.org/v2/country?format=json&amp;per_page=400](https://api.worldbank.org/v2/country?format=json&per_page=400) (World Bank Open Data, CC BY 4.0).
- Ngày tải dữ liệu: 06/12/2026.

## Cach chay

Đặt dữ liệu thô vào đúng thư mục:

- `data/raw/EMP_TEMP_SEX_OC2_NB_A.csv`
- `data/external/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx`
- `data/external/world_bank_countries.json`

Chạy từ thư mục gốc:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

## Cau truc thu muc

```text
nhom16_phoi_nhiem_ai/
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── DUONG_DAN_KHO.txt
├── data/
│   ├── raw/
│   ├── external/
│   ├── interim/
│   └── processed/
├── src/phoi_nhiem_ai/
│   ├── __init__.py
│   ├── cau_hinh.py
│   ├── lop_co_so.py
│   ├── nap.py
│   ├── lam_sach.py
│   ├── phan_tich.py
│   └── bieu_do.py
├── tests/
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   ├── test_bieu_do.py
│   └── test_chay.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
├── ket_qua/
│   ├── hinh/
│   ├── bang/
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp              | Tệp chứa                         | Trách nhiệm                                                                             |
| ---------------------- | ---------------------------------- | ----------------------------------------------------------------------------------------- |
| `CauHinhDuAn`        | `src/phoi_nhiem_ai/cau_hinh.py`  | Đọc và kiểm tra `cau_hinh.yaml`.                                                    |
| `LoiCauHinh`         | `src/phoi_nhiem_ai/cau_hinh.py`  | Lỗi cấu hình dự án.                                                                  |
| `LoiDuLieu`          | `src/phoi_nhiem_ai/lop_co_so.py` | Lỗi dữ liệu chung của dự án.                                                        |
| `ThieuCotError`      | `src/phoi_nhiem_ai/lop_co_so.py` | Lỗi thiếu cột dữ liệu bắt buộc.                                                    |
| `BangRongError`      | `src/phoi_nhiem_ai/lop_co_so.py` | Lỗi bảng dữ liệu rỗng.                                                               |
| `LoiPhanTich`        | `src/phoi_nhiem_ai/lop_co_so.py` | Lỗi trong quá trình phân tích dữ liệu.                                             |
| `LoiBieuDo`          | `src/phoi_nhiem_ai/lop_co_so.py` | Lỗi trong quá trình vẽ biểu đồ.                                                    |
| `NguonDuLieu`        | `src/phoi_nhiem_ai/lop_co_so.py` | Lớp trừu tượng định nghĩa giao diện nạp dữ liệu và kiểm tra cột bắt buộc. |
| `NguonILOSTAT`       | `src/phoi_nhiem_ai/nap.py`       | Đọc CSV ILOSTAT, lọc năm và tách mã nghề ISCO-2.                                  |
| `NguonDiemPhoiNhiem` | `src/phoi_nhiem_ai/nap.py`       | Đọc Excel điểm phơi nhiễm và gộp lên cấp ISCO-2.                                |
| `NguonWorldBank`     | `src/phoi_nhiem_ai/nap.py`       | Đọc JSON quốc gia World Bank và chuẩn hóa mã vùng, nhóm thu nhập.               |
| `BoTaiDuLieu`        | `src/phoi_nhiem_ai/nap.py`       | Kiểm tra tệp nguồn tồn tại theo cấu hình.                                          |
| `BoNoiDuLieu`        | `src/phoi_nhiem_ai/lam_sach.py`  | Nối ba nguồn và trả bảng đối soát.                                                |
| `BoLamSach`          | `src/phoi_nhiem_ai/lam_sach.py`  | Làm sạch bảng đã nối và đếm 4 loại khuyết tật.                                |
| `PhanTichPhoiNhiem`  | `src/phoi_nhiem_ai/phan_tich.py` | Tính điểm có trọng số và các bảng so sánh theo nước, giới, thu nhập, nghề. |
| `TrucQuanPhoiNhiem`  | `src/phoi_nhiem_ai/bieu_do.py`   | Vẽ các biểu đồ PNG từ kết quả phân tích.                                        |
| `DieuPhoi`           | `chay.py`                        | Điều phối các giai đoạn, ghi bảng, ảnh, `tom_tat.json` và nhật ký.           |
| `NhiemVu`            | `chay.py`                        | Một nhiệm vụ (task) của nghề nghiệp                                          |
| `Nghe`               | `chay.py`                        | Một nghề nghiệp trong NguonDiemPhoiNhiem                                     |

## Quyet dinh lam sach du lieu

| Khuyết tật                                                 | Cách xử lý                                                                                             | Lý do                                                                                         |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `obs_value` thiếu hoặc âm                               | Bỏ dòng (6.420 dòng bị loại cùng các dòng thiếu `ref_area`)                                    | Không có căn cứ suy đoán số việc làm; điền 0 làm sai tổng và trọng số.         |
| Bản ghi trùng                                              | `drop_duplicates()` sau chuẩn hóa (44 dòng)                                                          | Tránh đếm một quan sát nhiều lần.                                                       |
| Sai kiểu số / mã nghề                                    | `pd.to_numeric(errors="coerce")`; `isco2` giữ chuỗi 2 ký tự (0 ô sai kiểu)                      | Đưa về kiểu tính toán được và giữ số 0 đầu của mã nghề.                       |
| Danh mục `sex`, `ref_area` chưa chuẩn                 | Bỏ khoảng trắng thừa, ánh xạ `Total/Male/Female/Other` → `SEX_T/SEX_M/SEX_F/SEX_O` (41.007 ô) | Thống nhất nhãn để lọc và ghép theo giới.                                             |
| Thiếu `diem_phoi_nhiem_isco2`, `Title`, `ma_thu_nhap` | Giữ dòng, không dùng cho phân tích tương ứng                                                     | Không làm mất số việc làm của các nghề như 01, 02, 03 không có điểm trong Excel. |

## Ket qua chinh

Sau khi làm sạch còn 34.543 dòng từ 41.007 dòng bảng nối. Các kết quả dưới đây khớp với `ket_qua/tom_tat.json`:

- Số nước có đủ hai mốc năm 2022 và 2025: **37**.
- Thay đổi điểm phơi nhiễm trung bình 2022–2025: **0.0028** điểm (thang 0–1).
- Chênh lệch điểm trung bình Nữ − Nam năm 2025: **0.04** điểm.
- Nhóm thu nhập có mức tăng trung bình cao nhất: **LIC**, mức tăng **0.007** điểm.
- Nghề có điểm phơi nhiễm cao nhất (mã ISCO-2): **41**.
- Nghề đóng góp lớn nhất vào điểm chung (mã ISCO-2): **52**.

## Moi truong

- Python 3.12.2
- Windows 11 x64 (10.0.26300)
