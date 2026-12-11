"""Kiểm thử phân tích dữ liệu."""

import pytest, math
import pandas as pd
from phoi_nhiem_ai.phan_tich import PhanTichPhoiNhiem

class CauHinhGia:
    """Lop gia lap CauHinhDuAn chi chua thuoc tinh du_lieu de test."""

    def __init__(self, du_lieu: dict):
        self.du_lieu = du_lieu


# =========================== TEST diem_co_trong_so ============================

def test_diem_co_trong_so_thuong():
    '''Kiem tra truong hop khong co loi'''     
    viec_lam = pd.Series([100.0, 200.0])
    diem = pd.Series([0.8, 0.2])
    ket_qua = PhanTichPhoiNhiem.diem_co_trong_so(viec_lam, diem)
    assert ket_qua == pytest.approx(0.4)

def test_diem_co_trong_so_tong_bang_khong():
    """Kiểm tra trường hợp tổng việc làm bằng 0 phải trả về NaN."""
    viec_lam = pd.Series([0.0, 0.0])
    diem = pd.Series([0.5, 0.8])
    ket_qua = PhanTichPhoiNhiem.diem_co_trong_so(viec_lam, diem)
    assert math.isnan(ket_qua)

def test_diem_co_trong_so_lech_index():
    """Kiểm tra trường hợp lệch index phải ném ra lỗi ValueError."""
    viec_lam = pd.Series([100.0, 200.0], index=["A", "B"])
    diem = pd.Series([0.3, 0.7], index=["A", "C"])

    with pytest.raises(ValueError):
        PhanTichPhoiNhiem.diem_co_trong_so(viec_lam, diem)


# ============================= TEST tap_can_bang =======================

def test_tap_can_bang_chi_giu_nuoc_du_hai_moc_nam():
    """Chi giu quoc gia co mat o ca 2022 va 2025, loai nuoc thieu 1 trong 2 nam."""
    df = pd.DataFrame({
        "ref_area": ["VNM", "VNM", "VNM", "USA", "JPN"],
        "time": [2022, 2023, 2025, 2022, 2025],
        "obs_value": [100.0, 110.0, 120.0, 200.0, 150.0],
    })
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})

    ket_qua = PhanTichPhoiNhiem.tap_can_bang(df, cau_hinh=cau_hinh)

    assert set(ket_qua["ref_area"]) == {"VNM"}
    assert len(ket_qua) == 3


def test_tap_can_bang_khong_co_nuoc_chung():
    """Neu hai moc nam khong co nuoc nao trung nhau, tra ve bang rong giu nguyen cot."""
    df = pd.DataFrame({
        "ref_area": ["VNM", "USA"],
        "time": [2022, 2025],
        "obs_value": [100.0, 200.0],
    })
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})

    ket_qua = PhanTichPhoiNhiem.tap_can_bang(df, cau_hinh=cau_hinh)

    assert ket_qua.empty
    assert list(ket_qua.columns) == ["ref_area", "time", "obs_value"]


# ============================== TEST thay_doi_theo_nuoc (va ham con)

# ---------------------------------------------------------------------------
# 1. Nhom test cho lay_nam_dau_cuoi
# ---------------------------------------------------------------------------


def test_lay_nam_tu_dong_tu_df_khi_khong_co_cau_hinh():
    """Khi cau_hinh=None, tu dong lay (min, max) cua cot 'time' voi kieu int."""
    df = pd.DataFrame({"time": [2024, 2022, 2025, 2023]})

    nam_dau, nam_cuoi = PhanTichPhoiNhiem.lay_nam_dau_cuoi(df, cau_hinh=None)

    assert (nam_dau, nam_cuoi) == (2022, 2025)
    assert isinstance(nam_dau, int)
    assert isinstance(nam_cuoi, int)

def test_lay_nam_bao_loi_khi_df_rong():
    """Truyen DataFrame rong phai nem ra ValueError."""
    df_rong = pd.DataFrame(columns=["time"])

    with pytest.raises(ValueError, match="df bi rong"):
        PhanTichPhoiNhiem.lay_nam_dau_cuoi(df_rong, cau_hinh=None)

# ---------------------------------------------------------------------------
# 2. Nhom test cho thay_doi_theo_nuoc
# ---------------------------------------------------------------------------

def test_thay_doi_theo_nuoc_tich_hop_toan_luong():
    """Kiem tra toan luong: chon nguon lon nhat -> loc can bang -> loc SEX_T -> tinh hieu."""
    df = pd.DataFrame([
        # --- VNM nam 2022 ---
        # Nguon nho (tong = 100) -> bi loai
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2022,
         "source": "SRC_NHO", "sex": "SEX_T", "obs_value": 100.0, "diem_phoi_nhiem_isco2": 0.9},
        # Nguon lon (tong SEX_T = 200 + 300 = 500) -> duoc chon
        # Diem 2022 = (200*0.5 + 300*0.1) / 500 = 130 / 500 = 0.26
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2022,
         "source": "SRC_LON", "sex": "SEX_T", "obs_value": 200.0, "diem_phoi_nhiem_isco2": 0.5},
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2022,
         "source": "SRC_LON", "sex": "SEX_T", "obs_value": 300.0, "diem_phoi_nhiem_isco2": 0.1},
        # Dong gioi tinh SEX_M trong nguon lon -> phai bi bo qua khi tinh diem
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2022,
         "source": "SRC_LON", "sex": "SEX_M", "obs_value": 500.0, "diem_phoi_nhiem_isco2": 0.9},

        # --- VNM nam 2025 ---
        # Diem 2025 = (400*0.5 + 100*0.1) / 500 = 210 / 500 = 0.42
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2025,
         "source": "SRC_LON", "sex": "SEX_T", "obs_value": 400.0, "diem_phoi_nhiem_isco2": 0.5},
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2025,
         "source": "SRC_LON", "sex": "SEX_T", "obs_value": 100.0, "diem_phoi_nhiem_isco2": 0.1},

        # --- USA chi co nam 2022 (thieu 2025) -> bi loai boi tap_can_bang ---
        {"ref_area": "USA", "ma_vung": "NAC", "ma_thu_nhap": "HIC", "time": 2022,
         "source": "CPS", "sex": "SEX_T", "obs_value": 1000.0, "diem_phoi_nhiem_isco2": 0.6},
    ])
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})

    pt = PhanTichPhoiNhiem(df, cau_hinh=cau_hinh)
    ket_qua = pt.thay_doi_theo_nuoc()

    cot_chuan = ["ref_area", "ma_vung", "ma_thu_nhap", "diem_2022", "diem_2025", "thay_doi"]
    assert list(ket_qua.columns) == cot_chuan
    assert len(ket_qua) == 1

    dong = ket_qua.iloc[0]
    assert dong["ref_area"] == "VNM"
    assert dong["ma_vung"] == "EAS"
    assert dong["ma_thu_nhap"] == "LMC"
    assert dong["diem_2022"] == pytest.approx(0.26)
    assert dong["diem_2025"] == pytest.approx(0.42)
    assert dong["thay_doi"] == pytest.approx(0.16)


def test_thay_doi_theo_nuoc_tra_ve_bang_rong_chuan_cot():
    """Khi khong co nuoc nao du 2 moc nam, tra ve bang 0 dong voi du 6 cot chuan."""
    df = pd.DataFrame([
        {"ref_area": "VNM", "ma_vung": "EAS", "ma_thu_nhap": "LMC", "time": 2022,
         "source": "LFS", "sex": "SEX_T", "obs_value": 100.0, "diem_phoi_nhiem_isco2": 0.3},
        {"ref_area": "USA", "ma_vung": "NAC", "ma_thu_nhap": "HIC", "time": 2025,
         "source": "CPS", "sex": "SEX_T", "obs_value": 200.0, "diem_phoi_nhiem_isco2": 0.5},
    ])
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})

    pt = PhanTichPhoiNhiem(df, cau_hinh=cau_hinh)
    ket_qua = pt.thay_doi_theo_nuoc()

    cot_chuan = ["ref_area", "ma_vung", "ma_thu_nhap", "diem_2022", "diem_2025", "thay_doi"]
    assert ket_qua.empty
    assert list(ket_qua.columns) == cot_chuan










def test_tong_hop_tinh_tay():
    pass
