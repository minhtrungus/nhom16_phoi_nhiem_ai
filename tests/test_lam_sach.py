"""Kiểm thử lớp BoNoiDuLieu."""

import json

import pandas as pd
import pytest

from phoi_nhiem_ai.lam_sach import BoNoiDuLieu
from phoi_nhiem_ai.nap import NguonILOSTAT, NguonDiemPhoiNhiem, NguonWorldBank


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
            {"ISCO_08": "2511", "mean_score_2025": 0.8},
            {"ISCO_08": "6111", "mean_score_2025": 0.2},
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
                        "id": "VN",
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
        "time",
        "obs_value",
        "diem_phoi_nhiem_isco2",
        "ma_vung",
        "ma_thu_nhap",
    ]
    assert set(df["ref_area"]) == {"Viet Nam"}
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
    assert set(df["ref_area"]) == {"Viet Nam"}
    assert df["ma_vung"].isna().all()


def test_bang_doi_soat(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)
    bd = BoNoiDuLieu(ilostat, diem, wb).bang_doi_soat
    assert list(bd["nguon"]) == ["ILOSTAT", "DiemPhoiNhiem", "WorldBank"]
    assert list(bd["so_dong"]) == [2, 2, 1]
    assert list(bd["so_cot"]) == [6, 2, 4]


def test_noi_khong_khop_ma_nghe(tmp_path):
    ilostat, diem, wb = _tao_nguon(tmp_path)

    df_diem = pd.DataFrame(
        [
            {"ISCO_08": "9911", "mean_score_2025": 0.5},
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
