"""Kiểm thử làm sạch dữ liệu."""

import pytest


"""Kiểm thử làm sạch dữ liệu."""

import pandas as pd
import pytest

from phoi_nhiem_ai.lam_sach import lam_sach
from phoi_nhiem_ai.lop_co_so import BangRongError, LoiDuLieu, ThieuCotError

MAU_BANG_NOI = "tests/du_lieu_mau/bang_da_noi.csv"


def _bang_loi() -> pd.DataFrame:
    """Bang 8 dong co du khuyet tat"""
    return pd.DataFrame({
        "ref_area": ["Viet Nam", " Viet Nam", "Viet Nam", "Viet Nam", "Viet Nam", "Viet Nam", "Lao", "Lao"],
        "source": ["LFS"] * 8,
        "sex": ["Total", "Total", "Female", "Male", "Male", "Total", "Total", "Total"],
        "isco2": ["25", "25", "61", "61", "25", "61", "25", 1],
        "time": [2022, 2022, 2022, 2022, 2025, 2025, 2025, 2025],
        "obs_value": ["100", 100.0, 48, "abc", None, -5, 60, "10"],
        "diem_phoi_nhiem_isco2": [0.8, 0.8, 0.2, 0.2, 0.8, 0.2, None, None],
        "ma_vung": ["EAS"] * 8,
        "ma_thu_nhap": ["LMC"] * 6 + [None, None],
    })

def test_lam_sach_bang_rong():
    """ Kiểm tra tệp rỗng được chuẩn thành BangRongError"""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())

def test_lam_sach_thieu_cot_bat_buoc(tmp_path):
    bang = _bang_loi().drop(columns = ["obs_value"])
    with pytest.raises(ThieuCotError, match = "obs_value"):
        lam_sach(bang)

def test_lam_sach_cot_toan_gia_tri_thieu():
    """ Kiểm tra tệp có cột thiếu giá trị """
    bang = _bang_loi().assign(ma_thu_nhap = None)
    with pytest.raises(LoiDuLieu, match = "ma_thu_nhap"):
        lam_sach(bang)

def test_lam_sach_sua_kieu():
    """ Kiểm tra tệp có cột chứa giá trị sai kiểu """
    sau = lam_sach(_bang_loi())
    assert sau["obs_value"].dtype == "float64"
    assert "01" in set(sau["isco2"])