"""Nạp dữ liệu từ các tệp nguồn."""

import urllib.request
from pathlib import Path

import pandas as pd

from .lop_co_so import NguonDuLieu, LoiDuLieu
from .cau_hinh import CauHinhDuAn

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
        raise NotImplementedError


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
