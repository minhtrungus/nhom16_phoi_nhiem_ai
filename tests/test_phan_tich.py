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


# =============================

def test_tong_hop_tinh_tay():
    pass
