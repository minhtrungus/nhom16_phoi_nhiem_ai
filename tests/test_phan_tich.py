"""Kiểm thử phân tích dữ liệu."""

import pytest, math
from pathlib import Path
import pandas as pd
import numpy as np
from phoi_nhiem_ai.phan_tich import PhanTichPhoiNhiem, tong_hop, tra_loi_cau_hoi
from phoi_nhiem_ai.lop_co_so import ThieuCotError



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



# ===================================== TEST top_nghe =======================================\

def test_tong_hop_theo_nghe_xu_ly_nan_va_tong_bang_khong():
    """Loai bo dong NaN truoc khi gom nhom va khong chia cho 0 khi tong phoi nhiem = 0."""
    df = pd.DataFrame([
        # Dong hop le nhung diem = 0 -> tong phoi nhiem bang 0
        {"isco2": "61", "obs_value": 500.0, "diem_phoi_nhiem_isco2": 0.0},
        # Cac dong bi NaN -> phai bi loai bo
        {"isco2": "41", "obs_value": np.nan, "diem_phoi_nhiem_isco2": 0.7},
        {"isco2": "25", "obs_value": 200.0, "diem_phoi_nhiem_isco2": np.nan},
    ])

    ket_qua = PhanTichPhoiNhiem.tong_hop_theo_nghe(df)

    assert len(ket_qua) == 1
    assert ket_qua.iloc[0]["isco2"] == "61"
    assert ket_qua.iloc[0]["tong_viec_lam"] == pytest.approx(500.0)
    assert ket_qua.iloc[0]["ty_le_dong_gop"] == pytest.approx(0.0)

    # Truong hop toan bo du lieu bi NaN -> tra ve bang rong dung cot chuan
    df_toan_nan = df.iloc[1:]
    ket_qua_rong = PhanTichPhoiNhiem.tong_hop_theo_nghe(df_toan_nan)
    assert ket_qua_rong.empty
    assert list(ket_qua_rong.columns) == [
        "isco2",
        "diem_phoi_nhiem_isco2",
        "tong_viec_lam",
        "ty_le_dong_gop",
    ]


def test_top_nghe_khac_thu_hang_ky_thuat_va_dong_gop():
    """Kiem tra hai bang tra ve xep hang doc lap giua diem ky thuat va ty le dong gop."""
    df = pd.DataFrame([
        # Moc 2022 de VNM du dieu kien tap can bang
        {"ref_area": "VNM", "time": 2022, "source": "LFS", "sex": "SEX_T",
         "isco2": "41", "obs_value": 10.0, "diem_phoi_nhiem_isco2": 0.8},
        # Moc 2025:
        # - Nghe 41: diem cao (0.8), it lao dong (10) -> tich = 8
        # - Nghe 25: diem trung binh (0.5), it lao dong (20) -> tich = 10
        # - Nghe 52: diem thap hon (0.3), rat dong lao dong (1000) -> tich = 300
        # Tong tich = 318
        {"ref_area": "VNM", "time": 2025, "source": "LFS", "sex": "SEX_T",
         "isco2": "41", "obs_value": 10.0, "diem_phoi_nhiem_isco2": 0.8},
        {"ref_area": "VNM", "time": 2025, "source": "LFS", "sex": "SEX_T",
         "isco2": "25", "obs_value": 20.0, "diem_phoi_nhiem_isco2": 0.5},
        {"ref_area": "VNM", "time": 2025, "source": "LFS", "sex": "SEX_T",
         "isco2": "52", "obs_value": 1000.0, "diem_phoi_nhiem_isco2": 0.3},
    ])
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})

    pt = PhanTichPhoiNhiem(df, cau_hinh=cau_hinh)
    top_ky_thuat, top_dong_gop = pt.top_nghe(nam=2025, top_n=2)

    # Top ky thuat xep theo diem: 41 (0.8) -> 25 (0.5)
    assert list(top_ky_thuat["isco2"]) == ["41", "25"]
    assert list(top_ky_thuat["diem_phoi_nhiem_isco2"]) == pytest.approx([0.8, 0.5])

    # Top dong gop xep theo ty le: 52 (300/318) -> 25 (10/318)
    assert list(top_dong_gop["isco2"]) == ["52", "25"]
    assert list(top_dong_gop["ty_le_dong_gop"]) == pytest.approx(
        [300.0 / 318.0, 10.0 / 318.0]
    )


def test_top_nghe_bao_loi_sai_nam_hoac_top_n():
    """Truyen nam khong co trong tap can bang hoac top_n <= 0 phai nem ValueError."""
    df = pd.DataFrame([
        {"ref_area": "VNM", "time": 2022, "source": "LFS", "sex": "SEX_T",
         "isco2": "41", "obs_value": 100.0, "diem_phoi_nhiem_isco2": 0.6},
        {"ref_area": "VNM", "time": 2025, "source": "LFS", "sex": "SEX_T",
         "isco2": "41", "obs_value": 120.0, "diem_phoi_nhiem_isco2": 0.6},
    ])
    cau_hinh = CauHinhGia({"phan_tich": {"nam_dau": 2022, "nam_cuoi": 2025}})
    pt = PhanTichPhoiNhiem(df, cau_hinh=cau_hinh)

    with pytest.raises(ValueError, match="khong ton tai"):
        pt.top_nghe(nam=2099, top_n=5)

    with pytest.raises(ValueError, match="top_n"):
        pt.top_nghe(nam=2025, top_n=0)

    with pytest.raises(ValueError, match="top_n"):
        pt.top_nghe(nam=2025, top_n=-3)



# ==================================== TEST tong_hop ===============================


def test_tong_hop_tinh_dung_thong_ke_mo_ta():
    """Gom nhom theo danh sach cot va tinh dung 7 chi so thong ke mo ta."""
    df = pd.DataFrame([
        {"ma_vung": "EAS", "sex": "SEX_T", "diem_phoi_nhiem_isco2": 0.2},
        {"ma_vung": "EAS", "sex": "SEX_T", "diem_phoi_nhiem_isco2": 0.4},
        {"ma_vung": "EAS", "sex": "SEX_T", "diem_phoi_nhiem_isco2": 0.6},
        {"ma_vung": "NAC", "sex": "SEX_T", "diem_phoi_nhiem_isco2": 0.5},
    ])

    ket_qua = tong_hop(df, theo=["ma_vung", "sex"])

    cot_chuan = [
        "ma_vung",
        "sex",
        "so_quan_sat",
        "tong",
        "trung_binh",
        "do_lech_chuan",
        "nho_nhat",
        "lon_nhat",
    ]
    assert list(ket_qua.columns) == cot_chuan
    assert len(ket_qua) == 2

    # Nhom EAS - SEX_T (3 quan sat: 0.2, 0.4, 0.6)
    dong_eas = ket_qua[ket_qua["ma_vung"] == "EAS"].iloc[0]
    assert dong_eas["so_quan_sat"] == 3
    assert dong_eas["tong"] == pytest.approx(1.2)
    assert dong_eas["trung_binh"] == pytest.approx(0.4)
    assert dong_eas["do_lech_chuan"] == pytest.approx(0.2)
    assert dong_eas["nho_nhat"] == pytest.approx(0.2)
    assert dong_eas["lon_nhat"] == pytest.approx(0.6)

    # Nhom NAC - SEX_T (1 quan sat -> do_lech_chuan la NaN)
    dong_nac = ket_qua[ket_qua["ma_vung"] == "NAC"].iloc[0]
    assert dong_nac["so_quan_sat"] == 1
    assert dong_nac["tong"] == pytest.approx(0.5)
    assert dong_nac["trung_binh"] == pytest.approx(0.5)
    assert pd.isna(dong_nac["do_lech_chuan"])
    assert dong_nac["nho_nhat"] == pytest.approx(0.5)
    assert dong_nac["lon_nhat"] == pytest.approx(0.5)


def test_tong_hop_nem_thieu_cot_error():
    """Truyen cot khong ton tai trong 'theo' hoac 'cot_gia_tri' phai nem ThieuCotError."""
    df = pd.DataFrame({
        "ma_vung": ["EAS", "NAC"],
        "diem_phoi_nhiem_isco2": [0.3, 0.5],
    })

    # Thieu cot trong tham so 'theo' (dang str va list)
    with pytest.raises(ThieuCotError):
        tong_hop(df, theo="cot_khong_ton_tai")

    with pytest.raises(ThieuCotError):
        tong_hop(df, theo=["ma_vung", "ma_thu_nhap"])

    # Thieu cot gia tri muc tieu
    with pytest.raises(ThieuCotError):
        tong_hop(df, theo="ma_vung", cot_gia_tri="obs_value")


def test_tong_hop_bao_loi_khi_theo_rong():
    """Truyen danh sach 'theo' rong phai nem ValueError."""
    df = pd.DataFrame({
        "ma_vung": ["EAS"],
        "diem_phoi_nhiem_isco2": [0.3],
    })

    with pytest.raises(ValueError, match="theo"):
        tong_hop(df, theo=[])


def test_tong_hop_df_rong_tra_ve_bang_rong_chuan_cot():
    """Khi df rong nhung du cot hop le, tra ve DataFrame 0 dong dung cot chuan."""
    df_rong = pd.DataFrame(columns=["ma_vung", "thay_doi"])

    ket_qua = tong_hop(df_rong, theo="ma_vung", cot_gia_tri="thay_doi")

    assert ket_qua.empty
    assert list(ket_qua.columns) == [
        "ma_vung",
        "so_quan_sat",
        "tong",
        "trung_binh",
        "do_lech_chuan",
        "nho_nhat",
        "lon_nhat",
    ]


# ====================================== TEST tra_loi_cau_hoi ==================================-

@pytest.fixture(scope="module")
def df_mau() -> pd.DataFrame:
    """Doc du lieu mau tu thu muc du_lieu_mau/bang_da_noi.csv."""
    goc = Path(__file__).resolve()
    duong_dan = goc / "du_lieu_mau" / "bang_da_noi.csv"
    if not duong_dan.exists():
        duong_dan = Path(__file__).resolve().parent / "du_lieu_mau" / "bang_da_noi.csv"
    return pd.read_csv(duong_dan)


def test_tra_loi_cau_hoi_tinh_dung(df_mau: pd.DataFrame):
    """Doi chieu ket qua tra_loi_cau_hoi voi cac phuong thuc phan tich tren bang_da_noi.csv."""
    kq = tra_loi_cau_hoi(df_mau)
    pt = PhanTichPhoiNhiem(df_mau)

    df_nuoc = pt.thay_doi_theo_nuoc()
    df_gioi = pt.chenh_lech_gioi()
    df_gioi_cuoi = df_gioi[df_gioi["time"] == df_gioi["time"].max()]
    df_thu_nhap = pt.theo_nhom_thu_nhap()
    top_kt, top_dg = pt.top_nghe(top_n=1)

    assert kq["so_nuoc"] == len(df_nuoc)
    assert kq["thay_doi_tb"] == pytest.approx(round(float(df_nuoc["thay_doi"].mean()), 4))
    assert kq["chenh_lech_gioi_tb"] == pytest.approx(
        round(float(df_gioi_cuoi["chenh_lech"].mean()), 4)
    )
    assert kq["nhom_thu_nhap_tang_manh"] == str(df_thu_nhap.iloc[0]["ma_thu_nhap"])
    assert kq["muc_tang_nhom_thu_nhap"] == pytest.approx(
        round(float(df_thu_nhap.iloc[0]["thay_doi_tb"]), 4)
    )
    assert kq["nghe_diem_cao_nhat"] == str(top_kt.iloc[0]["isco2"])
    assert kq["nghe_dong_gop_lon_nhat"] == str(top_dg.iloc[0]["isco2"])


def test_tra_loi_cau_hoi_kieu_du_lieu(df_mau: pd.DataFrame):
    """Tra ve dict co tu 3 khoa tro len, moi gia tri la kieu nguyen thuy Python."""
    kq = tra_loi_cau_hoi(df_mau)

    assert isinstance(kq, dict)
    assert len(kq) >= 3
    for gia_tri in kq.values():
        assert type(gia_tri) in (int, float, str)




