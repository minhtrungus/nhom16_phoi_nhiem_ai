"""Nối và làm sạch dữ liệu."""
import logging

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import BangRongError, LoiDuLieu, NguonDuLieu

LOGGER = logging.getLogger(__name__)
class BoNoiDuLieu:
    """Nối các nguồn dữ liệu."""


class BoLamSach:
    """Làm sạch bảng dữ liệu va dem so o, so dong da xu ly."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        """Khoi tao bo lam sach.
        
        Tham so:
            cau_hinh: cau hinh du an; None thi doc cau_hinh.yaml o thu muc goc.
        
        Tra ve:
            Khong co.
            
        Ngoai le:
            LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        """
        self.cau_hinh = cau_hinh or CauHinhDuAn.tu_tep("cau_hinh.yaml")
        self._cfg = self.cau_hinh.du_lieu["lam_sach"]
    
    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang da noi, khong sua bang truyen vao.4
        
        Tham so:
            df: bang da noi (cac cot nhu muc 4.2 cua de).
        
        Tra ve:
            Bang moi da qua cac buoc lam sach.
        
        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi thieu cot bat buoc.
            LoiDuLieu: khi mot cot bat buoc toan gia tri thieu.
        """
        df = df.copy()
        self._kiem_tra_dau_vao(df)
        so_vao = len(df)
        for ten, buoc in self._cac_buoc():
            truoc = len(df)
            df = buoc(df)
            LOGGER.info("Lam_sach %s: %d -> %d dong", ten, truoc, len(df))
        LOGGER.info("Lam_sach: vao %d dong, ra %d dong, loai %d dong", so_vao, len(df), so_vao - len(df))
        return df.reset_index(drop=True)
    
    def _cac_buoc(self) -> list:
        """ Các bước làm sạch theo đúng thứ tự chạy """
        return [
            ("sua_kieu", self._sua_kieu),
            ("chuan_hoa_danh_muc", self._chuan_hoa_danh_muc),
            ("bo_trung", self._bo_trung),
            ("xu_ly_thieu", self._xu_ly_thieu)
        ]
    
    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """ Kiểm tra: bảng rỗng, thiếu cột, cột toàn giá trị thiếu """
        if df.empty:
            raise BangRongError("Bang dau vao khong co dong nao")
        cot = self._cfg["cot_bat_buoc"]["bang_noi"]
        NguonDuLieu.kiem_tra_cot(df, cot)
        for ten in cot:
            if df[ten].isna().all():
                raise LoiDuLieu(f"Cot {ten} toan gia tri thieu.")
    
    def _sua_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """ Sửa kiểu các giá trị trong cột cho chuẩn """
        for cot in self._cfg["cot_so"]:
            df[cot] = pd.to_numeric(df[cot], errors = "coerce")
        df["isco2"] = (df["isco2"].astype("string").str.strip().str.removesuffix(".0").str.zfill(2))
        return df
    
    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo khoang trang thua o cot danh muc; doi nhan gioi sang SEX_T/SEX_M/SEX_F"""
        for cot in self._cfg["cot_danh_muc"]:
            df[cot] = df[cot].astype("string").str.strip().str.replace(r"s+", " ", regex = True)
        gioi = df["sex"].str.upper()
        df["sex"] = gioi.map(self._cfg["anh_xa_gioi"]).fillna(gioi)
        return df
    
    def _bo_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """ Bỏ các quan sát trùng trogn DataFrame """
        return df.drop_duplicates()
    
    def _xu_ly_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly gia tri thieu"""
        giu = df["obs_value"] >= 0
        for cot in self._cfg["bo_dong_neu_thieu"]:
            giu = giu & df[cot].notna()
        df = df[giu].copy()
        df["time"] = df["time"].astype("int64")
        return df


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng dữ liệu
    Tham so:
        df: bang da noi.
    
    Tra ve:
        Bang sach, khong sua `df`.
    
    Ngoai le:
        BangRongError: khi bang khong co dong nao.
        ThieuCotError: khi thieu cot bat buoc.
        LoiDuLieu: khi mot cot bat buoc toan gia tri thieu.
    """
    return BoLamSach().lam_sach(df)

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê kết quả làm sạch."""
    raise NotImplementedError
