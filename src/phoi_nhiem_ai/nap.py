"""Nạp dữ liệu từ các tệp nguồn."""

import urllib.request
import logging
from pathlib import Path

import pandas as pd
import json

from .cau_hinh import CauHinhDuAn
from .lop_co_so import NguonDuLieu, LoiDuLieu, BangRongError


class BoTaiDuLieu:
    """Đảm bao file dữ liệu tồn tại trên máy"""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khởi tạo bộ tải dữ liệu

        Tham so:
            cau_hinh: Cấu hình dự án

        Tra ve:
            Khong có
        """
        self.cau_hinh = cau_hinh

    def lay_tep(self, khoa: str) -> Path:
        """Lấy tệp có sẵn hoặc tải tệp từ Google Drive

        Tham so:
            khoa: ten nguon du lieu trong cau hinh

        Tra ve:
            Đường dẫn tệp trên máy

        Ngoai le:
            LoiDuLieu: Neu khong tai duoc tep
        """
        du_lieu = self.cau_hinh.du_lieu

        duong_dan = self.cau_hinh.duong_dan(du_lieu["duong_dan"][khoa])

        if duong_dan.exists():
            return duong_dan

        try:
            id_drive = du_lieu["tai_du_lieu"]["tep"][khoa]["id_drive"]

            mau_url = du_lieu["tai_du_lieu"]["url_mau"]
            url = mau_url.format(id=id_drive)

            duong_dan.parent.mkdir(parents=True, exist_ok=True)
            noi_dung = urllib.request.urlopen(url).read()
            duong_dan.write_bytes(noi_dung)

        except (KeyError, TypeError) as loi:
            raise LoiDuLieu(f"Không có thông tin tải dữ liệu cho {khoa}") from loi

        return duong_dan


class NguonILOSTAT(NguonDuLieu):
    """Nguồn dữ liệu việc làm ILOSTAT."""

    def nap(self) -> pd.DataFrame:
        """Đọc .csv, lọc năm, tách mã nghề 2 số từ classif1
        Tham so:
            khong co
        Tra ve:
            DataFrame 6 cột ref_area, source, sex, isco2, time, obs_value
        
        Ngoai le:
            LoiDuLieu: khi khong thay tep.
            BangRongError: khi tep rong hoac khong con dong nao sau khi loc.
            ThieuCotError: khi thieu cot bat buoc.
        """
        cau_hinh = self.cau_hinh.du_lieu["lam_sach"]

        df = self._doc_csv()
        if df.empty:
            raise BangRongError(f"Bảng rỗng: {self.duong_dan.as_posix()!r}")

        self.kiem_tra_cot(df, cau_hinh["cot_bat_buoc"]["ilostat"])

        # 1.Lọc năm
        df["time"] = pd.to_numeric(df["time"], errors="coerce")
        df = df.loc[
            df["time"].between(cau_hinh["nam_bat_dau"], cau_hinh["nam_ket_thuc"])
        ].copy()

        # 2.Tách mã ISCO-2
        so_dong_truoc = len(df)
        df["isco2"] = df["classif1.label"].str.extract(cau_hinh["mau_isco2"])[0]

        df = df.loc[df["isco2"].notna()].copy()

        so_dong_bo = so_dong_truoc - len(df)

        logging.info("Đã loại %d dòng không khớp mã ISCO-2", so_dong_bo)

        # 3.Bảng rỗng
        if df.empty:
            raise BangRongError("Bảng dữ liệu rỗng sau khi nạp")

        # 4.Đổi tên các cột
        df = df.rename(
            columns={
                "ref_area.label": "ref_area",
                "source.label": "source",
                "sex.label": "sex",
            }
        )
        return df[["ref_area", "source", "sex", "isco2", "time", "obs_value"]]

    def _doc_csv(self) -> pd.DataFrame:
        """Doc tep CSV, doi loi cua pandas thanh loi cua du an.
        Tham so:
            Khong co

        Tra ve:
            dataframe bộ dữ liệu ILOSTAT
        """
        try:
            return pd.read_csv(self.duong_dan, low_memory=False)
        except FileNotFoundError as loi:
            raise LoiDuLieu(
                f"Khong tim thay tep: {self.duong_dan.as_posix()!r}"
            ) from loi
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Bang rong: {self.duong_dan.as_posix()!r}") from loi


class NguonDiemPhoiNhiem(NguonDuLieu):
    """Nguồn điểm phơi nhiễm ILO–NASK."""

    def nap(self) -> pd.DataFrame:
        """Đọc Excel điểm và trả bảng 2 cột isco2, diem_phoi_nhiem_isco2
        Tham so:
            Khong co

        Tra ve:
            DataFrame 2 cột, gồm mã isco2 và diem_phoi_nhiem_isco2
        """
        cau_hinh = self.cau_hinh.du_lieu["lam_sach"]

        df = self._doc_xlsx()
        if df.empty:
            raise BangRongError(f"Bảng rỗng: {self.duong_dan.as_posix()!r}")

        self.kiem_tra_cot(df, cau_hinh["cot_bat_buoc"]["diem_phoi_nhiem"])

        # 1. Nhóm theo mã nghề cấp 4, giữ điểm TB và Title
        theo_nghe = df.groupby("ISCO_08", as_index=False).agg(mean_score_2025=("mean_score_2025", "mean"), Title=("Title", "first"))

        # 2. Chuẩn hóa lên mã cấp 2, tính điểm TB và giữ Title
        theo_nghe["isco2"] = theo_nghe["ISCO_08"].str.strip().str.zfill(4).str[:2]
        ket_qua = theo_nghe.groupby("isco2", as_index=False).agg(
            diem_phoi_nhiem_isco2=("mean_score_2025", "mean"),
            Title=("Title", "first"))
        return ket_qua

    def _doc_xlsx(self) -> pd.DataFrame:
        """Doc tep CSV, doi loi cua pandas thanh loi cua du an.
        Tham so:
            Khong co

        Tra ve:
            dataframe bộ dữ liệu ILOSTAT

        Ngoai le:
            LoiDuLieu: khi khong thay tep.
            BangRongError: khi tep rong hoac khong con dong nao sau khi loc.
            ThieuCotError: khi thieu cot bat buoc.
        """
        try:
            return pd.read_excel(self.duong_dan, dtype={"ISCO_08": str})
        except FileNotFoundError as loi:
            raise LoiDuLieu(
                f"Khong tim thay tep: {self.duong_dan.as_posix()!r}"
            ) from loi
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Bang rong: {self.duong_dan.as_posix()!r}") from loi
        except ValueError as loi:
            raise LoiDuLieu(
                f"Tep khong phai la file excel: {self.duong_dan.as_posix()!r}"
            ) from loi


class NguonWorldBank(NguonDuLieu):
    """Nguồn thông tin quốc gia World Bank."""
    
    def nap(self) -> pd.DataFrame:
        """Đọc JSON thông tin quốc gia và trả bảng 4 cột ref_area, name, ma_vung, ma_thu_nhap
        Tham so:
            khong co
        Tra ve:
            DataFrame 4 cột ref_area, name, ma_vung, ma_thu_nhap

        Ngoai le:
            LoiDuLieu: khi khong thay tep.
            BangRongError: khi tep rong hoac khong con dong nao sau khi loc.
        """
        cau_hinh = self.cau_hinh.du_lieu["lam_sach"]

        df = self._doc_json()
        if df.empty:
            raise BangRongError(f"Bảng rỗng: {self.duong_dan.as_posix()!r}")

        self.kiem_tra_cot(df, cau_hinh["cot_bat_buoc"]["world_bank"])

        ref_area = df["id"].str.strip().str.upper()
        name = df["name"].str.strip()
        ma_vung = df["region.id"].str.strip().str.upper()
        ma_thu_nhap = df["incomeLevel.id"].str.strip().str.upper()
        df["ref_area"] = ref_area
        df["name"] = name
        df["ma_vung"] = ma_vung
        df["ma_thu_nhap"] = ma_thu_nhap

        return df[["ref_area", "name", "ma_vung", "ma_thu_nhap"]]

    def _doc_json(self) -> pd.DataFrame:
        """Doc tep JSON, doi loi cua pandas thanh loi cua du an.
        Tham so:
            Khong co

        Tra ve:
            dataframe bộ dữ liệu World Bank

        Ngoai le:
            LoiDuLieu: khi khong thay tep.
            BangRongError: khi tep rong hoac khong con dong nao sau khi loc.
        """
        try:
            with open(self.duong_dan, "r", encoding="utf-8") as tep:
                du_lieu = json.load(tep)
            return pd.json_normalize(du_lieu[1])
        except FileNotFoundError as loi:
            raise LoiDuLieu(
                f"Khong tim thay tep: {self.duong_dan.as_posix()!r}"
            ) from loi
        except json.JSONDecodeError as loi:
            raise LoiDuLieu(
                f"Tep khong phai la file JSON hop le: {self.duong_dan.as_posix()!r}"
            ) from loi
        except IndexError as loi:
            raise BangRongError(f"Bang rong: {self.duong_dan.as_posix()!r}") from loi
        except Exception as loi:
            raise LoiDuLieu(
                f"Khong doc duoc tep: {self.duong_dan.as_posix()!r}"
            ) from loi

CAC_LOP_NGUON = {
    ".csv": NguonILOSTAT,
    ".xlsx": NguonDiemPhoiNhiem,
    ".json": NguonWorldBank,
}


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp dữ liệu từ tệp.
    
    Tham số:
        duong_dan: Đường dẫn đến tệp.
        
    Trả về:
        DataFrame chứa dữ liệu đã được nạp.
        
    Ngoại lệ:
        LoiDuLieu: Khi đuôi tệp không được hỗ trợ.
    """
    duong_dan = Path(duong_dan)
    
    lop = CAC_LOP_NGUON.get(duong_dan.suffix.lower())
    
    if lop is None:
        raise LoiDuLieu(f"Khong ho tro duoi tep: {duong_dan.as_posix()!r}")

    return lop(duong_dan).nap()
