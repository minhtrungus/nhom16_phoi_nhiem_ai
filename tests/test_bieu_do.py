"""Kiểm thử biểu đồ."""

from pathlib import Path

import pandas as pd
import pytest

from phoi_nhiem_ai.bieu_do import ve_bieu_do
from phoi_nhiem_ai.lop_co_so import LoiBieuDo


def _bang_du_lieu_du() -> pd.DataFrame:
    """Tạo bảng đủ nghề, giới, năm và nhóm thu nhập cho mọi biểu đồ."""
    cac_dong = []
    nghe = [
        ("11", "Managers", 0.2),
        ("25", "Analysts", 0.4),
        ("41", "Office clerks", 0.6),
        ("61", "Farm workers", 0.8),
    ]
    for ref_area, ma_thu_nhap in [("VNM", "LMC"), ("USA", "HIC")]:
        for nam in [2022, 2025]:
            for sex in ["SEX_T", "SEX_M", "SEX_F"]:
                for isco2, title, diem in nghe:
                    obs = 100.0 + (10.0 if nam == 2025 else 0.0)
                    if sex == "SEX_F":
                        obs += 5.0
                    elif sex == "SEX_M":
                        obs += 3.0
                    cac_dong.append(
                        {
                            "ref_area": ref_area,
                            "source": "SURVEY_A",
                            "sex": sex,
                            "isco2": isco2,
                            "Title": title,
                            "time": nam,
                            "obs_value": obs,
                            "diem_phoi_nhiem_isco2": diem,
                            "ma_vung": "EAS",
                            "ma_thu_nhap": ma_thu_nhap,
                        }
                    )
    return pd.DataFrame(cac_dong)


def test_ve_bieu_do_tao_png(tmp_path):
    """Kiểm tra ve_bieu_do tạo các tệp PNG trong thư mục đầu ra."""
    duong_dan = ve_bieu_do(_bang_du_lieu_du(), tmp_path)

    assert len(duong_dan) >= 4
    assert len(set(duong_dan)) == len(duong_dan)
    for path in duong_dan:
        assert isinstance(path, Path)
        assert path.suffix == ".png"
        assert path.is_file()
        assert path.stat().st_size > 0
        assert path.resolve().parent == tmp_path.resolve()


def test_ve_bieu_do_bang_rong(tmp_path):
    """Kiểm tra bảng rỗng bị từ chối."""
    with pytest.raises(LoiBieuDo):
        ve_bieu_do(pd.DataFrame(), tmp_path)