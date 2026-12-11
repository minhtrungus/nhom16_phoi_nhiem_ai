"""Kiểm thử lớp DieuPhoi."""

import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

from chay import DieuPhoi, main
from phoi_nhiem_ai.cau_hinh import CauHinhDuAn, LoiCauHinh


THU_MUC_GOC = Path(__file__).resolve().parents[1]
THU_MUC_MAU = THU_MUC_GOC / "tests" / "du_lieu_mau"


@pytest.fixture
def cau_hinh_tam(tmp_path) -> CauHinhDuAn:
    """Tạo cấu hình tạm sử dụng các tệp dữ liệu mẫu."""

    tep_cau_hinh = THU_MUC_GOC / "cau_hinh.yaml"
    with tep_cau_hinh.open(encoding="utf-8") as tep:
        du_lieu = yaml.safe_load(tep)

    du_lieu["duong_dan"].update(
        {
            "ilostat": str(THU_MUC_MAU / "ilostat_mau.csv"),
            "diem_phoi_nhiem": str(THU_MUC_MAU / "diem_mau.xlsx"),
            "quoc_gia": str(THU_MUC_MAU / "world_bank_mau.json"),
            "du_lieu_noi": "data/interim/bang_noi.csv",
            "du_lieu_sach": "data/processed/bang_sach.csv",
            "thu_muc_ket_qua": "ket_qua",
            "tep_nhat_ky": "ket_qua/nhat_ky.log",
        }
    )
    return CauHinhDuAn(du_lieu, tmp_path)


def test_chay_nap_ghi_bang_noi(cau_hinh_tam, capsys):
    """Kiểm tra giai đoạn nạp tạo bảng nối."""

    DieuPhoi(cau_hinh_tam).chay("nap")

    tep_ra = cau_hinh_tam.duong_dan("data/interim/bang_noi.csv")
    assert tep_ra.is_file()

    bang_noi = pd.read_csv(tep_ra, dtype={"isco2": str})
    assert not bang_noi.empty
    assert capsys.readouterr().out == "[xong] nap\n"


def test_chay_lam_sach_ghi_bang_sach(cau_hinh_tam, capsys):
    """Kiểm tra giai đoạn làm sạch tạo bảng processed."""

    cau_hinh_tam.du_lieu["duong_dan"]["du_lieu_noi"] = str(THU_MUC_MAU / "bang_da_noi.csv")
    DieuPhoi(cau_hinh_tam).chay("lam-sach")

    tep_ra = cau_hinh_tam.duong_dan("data/processed/bang_sach.csv")
    assert tep_ra.is_file()

    bang_sach = pd.read_csv(tep_ra, dtype={"isco2": str})
    assert len(bang_sach) == 12
    assert capsys.readouterr().out == "[xong] lam-sach\n"


def test_chay_giai_doan_khong_hop_le(cau_hinh_tam):
    """Kiểm tra từ chối tên giai đoạn không hợp lệ."""

    with pytest.raises(LoiCauHinh, match="không hợp lệ"):
        DieuPhoi(cau_hinh_tam).chay("giai-doan-la")


def test_ghi_tom_tat_utf8(cau_hinh_tam):
    """Kiểm tra tệp tóm tắt giữ được tiếng Việt."""

    ket_qua = {
        "ket_qua": {
            "cau_1": "Chênh lệch nam và nữ",
            "cau_2": 1.5,
            "cau_3": 2.5,
        }
    }
    tep_ra = DieuPhoi(cau_hinh_tam).ghi_tom_tat(ket_qua)

    assert tep_ra.is_file()

    noi_dung = tep_ra.read_text(encoding="utf-8")
    assert '"ket_qua"' in noi_dung
    assert "Chênh lệch nam và nữ" in noi_dung


def test_main_thieu_cau_hinh_khong_traceback(tmp_path, monkeypatch, capsys):
    """Kiểm tra main trả mã 1 và không làm tràn traceback."""

    tep_khong_co = tmp_path / "khong_co.yaml"
    tham_so = [
        "chay.py",
        "--giai-doan",
        "nap",
        "--cau-hinh",
        str(tep_khong_co),
    ]
    monkeypatch.setattr(sys, "argv", tham_so)

    ma_thoat = main()
    thong_bao = capsys.readouterr().err

    assert ma_thoat == 1
    assert str(tep_khong_co) in thong_bao
    assert "Traceback" not in thong_bao
