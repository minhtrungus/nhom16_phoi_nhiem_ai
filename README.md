# Mức độ phơi nhiễm với AI tạo sinh có liên quan như thế nào đến sự biến động việc làm giữa các nhóm nghề nghiệp trên thế giới giai đoạn 2022–2025?

**Câu hỏi :** Khi cố định chỉ số phơi nhiễm GenAI năm 2025 vào cơ cấu việc làm theo nghề, điểm phơi nhiễm có trọng số việc làm thay đổi bao nhiêu trong giai đoạn 2022–2025 và chênh lệch bao nhiêu giữa nam, nữ và các nhóm thu nhập quốc gia hiện hành?

## Nguồn dữ liệu

ILOSTAT, ILO–NASK và World Bank Country API.
TV2 ghi URL, ngày tải, giấy phép, kích thước và SHA-256 trước khi code phép nối.

## Cach chay

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Ban đầu các hàm ném `NotImplementedError`; từng PR triển khai chức năng và bổ sung test theo tài liệu phân công. Việc chưa làm được ghi trong issue hoặc tài liệu phân công, không ghi nhãn giao việc trong mã nguồn.

## Cấu trúc thư mục

Giữ đúng cây trong đề. Không thêm script ở gốc. Dữ liệu chảy một chiều:

```text
data/raw + data/external -> data/interim -> data/processed -> ket_qua
```

Git không lưu thư mục rỗng. Các tệp `.gitkeep` rỗng chỉ giữ cây thư mục này trong commit đầu tiên; chúng không phải dữ liệu, không được pipeline đọc và có thể xóa khi thư mục đã có tệp được theo dõi.

Sáu chữ ký hàm cố định theo yêu cầu, không tự đổi:

```python
nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame
lam_sach(df: pd.DataFrame) -> pd.DataFrame
thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]
tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame
tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]
ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]
```

## Danh sách class

| Thành viên       | Class phải hoàn thiện                                        |
| ------------------ | --------------------------------------------------------------- |
| Nguyễn Minh Trung | `CauHinhDuAn`, lớp điều phối pipeline                     |
| Phạm Quốc Triều | `NguonDuLieu`, ba lớp nguồn, `BoNoiDuLieu`, `BoLamSach` |
| Lâm Nhật Tiến   | `PhanTichPhoiNhiem`, `TrucQuanPhoiNhiem`                    |

Phải có ABC và ít nhất hai lớp con, composition, hai special methods, property,
classmethod hoặc staticmethod, cùng ngoại lệ riêng.
