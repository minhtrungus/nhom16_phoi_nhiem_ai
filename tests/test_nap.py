"""Kiểm thử nạp dữ liệu ILOSTAT từ tệp mẫu."""

import logging

import pandas as pd
import pytest

from phoi_nhiem_ai.lop_co_so import BangRongError, LoiDuLieu, ThieuCotError
from phoi_nhiem_ai.nap import NguonILOSTAT

MAU_ILOSTAT = "tests/du_lieu_mau/ilostat_mau.csv"


def test_nguon_ilostat_thuong(caplog):
    caplog.set_level(logging.INFO)
    ket_qua = NguonILOSTAT(MAU_ILOSTAT).nap()
    assert ket_qua.columns.tolist() == ["ref_area", "source", "sex", "isco2", "time", "obs_value"]
    assert len(ket_qua) == 5
    assert set(ket_qua["isco2"]) == {"25", "61"}
    assert ket_qua["time"].between(2022, 2025).all()
    assert any("2 dòng" in r.getMessage() for r in caplog.records)


def test_nguon_ilostat_thieu_cot(tmp_path):
    tep = tmp_path / "thieu_cot.csv"
    pd.read_csv(MAU_ILOSTAT).drop(columns=["obs_value"]).to_csv(tep, index=False)
    with pytest.raises(ThieuCotError, match="obs_value"):
        NguonILOSTAT(tep).nap()


def test_nguon_ilostat_khong_con_dong(tmp_path):
    tep = tmp_path / "ngoai_khoang_nam.csv"
    df = pd.read_csv(MAU_ILOSTAT)
    df[df["time"] == 2020].to_csv(tep, index=False)
    with pytest.raises(BangRongError):
        NguonILOSTAT(tep).nap()


def test_nguon_ilostat_thieu_tep(tmp_path):
    with pytest.raises(LoiDuLieu, match="khong_ton_tai.csv"):
        NguonILOSTAT(tmp_path / "khong_ton_tai.csv").nap()