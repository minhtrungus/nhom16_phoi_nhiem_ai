"""Kiểm thử lớp BoNoiDuLieu."""

import json

import pandas as pd
import pytest

from phoi_nhiem_ai.lam_sach import BoNoiDuLieu, lam_sach, thong_ke_lam_sach
from phoi_nhiem_ai.nap import NguonILOSTAT, NguonDiemPhoiNhiem, NguonWorldBank
from phoi_nhiem_ai.lop_co_so import BangRongError, LoiDuLieu, ThieuCotError

MAU_BANG_NOI = "tests/du_lieu_mau/bang_da_noi.csv"


def _tao_nguon(tmp_path, ten="Viet Nam"):
    # ILOSTAT CSV
    p1 = tmp_path / "ilostat.csv"
    pd.DataFrame(
        [
            {
                "ref_area.label": ten,
                "source.label": "LFS",
                "sex.label": "Total",
                "classif1.label": "Occupation (ISCO-08), 2 digit level: 25 - ICT",
                "time": 2022,
                "obs_value": 100.0,
            },
            {
                "ref_area.label": ten,
                "source.label": "LFS",
                "sex.label": "Total",
                "classif1.label": "Occupation (ISCO-08), 2 digit level: 61 - Agriculture",
                "time": 2022,
                "obs_value": 200.0,
            },
        ]
    ).to_csv(p1, index=False)

    # Điểm XLSX
    p2 = tmp_path / "diem.xlsx"
    pd.DataFrame(
        [
            {"ISCO_08": "2511", "Title": "Systems analyst", "mean_score_2025": 0.8},
            {"ISCO_08": "6111", "Title": "Crop grower", "mean_score_2025": 0.2},
        ]
    ).to_excel(p2, index=False)

    # World Bank JSON:
    p3 = tmp_path / "wb.json"
    p3.write_text(
        json.dumps(
            [
                {"page": 1, "pages": 1, "per_page": "1", "total": 1},
                [
                    {
                        "id": "VNM",
                        "name": ten,
                        "region": {"id": "EAP"},
                        "incomeLevel": {"id": "LM"},
                    }
                ],
            ]
        ),
        encoding="utf-8",
    )

    return NguonILOSTAT(p1), NguonDiemPhoiNhiem(p2), NguonWorldBank(p3)


def test_noi_binh_thuong(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)
    df = BoNoiDuLieu(ilostat, diem, wb).noi()

    assert list(df.columns) == [
        "ref_area",
        "source",
        "sex",
        "isco2",
        "Title",
        "time",
        "obs_value",
        "diem_phoi_nhiem_isco2",
        "ma_vung",
        "ma_thu_nhap",
    ]

    assert set(df["ref_area"]) == {"VNM"}
    assert set(df["isco2"]) == {"25", "61"}
    assert len(df) == 2
    assert df["ma_vung"].notna().all()
    assert df["ma_thu_nhap"].notna().all()


def test_noi_khong_khop_ten(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path, "Viet Nam")
    p = wb.duong_dan
    dl = json.loads(p.read_text(encoding="utf-8"))
    dl[1][0]["name"] = "Khac"  # tên WB không khớp ILOSTAT
    p.write_text(json.dumps(dl), encoding="utf-8")

    df = BoNoiDuLieu(ilostat, diem, wb).noi()
    assert df["ref_area"].isna().all()
    assert df["ma_vung"].isna().all()


def test_bang_doi_soat(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)
    bd = BoNoiDuLieu(ilostat, diem, wb).bang_doi_soat
    assert list(bd["nguon"]) == ["ILOSTAT", "DiemPhoiNhiem", "WorldBank"]
    assert list(bd["so_dong"]) == [2, 2, 1]
    assert list(bd["so_cot"]) == [6, 3, 4]


def test_noi_khong_khop_ma_nghe(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)

    df_diem = pd.DataFrame(
        [
            {"ISCO_08": "9911", "Title": "Unknown", "mean_score_2025": 0.5},
        ]
    )
    df_diem.to_excel(diem.duong_dan, index=False)

    ket_qua = BoNoiDuLieu(ilostat, diem, wb).noi()

    assert len(ket_qua) == 2
    assert ket_qua["diem_phoi_nhiem_isco2"].isna().all()


def test_len(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)
    b = BoNoiDuLieu(ilostat, diem, wb)
    assert len(b) == len(b.noi()) == 2


def _bang_loi() -> pd.DataFrame:
    """Bang 8 dong co du khuyet tat"""
    return pd.DataFrame(
        {
            "ref_area": [
                "Viet Nam",
                " Viet Nam",
                "Viet Nam",
                "Viet Nam",
                "Viet Nam",
                "Viet Nam",
                "Lao",
                "Lao",
            ],
            "source": ["LFS"] * 8,
            "sex": [
                "Total",
                "Total",
                "Female",
                "Male",
                "Male",
                "Total",
                "Total",
                "Total",
            ],
            "isco2": ["25", "25", "61", "61", "25", "61", "25", 1],
            "Title": ["A", "A", "B", "B", "A", "B", "A", "B"],
            "time": [2022, 2022, 2022, 2022, 2025, 2025, 2025, 2025],
            "obs_value": ["100", 100.0, 48, "abc", None, -5, 60, "10"],
            "diem_phoi_nhiem_isco2": [0.8, 0.8, 0.2, 0.2, 0.8, 0.2, None, None],
            "ma_vung": ["EAS"] * 8,
            "ma_thu_nhap": ["LMC"] * 6 + [None, None],
        }
    )


# ==========================TEST LAM_SACH===================================
def test_lam_sach_bang_rong():
    """Kiểm tra tệp rỗng được chuẩn thành BangRongError"""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc(tmp_path):
    bang = _bang_loi().drop(columns=["obs_value"])
    with pytest.raises(ThieuCotError, match="obs_value"):
        lam_sach(bang)


def test_lam_sach_cot_toan_gia_tri_thieu():
    """Kiểm tra tệp có cột thiếu giá trị"""
    bang = _bang_loi().assign(ma_thu_nhap=None)
    with pytest.raises(LoiDuLieu, match="ma_thu_nhap"):
        lam_sach(bang)


def test_lam_sach_sua_kieu():
    """Kiểm tra tệp có cột chứa giá trị sai kiểu"""
    sau = lam_sach(_bang_loi())
    assert sau["obs_value"].dtype == "float64"
    assert "01" in set(sau["isco2"])


def test_lam_sach_bang_mau_khong_doi_so_dong():
    """Kiểm tra với tệp mẫu chuẩn có thiếu dòng sau khi lam_sach không"""
    bang_goc = pd.read_csv(MAU_BANG_NOI, dtype={"isco2": str})
    ket_qua = lam_sach(bang_goc)
    assert len(ket_qua) == 12
    assert set(ket_qua["isco2"]) == {"25", "61"}
    assert set(ket_qua["sex"]) == {"SEX_T", "SEX_M", "SEX_F"}


def test_lam_sach_bang_loi_con_bon_dong():
    """Kiểm tra với _bang_loi sau khi lam_sach (con 4 dong)"""
    sau = lam_sach(_bang_loi())
    assert sorted(sau["isco2"]) == ["01", "25", "25", "61"]
    assert pd.api.types.is_integer_dtype(sau["time"])


# ====================================TEST THONG_KE=======================================
def test_thong_ke_tinh_tay():
    """Kiểm tra dict thong ke sau lam sach với _bang_loi"""
    truoc = _bang_loi()
    assert thong_ke_lam_sach(truoc, lam_sach(truoc)) == {
        "gia_tri_thieu": 3,  # dong 3 ("abc"), dong 4 (None), dong 5 (-5)
        "ban_ghi_trung": 1,  # dong 1 trung dong 0 sau khi bo khoang trang
        "kieu_sai": 1,  # "abc"
        "danh_muc_chuan_hoa": 9,  # 8 o sex doi sang SEX_* + 1 o truoc, ban_sao
    }


def test_thong_ke_bang_sach_toan_khong():
    """Kiểm tra dict thống kê sau lam sach voi bang_noi_mau"""
    truoc = pd.read_csv(MAU_BANG_NOI, dtype={"isco2": str})
    assert thong_ke_lam_sach(truoc, lam_sach(truoc)) == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_sau_khong_khop_truoc():
    truoc = _bang_loi()
    with pytest.raises(LoiDuLieu, match="khong phai ket qua"):
        thong_ke_lam_sach(truoc, truoc.head(2))


# ====================================TEST LAM_SACH KHONG SUA INPUT====================
def test_lam_sach_khong_sua_input():
    """Kiểm tra input truoc va sau làm sạch có bị sửa không"""
    truoc = _bang_loi()
    ban_sao = truoc.copy(deep=True)
    lam_sach(truoc)
    pd.testing.assert_frame_equal(truoc, ban_sao)


# ================================TEST LAM SACH HAI LAN GIONG NHAU=======================
def test_lam_sach_chay_hai_lan_giong_nhau():
    """Kiểm tra ket qua lam sach 2 lan co giong nhau khong"""
    truoc = _bang_loi()
    pd.testing.assert_frame_equal(lam_sach(truoc), lam_sach(truoc))
