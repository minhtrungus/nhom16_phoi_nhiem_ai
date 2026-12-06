"""Nạp dữ liệu từ các tệp nguồn."""

import urllib.request
import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import NguonDuLieu, LoiDuLieu, BangRongError

class BoTaiDuLieu:
    """ Đảm bao file dữ liệu tồn tại trên máy """
    
    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """ Khởi tạo bộ tải dữ liệu
        
        Tham so:
            cau_hinh: Cấu hình dự án
        
        Tra ve:
            Khong có
        """
        self.cau_hinh = cau_hinh
    
    def lay_tep(self, khoa: str) -> Path:
        """ Lấy tệp có sẵn hoặc tải tệp từ Google Drive
        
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
            url = mau_url.format(id = id_drive)
            
            duong_dan.parent.mkdir(parents=True, exist_ok=True)
            noi_dung = urllib.request.urlopen(url).read()
            duong_dan.write_bytes(noi_dung)
            
        except (KeyError, TypeError) as loi:
            raise LoiDuLieu(f"Không có thông tin tải dữ liệu cho {khoa}") from loi
        
        return duong_dan

class NguonILOSTAT(NguonDuLieu):
    """Nguồn dữ liệu việc làm ILOSTAT."""

    def nap(self) -> pd.DataFrame:
        """ Đọc .csv, lọc năm, tách mã nghề 2 số từ classif1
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
        df = df.loc[df["time"].between(cau_hinh["nam_bat_dau"], cau_hinh["nam_ket_thuc"])].copy()
        
        # 2.Tách mã ISCO-2
        so_dong_truoc = len(df)
        df["isco2"] = df["classif1.label"].str.extract(cau_hinh["mau_isco2"])[0]
        
        df = df.loc[df["isco2"].notna()].copy()
        
        so_dong_bo = so_dong_truoc - len(df)
        
        logging.info(
            "Đã loại %d dòng không khớp mã ISCO-2",
            so_dong_bo
        )
        
        # 3.Bảng rỗng
        if df.empty:
            raise BangRongError("Bảng dữ liệu rỗng sau khi nạp")
        
        # 4.Đổi tên các cột
        df = df.rename(columns = {
            "ref_area.label": "ref_area",
            "source.label": "source",
            "sex.label": "sex"
        })
        return df[["ref_area", "source", "sex", "isco2", "time", "obs_value"]]
    
    def _doc_csv(self) -> pd.DataFrame:
        """Doc tep CSV, doi loi cua pandas thanh loi cua du an.
        Tham so:
            Khong co
        
        Tra ve:
            dataframe bộ dữ liệu ILOSTAT
        """
        try:
            return pd.read_csv(self.duong_dan, low_memory = False)
        except FileNotFoundError as loi:
            raise LoiDuLieu(f"Khong tim thay tep: {self.duong_dan.as_posix()!r}") from loi
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Bang rong: {self.duong_dan.as_posix()!r}") from loi


class NguonDiemPhoiNhiem(NguonDuLieu):
    """Nguồn điểm phơi nhiễm ILO–NASK."""

    def nap(self) -> pd.DataFrame:
        raise NotImplementedError


class NguonWorldBank(NguonDuLieu):
    """Nguồn thông tin quốc gia World Bank."""

    def nap(self) -> pd.DataFrame:
        raise NotImplementedError


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp dữ liệu từ tệp."""
    raise NotImplementedError
