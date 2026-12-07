"""Kiểm thử nạp dữ liệu ILOSTAT từ tệp mẫu."""

import logging

import pandas as pd
import pytest

from phoi_nhiem_ai.lop_co_so import NguonDuLieu, BangRongError, LoiDuLieu, ThieuCotError
from phoi_nhiem_ai.nap import (
    NguonILOSTAT,
    NguonDiemPhoiNhiem,
    NguonWorldBank,
    nap_du_lieu,
)

MAU_ILOSTAT = "tests/du_lieu_mau/ilostat_mau.csv"
MAU_DIEM = "tests/du_lieu_mau/diem_mau.xlsx"


# ==================TEST ILOSTAT==============================
def test_nguon_ilostat_thuong(caplog):
    caplog.set_level(logging.INFO)
    ket_qua = NguonILOSTAT(MAU_ILOSTAT).nap()
    assert ket_qua.columns.tolist() == [
        "ref_area",
        "source",
        "sex",
        "isco2",
        "time",
        "obs_value",
    ]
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


# ==================TEST DIEM_PHOI_NHIEM=========================
def test_nap_diem_gop_theo_nghe():
    """Kiểm tra gộp theo nghề 4 chữ số trước khi gộp ISCO-2."""
    ket_qua = NguonDiemPhoiNhiem(MAU_DIEM).nap()
    diem = ket_qua.set_index("isco2")["diem_phoi_nhiem_isco2"]

    assert diem["25"] == pytest.approx(0.8)
    assert diem["61"] == pytest.approx(0.2)
    assert len(nap_du_lieu(MAU_DIEM)) == 3


def test_nap_diem_giu_so_khong_dau():
    """Kiểm tra mã ISCO-2 vẫn giữ số 0 ở đầu."""
    ket_qua = NguonDiemPhoiNhiem(MAU_DIEM).nap()
    diem = ket_qua.set_index("isco2")["diem_phoi_nhiem_isco2"]

    assert set(ket_qua["isco2"]) == {"01", "25", "61"}
    assert diem["01"] == pytest.approx(0.5)


def test_nap_diem_tep_hong(tmp_path):
    """Kiểm tra xử lý khi tệp đầu vào không phải Excel hợp lệ."""
    tep_hong = tmp_path / "hong.xlsx"
    tep_hong.write_text("day la tep hong", encoding="utf-8")

    with pytest.raises(LoiDuLieu, match="hong.xlsx"):
        NguonDiemPhoiNhiem(tep_hong).nap()


# ========================TEST WORLD BANK=========================
def test_nap_world_bank():
    """Kiểm tra nạp dữ liệu World Bank từ tệp JSON."""
    tep = "tests/du_lieu_mau/world_bank_mau.json"
    ket_qua = nap_du_lieu(tep)

    assert set(ket_qua.columns) == {
        "ref_area",
        "name",
        "ma_vung",
        "ma_thu_nhap",
    }
    assert len(ket_qua) == 2
    assert set(ket_qua["ref_area"]) == {"ID1", "ID2"}
    assert set(ket_qua["name"]) == {"Country 1", "Country 2"}
    assert set(ket_qua["ma_vung"]) == {"R1", "R2"}
    assert set(ket_qua["ma_thu_nhap"]) == {"IL1", "IL2"}


def test_nap_world_bank_tep_hong(tmp_path):
    """Kiểm tra xử lý khi tệp đầu vào không phải JSON hợp lệ."""
    tep_hong = tmp_path / "hong.json"
    tep_hong.write_text("day la tep hong", encoding="utf-8")

    with pytest.raises(LoiDuLieu, match="hong.json"):
        NguonWorldBank(tep_hong).nap()


def test_nap_world_bank_tep_rong(tmp_path):
    """Kiểm tra xử lý khi tệp đầu vào JSON rỗng."""
    tep_rong = tmp_path / "rong.json"
    tep_rong.write_text("[]", encoding="utf-8")

    with pytest.raises(BangRongError, match="rong.json"):
        NguonWorldBank(tep_rong).nap()


def test_nap_world_bank_tep_khong_ton_tai(tmp_path):
    """Kiểm tra xử lý khi tệp đầu vào JSON không tồn tại."""
    tep_khong_ton_tai = tmp_path / "khong_ton_tai.json"

    with pytest.raises(LoiDuLieu, match="khong_ton_tai.json"):
        NguonWorldBank(tep_khong_ton_tai).nap()


# =======================TEST NAP_DU_LIEU==========================
def test_nap_du_lieu_ilostat_thuong():
    """Kiểm tra đuôi .csv chọn đúng lớp NguonILOSTAT."""
    assert len(nap_du_lieu(MAU_ILOSTAT)) == 5


def test_nap_du_lieu_diem_thuong():
    """Kiểm tra đuôi .xlsx chọn đúng lớp NguonDiemPhoiNhiem."""
    assert len(nap_du_lieu(MAU_DIEM)) == 3


def test_nap_du_lieu_tep_rong(tmp_path):
    """Kiểm tra tệp CSV rỗng được chuyển thành BangRongError"""
    tep = tmp_path / "rong.csv"
    tep.touch()  # tạo tệp rỗng nếu chưa tồn tại

    with pytest.raises(BangRongError):
        nap_du_lieu(tep)


def test_nap_du_lieu_duoi_la(tmp_path):
    """Kiểm tra lỗi khi đuôi tệp không đọc được"""
    tep = tmp_path / "duoi_la.txt"

    with pytest.raises(LoiDuLieu, match="duoi tep"):
        nap_du_lieu(tep)


# =======================TEST NGUON_DU_LIEU===========================
def test_nguon_du_lieu_khong_tao_duoc_truc_tiep():
    """Kiểm tra không thể khởi tạo lớp trừu tượng."""
    with pytest.raises(TypeError):
        NguonDuLieu(MAU_ILOSTAT)


def test_nguon_repr_dung_duong_dan_tuong_doi():
    """Kiểm tra biểu diễn đối tượng sử dụng đường dẫn tương đối."""
    ket_qua = repr(NguonILOSTAT(MAU_ILOSTAT))

    assert ket_qua == f"NguonILOSTAT('{MAU_ILOSTAT}')"
