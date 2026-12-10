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

---

## 3. Cài đặt bằng Pandas

**Lưu ý kỹ thuật:** Khi tính tổng việc làm để xếp hạng `source`, cần tính trên cùng một lát cắt giới tính (ưu tiên `SEX_T` nếu có) để tránh nguồn báo cáo tách `SEX_M`/`SEX_F` bị tính tổng gấp đôi so với nguồn chỉ có `SEX_T`.

```python
import pandas as pd


def chon_nguon_dai_dien(df: pd.DataFrame) -> pd.DataFrame:
    """Chon mot nguon (source) dai dien cho moi cap nuoc - nam de tranh dem lap.

    Ly do chon:
        Uu tien nguon co tong so viec lam lon nhat trong nam vi phan anh
        pham vi bao phu nen kinh te day du nhat (bao gom ca khu vuc phi chinh thuc).
    """
    df_tinh_tong = df[df["sex"] == "SEX_T"] if "SEX_T" in df["sex"].values else df

    tong_theo_nguon = (
        df_tinh_tong.groupby(["ref_area", "time", "source"], as_index=False)["obs_value"]
        .sum()
    )

    nguon_duoc_chon = (
        tong_theo_nguon.sort_values("obs_value", ascending=False)
        .drop_duplicates(subset=["ref_area", "time"], keep="first")
        [["ref_area", "time", "source"]]
    )

    return df.merge(nguon_duoc_chon, on=["ref_area", "time", "source"], how="inner")
```
