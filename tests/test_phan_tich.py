"""Kiểm thử phân tích dữ liệu."""

import pytest, math
import pandas as pd
from phoi_nhiem_ai.phan_tich import PhanTichPhoiNhiem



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

def test_tap_can_bang_tu_dong_lay_nam():
    """Khi khong truyen cau_hinh, tu lay nam nho nhat (2022) va lon nhat (2025)."""
    df = pd.DataFrame({
        "ref_area": ["VNM", "VNM", "USA", "JPN"],
        "time": [2022, 2025, 2022, 2025],
        "obs_value": [100.0, 120.0, 200.0, 150.0],
    })

    ket_qua = PhanTichPhoiNhiem(df).tap_can_bang()

    # Chi VNM co du ca 2022 va 2025; USA thieu 2025, JPN thieu 2022 nen bi loai
    assert set(ket_qua["ref_area"]) == {"VNM"}
    assert len(ket_qua) == 2

def test_tap_can_bang_khong_co_nuoc_chung():
    """Neu 2022 va 2025 khong co nuoc nao trung nhau, tra ve bang rong giu nguyen cot."""
    df = pd.DataFrame({
        "ref_area": ["VNM", "USA"],
        "time": [2022, 2025],
        "obs_value": [100.0, 200.0],
    })

    ket_qua = PhanTichPhoiNhiem(df).tap_can_bang()

    assert ket_qua.empty
    assert list(ket_qua.columns) == ["ref_area", "time", "obs_value"]

def test_tong_hop_tinh_tay():
    pass
