"""Phân tích dữ liệu phơi nhiễm."""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))
from phoi_nhiem_ai.cau_hinh import CauHinhDuAn



class NhiemVu():
    """Một nhiệm vụ (task) của nghề nghiệp"""
    def __init__(self, ma_nghe, id, mo_ta, diem_phoi_nhiem):
        '''id là cột taskID, mo_ta là cột Task_ISCO, diem_phoi_nhiem là cột score_2025'''
        self.ma_nghe = ma_nghe
        self.id = id
        self.mo_ta = mo_ta
        self.diem_phoi_nhiem = diem_phoi_nhiem
    
    @classmethod
    def tu_dong(cls, dong: pd.DataFrame):
        '''dong là df 1 dòng x N cột được trích ra bằng .iloc[[0]]
        dong phải có thứ tự (ISCO_08, taskID, Task_ISCO, score_2025)'''
        dong_moi = dong.tolist()
        return cls(*dong_moi)

    def __repr__(self):
        return f"{type(self).__name__}({self.ma_nghe}, {self.id}, {self.diem_phoi_nhiem:.4f})"

    def __eq__(self, khac):
        '''bang nhau khi trung ma_nghe, trung id, trung diem_phoi_nhiem'''
        if not isinstance(khac, NhiemVu):
            return NotImplemented
        return (type(self), self.ma_nghe, self.id, self.diem_phoi_nhiem) == (type(khac), khac.ma_nghe, khac.id, khac.diem_phoi_nhiem)

    def __hash__(self):
        return hash((type(self), self.ma_nghe, self.id, self.diem_phoi_nhiem))


class Nghe:
    """Một nghề nghiệp trong NguonDiemPhoiNhiem"""
    def __init__(self, ma_nghe, ten, nhom_phoi_nhiem):
        '''ten là cột Title, ma_nghe là cột ISCO_08,
        nhom_phoi_nhiem là cột potential25,
        _nhiem_vu chứa các task của nghề này
        '''
        self.ma_nghe = ma_nghe
        self.ten = ten
        self.nhom_phoi_nhiem = nhom_phoi_nhiem
        self._nhiem_vu = []

    def them_nhiem_vu(self, nhiem_vu: NhiemVu):
        '''nếu không trùng ma_nghe thì không thêm'''
        if self.ma_nghe == nhiem_vu.ma_nghe:
            self._nhiem_vu.append(nhiem_vu)

    def __repr__(self):
        return f"{type(self).__name__}({self.ma_nghe}, {self.ten}, {len(self)} nhiem vu, nhom {self.nhom_phoi_nhiem})"

    def __len__(self):
        return len(self._nhiem_vu)

    def __getitem__(self, i):
        return self._nhiem_vu[i]

    def __eq__(self, khac):
        '''bang nhau khi trung ma_nghe, trung ten'''
        if not isinstance(khac, Nghe):
            return NotImplemented
        return (type(self), self.ma_nghe, self.ten, self.nhom_phoi_nhiem) == (type(khac), khac.ten, khac.nhom_phoi_nhiem)

    def __hash__(self):
        return hash((type(self), self.ma_nghe, self.ten, self.nhom_phoi_nhiem))




class PhanTichPhoiNhiem:
    """Tính các chỉ số phơi nhiễm."""
    def __init__(self, df: pd.DataFrame,
                 cau_hinh: CauHinhDuAn | None = None) -> None:
        ''''''
        self.df = df
        self.cau_hinh = cau_hinh

    @staticmethod
    def diem_co_trong_so(so_viec_lam: pd.Series, diem: pd.Series) -> float:
        """Tinh diem phoi nhiem AI co trong so theo so viec lam.
        
            Tham so:
                so_viec_lam: chuoi so lieu (Series) chua so luong viec lam.
                diem: chuoi so lieu (Series) chua diem phoi nhiem AI tuong ung.
        
            Tra ve:
                Gia tri diem trung binh co trong so (float), tra ve NaN neu tong viec lam <= 0.
        
            Ngoai le:
                ValueError: khi index cua hai Series dau vao khong khop nhau.
            """
        if not so_viec_lam.index.equals(diem.index):
            raise ValueError("index cua so_viec_lam khong giong cua diem")
        hop_le = so_viec_lam.notna() & diem.notna()
        viec_lam_sach = so_viec_lam[hop_le]
        diem_sach = diem[hop_le]
    
        if viec_lam_sach.empty or viec_lam_sach.sum() <= 0:
            return float("nan")
        return float(np.average(diem_sach, weights=viec_lam_sach))


    def chon_nguon_dai_dien(self) -> pd.DataFrame:
        '''
        Chon mot nguon (source) dai dien cho moi cap nuoc - nam de tranh dem lap.
        Uu tien nguon co tong so viec lam lon nhat trong nam vi phan anh
        pham vi bao phu nen kinh te day du nhat (bao gom ca khu vuc phi chinh thuc).

            Tham so:

            Tra ve:
                DataFrame da loc bo cac nguon khong duoc chon
            
            Ngoai le:
        '''
        if "Total" in self.df['sex'].values:
            df_tinh_tong = self.df[self.df['sex'] == "Total"]
        tong_theo_nguon = df_tinh_tong.groupby(
            ["ref_area", "time", "source"], as_index=False
        )["obs_value"].sum()

        nguon_dai_dien = (
            tong_theo_nguon.sort_values("obs_value", ascending=False)
            .drop_duplicates(subset=["ref_area", "time"], keep="first")
            [["ref_area", "time", "source"]]
        )

        return self.df.merge(nguon_dai_dien, on=["ref_area", "time", "source"], how="inner")


    def lay_nam_dau_cuoi(self):
        '''Lay nam dau va nam cuoi tu yaml
        Neu yaml khong co thi lay tu chinh dataframe
        
        Tra ve: nam_dau, nam_cuoi voi kieu la int
        Ngoai le: df empty thi raise ValueError'''
        if self.df.empty:
            raise ValueError("df bi rong")
        if self.cau_hinh is not None:
            nam_dau = self.cau_hinh.du_lieu["phan_tich"]["nam_dau"]
            nam_cuoi = self.cau_hinh.du_lieu["phan_tich"]["nam_cuoi"]
        else:
            nam_dau = int(self.df["time"].min())
            nam_cuoi = int(self.df["time"].max())
        return nam_dau, nam_cuoi


    def tap_can_bang(self) -> pd.DataFrame:
        """Loc tap du lieu can bang chi giu cac nuoc co du so lieu o ca nam dau va nam cuoi.
        
        Tra ve:
            DataFrame moi chi gom cac quoc gia co mat o ca hai moc nam.
        """
        try:
            nam_dau, nam_cuoi = self.lay_nam_dau_cuoi()
        except ValueError:
            return self.df.copy()

        # tim ma nuoc xuat hien o tung 2 moc nam
        nuoc_nam_dau = set(self.df.loc[self.df["time"] == nam_dau, "ref_area"].dropna())
        nuoc_nam_cuoi = set(self.df.loc[self.df["time"] == nam_cuoi, "ref_area"].dropna())
        # giao 2 tap hop
        nuoc_hop_le = nuoc_nam_dau & nuoc_nam_cuoi

        # loc ra ket qua
        dieu_kien = self.df["ref_area"].isin(nuoc_hop_le) & self.df["time"].between(nam_dau, nam_cuoi)
        return self.df[dieu_kien].copy()






def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp dữ liệu theo các cột đã chọn."""
    raise NotImplementedError


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tính các kết quả chính."""
    raise NotImplementedError
