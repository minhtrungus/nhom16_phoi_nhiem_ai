"""Phân tích dữ liệu phơi nhiễm."""

import numpy as np
import pandas as pd

from phoi_nhiem_ai.cau_hinh import CauHinhDuAn
from phoi_nhiem_ai.lop_co_so import LoiPhanTich, ThieuCotError


class NhiemVu:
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
        '''Ngoai le: df rong raise LoiPhanTich'''
        if df.empty:
            raise LoiPhanTich("df phai la du lieu da merge va khong duoc rong.")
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
                LoiPhanTich: khi index cua hai Series dau vao khong khop nhau.
            """
        if not so_viec_lam.index.equals(diem.index):
            raise LoiPhanTich("index cua so_viec_lam khong giong cua diem")
        hop_le = so_viec_lam.notna() & diem.notna()
        viec_lam_sach = so_viec_lam[hop_le]
        diem_sach = diem[hop_le]
    
        if viec_lam_sach.empty or viec_lam_sach.sum() <= 0:
            return float("nan")
        return float(np.average(diem_sach, weights=viec_lam_sach))


    @staticmethod
    def chon_nguon_dai_dien(df: pd.DataFrame) -> pd.DataFrame:
        '''
        Chon mot nguon (source) dai dien cho moi cap nuoc - nam de tranh dem lap.
        Uu tien nguon co tong so viec lam lon nhat trong nam vi phan anh
        pham vi bao phu nen kinh te day du nhat (bao gom ca khu vuc phi chinh thuc).

            Tham so:

            Tra ve:
                DataFrame da loc bo cac nguon khong duoc chon
        '''
        if "SEX_T" in df['sex'].values:
            df_tinh_tong = df[df['sex'] == "SEX_T"]
        tong_theo_nguon = df_tinh_tong.groupby(
            ["ref_area", "time", "source"], as_index=False
        )["obs_value"].sum()

        nguon_dai_dien = (
            tong_theo_nguon.sort_values("obs_value", ascending=False)
            .drop_duplicates(subset=["ref_area", "time"], keep="first")
            [["ref_area", "time", "source"]]
        )

        return df.merge(nguon_dai_dien, on=["ref_area", "time", "source"], how="inner")


    @staticmethod
    def lay_nam_dau_cuoi(df: pd.DataFrame, cau_hinh: CauHinhDuAn = None):
        '''Lay nam dau va nam cuoi tu yaml
        Neu yaml khong co thi lay tu chinh dataframe
        
            Tham so: df la dataframe chua du lieu gop, cau_hinh la cho de lay du lieu tu yaml

            Tra ve: nam_dau, nam_cuoi voi kieu la int
            
            Ngoai le: df empty thi raise LoiPhanTich'''
        if df.empty:
            raise LoiPhanTich("df bi rong")
        if cau_hinh is not None:
            nam_dau = cau_hinh.du_lieu["phan_tich"]["nam_dau"]
            nam_cuoi = cau_hinh.du_lieu["phan_tich"]["nam_cuoi"]
        else:
            nam_dau = int(df["time"].min())
            nam_cuoi = int(df["time"].max())
        return nam_dau, nam_cuoi


    @staticmethod
    def tap_can_bang(df: pd.DataFrame, cau_hinh: CauHinhDuAn = None) -> pd.DataFrame:
        """Loc tap du lieu can bang chi giu cac nuoc co du so lieu o ca nam dau va nam cuoi.
        
        Tra ve:
            DataFrame moi chi gom cac quoc gia co mat o ca hai moc nam.
        """
        try:
            nam_dau, nam_cuoi = PhanTichPhoiNhiem.lay_nam_dau_cuoi(df, cau_hinh)
        except LoiPhanTich:
            return df.copy()

        # tim ma nuoc xuat hien o tung 2 moc nam
        nuoc_nam_dau = set(df.loc[df["time"] == nam_dau, "ref_area"].dropna())
        nuoc_nam_cuoi = set(df.loc[df["time"] == nam_cuoi, "ref_area"].dropna())
        # giao 2 tap hop
        nuoc_hop_le = nuoc_nam_dau & nuoc_nam_cuoi

        # loc ra ket qua
        dieu_kien = df["ref_area"].isin(nuoc_hop_le) & df["time"].between(nam_dau, nam_cuoi)
        return df[dieu_kien].copy()


    @staticmethod
    def tinh_diem_theo_nhom(df: pd.DataFrame, cot_nhom: list[str]) -> pd.DataFrame:
        """Tinh diem phoi nhiem AI co trong so theo danh sach cot phan nhom bat ky.
        
            Tham so:
                df: Bang du lieu da co 'obs_value' va 'diem_phoi_nhiem_isco2'.
                cot_nhom: Danh sach ten cot dung de gom nhom (vd: ['ref_area', 'time']).
        
            Tra ve:
                DataFrame gom cac cot trong `cot_nhom` kem cot 'diem'.
            """
        return (
            df.groupby(cot_nhom, as_index=False, dropna=False)[
                ["obs_value", "diem_phoi_nhiem_isco2"]
            ]
            .apply(
                lambda nhom: pd.Series({
                    "diem": PhanTichPhoiNhiem.diem_co_trong_so(
                        nhom["obs_value"], nhom["diem_phoi_nhiem_isco2"]
                    )
                })
            )
        )


    @staticmethod
    def tinh_thay_doi_hai_nam(
        df_diem: pd.DataFrame, cot_dinh_danh: list[str],
        nam_dau: int, nam_cuoi: int
    ) -> pd.DataFrame:
        """Xoay bang diem tu dang dai sang dang rong theo 2 moc nam va tinh hieu.
        
            Tham so:
                df_diem: Bang ket qua tu `tinh_diem_theo_nhom` (phai co cot 'time' va 'diem').
                cot_dinh_danh: Danh sach cot giu lam hang (vd: ['ref_area', 'ma_vung', 'ma_thu_nhap']).
                nam_dau: Moc nam bat dau.
                nam_cuoi: Moc nam ket thuc.
        
            Tra ve:
                DataFrame dang rong voi diem hai moc nam va cot 'thay_doi' = cuoi - dau.
            """
        col_dau = f"diem_{nam_dau}"
        col_cuoi = f"diem_{nam_cuoi}"
        cot_ket_qua = [*cot_dinh_danh, col_dau, col_cuoi, "thay_doi"]

        bang_rong = df_diem.pivot(
            index=cot_dinh_danh,
            columns="time",
            values="diem"
        ).reset_index()
        bang_rong.columns.name = None

        if nam_dau not in bang_rong.columns or nam_cuoi not in bang_rong.columns:
            return pd.DataFrame(columns=cot_ket_qua)

        bang_rong = bang_rong.rename(columns={nam_dau: col_dau, nam_cuoi: col_cuoi})
        bang_rong = bang_rong.dropna(subset=[col_dau, col_cuoi]).copy()
        bang_rong["thay_doi"] = bang_rong[col_cuoi] - bang_rong[col_dau]

        return bang_rong[cot_ket_qua].reset_index(drop=True)


    def thay_doi_theo_nuoc(self) -> pd.DataFrame:
        """Tinh diem phoi nhiem AI hai moc nam va muc thay doi theo tung quoc gia.
        Co goi cac ham: lay_nam_dau_cuoi, chon_nguon_dai_dien, tap_can_bang, tinh_diem_theo_nhom, tinh_thay_doi_hai_nam

        Tra ve:
            DataFrame dang rong (wide) gom cac cot ['ref_area', 'ma_vung',
            'ma_thu_nhap', 'diem_<nam_dau>', 'diem_<nam_cuoi>', 'thay_doi'],
            trong do 'thay_doi' = diem_<nam_cuoi> - diem_<nam_dau>.
        """
        df_loc_nguon = self.chon_nguon_dai_dien(self.df)
        nam_dau, nam_cuoi = self.lay_nam_dau_cuoi(df_loc_nguon, self.cau_hinh)
        df_can_bang = self.tap_can_bang(df_loc_nguon, self.cau_hinh)

        cot_dinh_danh = ["ref_area", "ma_vung", "ma_thu_nhap"]
        cot_ket_qua = [*cot_dinh_danh, f"diem_{nam_dau}", f"diem_{nam_cuoi}", "thay_doi"]

        dieu_kien = df_can_bang["time"].isin([nam_dau, nam_cuoi]) & (
            df_can_bang["sex"].isin(["SEX_T"])
        )
        df_loc = df_can_bang[dieu_kien]
        if df_loc.empty:
            return pd.DataFrame(columns=cot_ket_qua)

        diem_theo_nam = self.tinh_diem_theo_nhom(df_loc, [*cot_dinh_danh, "time"])
        return self.tinh_thay_doi_hai_nam(
            diem_theo_nam, cot_dinh_danh, nam_dau, nam_cuoi
        )


    def chenh_lech_gioi(self) -> pd.DataFrame:
        """Tinh diem phoi nhiem AI theo tung gioi tinh (SEX_F, SEX_M) va chenh lech nu - nam.

        Chi su dung hai nhan SEX_F va SEX_M (loai bo SEX_T de tranh dem lap).

        Tra ve:
            DataFrame gom cac cot ['ref_area', 'ma_vung', 'ma_thu_nhap', 'time',
            'diem_SEX_F', 'diem_SEX_M', 'chenh_lech'] voi chenh_lech = diem_SEX_F - diem_SEX_M.
        """
        df_loc_nguon = self.chon_nguon_dai_dien(self.df)
        df_can_bang = self.tap_can_bang(df_loc_nguon, self.cau_hinh)

        cot_dinh_danh = ["ref_area", "ma_vung", "ma_thu_nhap", "time"]
        cot_ket_qua = [*cot_dinh_danh, "diem_SEX_F", "diem_SEX_M", "chenh_lech"]
        df_loc = df_can_bang[df_can_bang["sex"].isin(["SEX_F", "SEX_M"])]
        if df_loc.empty:
            return pd.DataFrame(columns=cot_ket_qua)

        diem_theo_gioi = self.tinh_diem_theo_nhom(df_loc, [*cot_dinh_danh, "sex"])
        bang_rong = diem_theo_gioi.pivot(
            index=cot_dinh_danh,
            columns="sex",
            values="diem",
        ).reset_index()
        bang_rong.columns.name = None

        # Phong truong hop du lieu chi co 1 gioi tinh duy nhat sau khi loc
        if "SEX_F" not in bang_rong.columns or "SEX_M" not in bang_rong.columns:
            return pd.DataFrame(columns=cot_ket_qua)

        bang_rong = bang_rong.rename(
            columns={"SEX_F": "diem_SEX_F", "SEX_M": "diem_SEX_M"}
        )
        bang_rong = bang_rong.dropna(subset=["diem_SEX_F", "diem_SEX_M"]).copy()
        bang_rong["chenh_lech"] = bang_rong["diem_SEX_F"] - bang_rong["diem_SEX_M"]

        return bang_rong[cot_ket_qua].reset_index(drop=True)


    def theo_nhom_thu_nhap(self) -> pd.DataFrame:
        """Tong hop diem phoi nhiem AI va muc thay doi trung binh theo nhom thu nhap.

        Tra ve:
            DataFrame gom cac cot ['ma_thu_nhap', 'so_nuoc', 'diem_<dau>_tb',
            'diem_<cuoi>_tb', 'thay_doi_tb'], sap xep giam dan theo 'thay_doi_tb'.
        """
        df_nuoc = self.thay_doi_theo_nuoc()
        col_dau, col_cuoi = df_nuoc.columns[3], df_nuoc.columns[4] # lay tra cot diem nam dau va nam cuoi (vd diem_2022, diem_2025)
        cot_ket_qua = [
            "ma_thu_nhap", "so_nuoc",
            f"{col_dau}_tb", f"{col_cuoi}_tb", "thay_doi_tb",
        ]

        if df_nuoc.empty:
            return pd.DataFrame(columns=cot_ket_qua)

        return (
            df_nuoc.groupby("ma_thu_nhap", as_index=False)
            .agg(
                so_nuoc=("ref_area", "count"),
                **{
                    f"{col_dau}_tb": (col_dau, "mean"),
                    f"{col_cuoi}_tb": (col_cuoi, "mean"),
                },
                thay_doi_tb=("thay_doi", "mean"),
            )
            .sort_values("thay_doi_tb", ascending=False)
            .reset_index(drop=True)
        )


    @staticmethod
    def tong_hop_theo_nghe(df: pd.DataFrame) -> pd.DataFrame:
        """Gom tong viec lam va tinh ty le dong gop phoi nhiem AI theo tung ma nghe isco2.

        Tham so:
            df: Bang du lieu da loc lat cat can phan tich (co 'isco2', 'obs_value',
                'diem_phoi_nhiem_isco2' va tuy chon cot ten nghe).

        Tra ve:
            DataFrame gom cac cot ['isco2', (ten nghe neu co), 'diem_phoi_nhiem_isco2',
            'tong_viec_lam', 'ty_le_dong_gop'].

        Ngoai le:
        """
        cot_nghe = [c for c in ["isco2", "Title"] if c in df.columns]
        if not cot_nghe:
            cot_nghe = ["isco2"]
        cot_ket_qua = [*cot_nghe, "diem_phoi_nhiem_isco2", "tong_viec_lam", "ty_le_dong_gop"]

        df_sach = df.dropna(subset=["obs_value", "diem_phoi_nhiem_isco2"])
        if df_sach.empty:
            return pd.DataFrame(columns=cot_ket_qua)

        bang_nghe = df_sach.groupby(cot_nghe, as_index=False).agg(
            diem_phoi_nhiem_isco2=("diem_phoi_nhiem_isco2", "first"),
            tong_viec_lam=("obs_value", "sum"),
        )
        tich_phoi_nhiem = bang_nghe["diem_phoi_nhiem_isco2"] * bang_nghe["tong_viec_lam"]
        tong_phoi_nhiem = tich_phoi_nhiem.sum()
        bang_nghe["ty_le_dong_gop"] = (
            tich_phoi_nhiem / tong_phoi_nhiem if tong_phoi_nhiem > 0 else 0.0
        )

        return bang_nghe[cot_ket_qua]


    @staticmethod
    def lay_top_theo_cot(df: pd.DataFrame, cot_sap_xep: list[str], top_n: int) -> pd.DataFrame:
        """Sap xep giam dan theo danh sach cot uu tien va cat lay top_n dong dau.

        Tham so:
            df: Bang du lieu can xep hang.
            cot_sap_xep: Danh sach ten cot sap xep giam dan (cot truoc uu tien hon cot sau).
            top_n: So luong dong dung dau can lay.

        Tra ve:
            DataFrame gom toi da top_n dong da danh lai chi so tu 0.

        Ngoai le:
        """
        return (
            df.sort_values(
                by=cot_sap_xep,
                ascending=[False] * len(cot_sap_xep),
            )
            .head(top_n)
            .reset_index(drop=True)
        )


    def top_nghe(self, nam: int | None = None, top_n: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Xep hang top nghe nghiep theo diem ky thuat va theo ty le dong gop phoi nhiem AI.
        Co goi cac ham: chon_nguon_dai_dien, lay_nam_dau_cuoi, tap_can_bang,
        tong_hop_theo_nghe, lay_top_theo_cot.

        Tham so:
            nam: Moc nam can phan tich (neu None se mac dinh lay nam_cuoi).
            top_n: So luong nghe dung dau can lay (neu None se lay tu cau_hinh hoac mac dinh 10).

        Tra ve:
            Cap hai DataFrame (top_ky_thuat, top_dong_gop) sap xep giam dan doc lap.

        Ngoai le:
            LoiPhanTich: Khi nam khong ton tai trong tap can bang hoac top_n <= 0.
        """
        df_nguon = self.chon_nguon_dai_dien(self.df)
        df_cb = self.tap_can_bang(df_nguon, self.cau_hinh)

        if nam is None:
            _, nam = self.lay_nam_dau_cuoi(df_nguon, self.cau_hinh)
        if top_n is None:
            top_n = int(self.cau_hinh.du_lieu["phan_tich"].get("top_n", 7)) if self.cau_hinh is not None else 7

        if top_n <= 0:
            raise LoiPhanTich("top_n phai lon hon 0.")
        if nam not in df_cb["time"].unique():
            raise LoiPhanTich(f"Nam {nam} khong ton tai trong tap can bang.")

        df_nam = df_cb[(df_cb["time"] == nam) & (df_cb["sex"] == "SEX_T")]
        bang_nghe = self.tong_hop_theo_nghe(df_nam)

        top_ky_thuat = self.lay_top_theo_cot(
            bang_nghe, ["diem_phoi_nhiem_isco2", "tong_viec_lam"], top_n
        )
        top_dong_gop = self.lay_top_theo_cot(
            bang_nghe, ["ty_le_dong_gop", "diem_phoi_nhiem_isco2"], top_n
        )

        return top_ky_thuat, top_dong_gop


    @staticmethod
    def phan_tang_phoi_nhiem(df: pd.DataFrame) -> pd.DataFrame:
        """Gan nhan 3 tang phoi nhiem AI (Thap, Trung binh, Cao) theo phan vi isco2.

        Tham so:
            df: Bang da co cot 'isco2' va 'diem_phoi_nhiem_isco2'.

        Tra ve:
            DataFrame gom ['isco2', 'tang', 'diem_min', 'diem_max', 'so_nghe'].

        Ngoai le:
            LoiPhanTich: Khi khong du 3 nhom nghe co diem phan biet.
        """
        df_diem = df.groupby("isco2", as_index=False)["diem_phoi_nhiem_isco2"].mean()
        if len(df_diem) < 3 or df_diem["diem_phoi_nhiem_isco2"].nunique() < 3:
            raise LoiPhanTich("Khong du nhom nghe de chia thanh 3 tang phoi nhiem.")

        q1 = float(df_diem["diem_phoi_nhiem_isco2"].quantile(1.0 / 3.0))
        q2 = float(df_diem["diem_phoi_nhiem_isco2"].quantile(2.0 / 3.0))
        dieu_kien = [df_diem["diem_phoi_nhiem_isco2"] >= q2, df_diem["diem_phoi_nhiem_isco2"] >= q1]
        df_diem["tang"] = np.select(dieu_kien, ["Cao", "Trung bình"], default="Thấp")

        thong_ke = df_diem.groupby("tang", as_index=False).agg(diem_min=("diem_phoi_nhiem_isco2", "min"), diem_max=("diem_phoi_nhiem_isco2", "max"), so_nghe=("isco2", "count"))
        return df_diem[["isco2", "tang"]].merge(thong_ke, on="tang", how="left")


    def _chuan_bi_chuyen_dich(self, cot_nhom: str) -> tuple[pd.DataFrame, pd.DataFrame | None, list[int]]:
        """Loc du lieu SEX_T can bang va gan nhom 'tang' hoac 'ma_thu_nhap'."""
        df_nguon = self.chon_nguon_dai_dien(self.df)
        df_cb = self.tap_can_bang(df_nguon, self.cau_hinh)
        cot_can = ["ref_area", "isco2", "time", "obs_value", "diem_phoi_nhiem_isco2"]
        df_loc = df_cb[df_cb["sex"] == "SEX_T"].dropna(subset=cot_can).copy()

        gom = df_loc.groupby(["ref_area", "isco2", "time"], as_index=False)["obs_value"].sum()
        bang_pivot = gom.pivot(index=["ref_area", "isco2"], columns="time", values="obs_value")
        cac_nam = sorted(int(c) for c in bang_pivot.columns)
        bang_pivot = bang_pivot.dropna(subset=cac_nam).reset_index()
        if bang_pivot.empty or len(cac_nam) < 2:
            raise LoiPhanTich("Khong du du lieu can bang (can it nhat 2 nam).")

        # neu theo tang nhom diem phoi nhiem (cao, tb, thap)
        if cot_nhom == "tang":
            df_nghe = df_loc[df_loc["isco2"].isin(bang_pivot["isco2"])]
            bang_tang = self.phan_tang_phoi_nhiem(df_nghe)
            bang_gop = bang_pivot.merge(bang_tang[["isco2", "tang"]], on="isco2", how="inner")
            return bang_gop, bang_tang, cac_nam

        # neu theo ma thu nhap
        df_tn = df_loc.dropna(subset=["ma_thu_nhap"]).sort_values("time")
        bang_tn = df_tn.drop_duplicates("ref_area", keep="last")[["ref_area", "ma_thu_nhap"]].copy()
        bang_tn["ma_thu_nhap"] = bang_tn["ma_thu_nhap"].astype(str).str.strip()
        bang_gop = bang_pivot.merge(bang_tn, on="ref_area", how="inner")
        return bang_gop, None, cac_nam


    def chuyen_dich_viec_lam(self, cot_nhom: str = "tang") -> pd.DataFrame:
        """Tinh % thay doi viec lam so voi nam dau (0%) theo 'tang' hoac 'ma_thu_nhap'."""
        if cot_nhom not in ["tang", "ma_thu_nhap"]:
            raise LoiPhanTich("cot_nhom chi nhan 'tang' hoac 'ma_thu_nhap'.")

        bang_gop, bang_tang, cac_nam = self._chuan_bi_chuyen_dich(cot_nhom)
        nam_moc = cac_nam[0]
        tong = bang_gop.groupby(cot_nhom, as_index=False)[cac_nam].sum()
        tong = tong[tong[nam_moc] > 0]

        ket_qua = tong.melt(id_vars=cot_nhom, value_vars=cac_nam, var_name="time", value_name="tong_vl")
        ket_qua["time"] = ket_qua["time"].astype(int)
        moc = tong.set_index(cot_nhom)[nam_moc]
        ket_qua["chi_so"] = (ket_qua["tong_vl"] / ket_qua[cot_nhom].map(moc) - 1.0) * 100.0

        so_nuoc = bang_gop.groupby(cot_nhom, as_index=False)["ref_area"].nunique()
        so_nuoc = so_nuoc.rename(columns={"ref_area": "so_nuoc"})
        ket_qua = ket_qua.merge(so_nuoc, on=cot_nhom, how="left")

        if bang_tang is not None:
            thong_ke = bang_tang[["tang", "diem_min", "diem_max", "so_nghe"]].drop_duplicates("tang")
            ket_qua = ket_qua.merge(thong_ke, on="tang", how="left")

        return ket_qua.sort_values([cot_nhom, "time"]).reset_index(drop=True)


    def co_cau_gioi_theo_nghe(self, top_n: int = 10) -> pd.DataFrame:
        """Tinh ty trong lao dong Nam/Nu (%) va chon top_n nghe tao chenh lech phoi nhiem lon nhat."""
        df_nguon = self.chon_nguon_dai_dien(self.df)
        df_cb = self.tap_can_bang(df_nguon, self.cau_hinh)
        _, nam_cuoi = self.lay_nam_dau_cuoi(df_cb, self.cau_hinh)

        cot_can = ["ref_area", "isco2", "Title", "obs_value", "diem_phoi_nhiem_isco2"]
        dieu_kien = (df_cb["time"] == nam_cuoi) & df_cb["sex"].isin(["SEX_F", "SEX_M"])
        df_nam = df_cb[dieu_kien].dropna(subset=cot_can).copy()

        so_gioi = df_nam.groupby("ref_area")["sex"].nunique()
        nuoc_du = so_gioi[so_gioi == 2].index
        df_nam = df_nam[df_nam["ref_area"].isin(nuoc_du)]
        if df_nam.empty:
            raise LoiPhanTich(f"Khong co du lieu Nam/Nu hop le o nam {nam_cuoi}.")

        gom = df_nam.groupby(["isco2", "sex"], as_index=False)["obs_value"].sum()
        bang = gom.pivot(index="isco2", columns="sex", values="obs_value").fillna(0.0)
        bang["ty_trong_nu"] = bang["SEX_F"] / float(bang["SEX_F"].sum()) * 100.0
        bang["ty_trong_nam"] = bang["SEX_M"] / float(bang["SEX_M"].sum()) * 100.0

        thong_tin = df_nam.groupby("isco2", as_index=False).agg(Title=("Title", "first"), diem=("diem_phoi_nhiem_isco2", "mean"))
        bang = bang.reset_index().merge(thong_tin, on="isco2", how="inner")
        bang["lech_pct"] = bang["ty_trong_nu"] - bang["ty_trong_nam"] # lech diem phan tram, percentage point
        bang["dong_gop"] = (bang["lech_pct"] / 100.0) * bang["diem"]
        bang["nam"] = nam_cuoi
        bang["so_nuoc"] = int(len(nuoc_du))

        bang["abs_dong_gop"] = bang["dong_gop"].abs()
        ket_qua = bang.sort_values("abs_dong_gop", ascending=False).head(top_n)
        ket_qua = ket_qua.sort_values("lech_pct").drop(columns=["abs_dong_gop"])
        return ket_qua.reset_index(drop=True)


    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Gom nhom du lieu theo cac cot chi dinh va tinh thong ke mo ta.

        Tham so:
            theo: Danh sach ten cot dung de gom nhom.

        Tra ve:
            DataFrame moi dong la mot nhom kem cac cot thong ke mo ta.

        Ngoai le:
            LoiPhanTich: Khi danh sach cot phan nhom rong.
            ThieuCotError: Khi thieu cot can thiet.
        """
        cot_gia_tri = "diem_phoi_nhiem_isco2"
        ds_theo = [theo] if isinstance(theo, str) else list(theo)
        if not ds_theo:
            raise LoiPhanTich("Danh sach cot phan nhom 'theo' khong duoc rong.")
        cot_thieu = [c for c in [*ds_theo, cot_gia_tri] if c not in self.df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Thiếu cột dữ liệu: {', '.join(cot_thieu)}"
            )
        cot_thong_ke = [
            "so_quan_sat", "tong", "trung_binh",
            "do_lech_chuan", "nho_nhat", "lon_nhat",
        ]
        cot_ket_qua = [*ds_theo, *cot_thong_ke]
        if self.df.empty:
            return pd.DataFrame(columns=cot_ket_qua)
        ket_qua = (
            self.df.groupby(ds_theo, as_index=False, dropna=False)
            .agg(
                so_quan_sat=(cot_gia_tri, "count"),
                tong=(cot_gia_tri, "sum"),
                trung_binh=(cot_gia_tri, "mean"),
                do_lech_chuan=(cot_gia_tri, "std"),
                nho_nhat=(cot_gia_tri, "min"),
                lon_nhat=(cot_gia_tri, "max"),
            )
            .reset_index(drop=True)
        )
        return ket_qua[cot_ket_qua]

    def tra_loi(self) -> dict[str, object]:
        """Tong hop cac chi so ket luan chinh cua du an thanh tu dien phang.

        Tra ve:
            Tu dien gom cac khoa kieu int, float, str tra loi cau hoi phan tich.

        Ngoai le:
            LoiPhanTich: Khi khong the tinh cac chi so phan tich.
        """
        df_nuoc = self.thay_doi_theo_nuoc()
        so_nuoc = int(len(df_nuoc))
        thay_doi_tb = (
            round(float(df_nuoc["thay_doi"].mean()), 4)
            if not df_nuoc.empty else 0.0
        )

        df_gioi = self.chenh_lech_gioi()
        if not df_gioi.empty:
            df_gioi_cuoi = df_gioi[df_gioi["time"] == df_gioi["time"].max()]
            chenh_lech_gioi_tb = round(float(df_gioi_cuoi["chenh_lech"].mean()), 4)
        else:
            chenh_lech_gioi_tb = 0.0

        df_thu_nhap = self.theo_nhom_thu_nhap()
        if not df_thu_nhap.empty:
            nhom_thu_nhap_tang_manh = str(df_thu_nhap.iloc[0]["ma_thu_nhap"])
            muc_tang_nhom_thu_nhap = round(
                float(df_thu_nhap.iloc[0]["thay_doi_tb"]), 4
            )
        else:
            nhom_thu_nhap_tang_manh = "N/A"
            muc_tang_nhom_thu_nhap = 0.0

        if not df_nuoc.empty:
            top_kt, top_dg = self.top_nghe(top_n=1)
            nghe_diem_cao_nhat = (
                str(top_kt.iloc[0]["isco2"]) if not top_kt.empty else "N/A"
            )
            nghe_dong_gop_lon_nhat = (
                str(top_dg.iloc[0]["isco2"]) if not top_dg.empty else "N/A"
            )
        else:
            nghe_diem_cao_nhat = "N/A"
            nghe_dong_gop_lon_nhat = "N/A"

        return {
            "so_nuoc": so_nuoc,
            "thay_doi_tb": thay_doi_tb,
            "chenh_lech_gioi_tb": chenh_lech_gioi_tb,
            "nhom_thu_nhap_tang_manh": nhom_thu_nhap_tang_manh,
            "muc_tang_nhom_thu_nhap": muc_tang_nhom_thu_nhap,
            "nghe_diem_cao_nhat": nghe_diem_cao_nhat,
            "nghe_dong_gop_lon_nhat": nghe_dong_gop_lon_nhat,
        }

    def __len__(self):
        return self.df.shape[0]


    def __repr__(self):
        so_dong = len(self)
        so_nuoc = self.df["ref_area"].nunique(dropna=True)
        return f"{type(self).__name__}({so_dong} dong, {so_nuoc} nuoc)"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Gom nhom du lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiPhanTich: khi danh sach 'theo' rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    ds_theo = [theo] if isinstance(theo, str) else list(theo)
    if not ds_theo:
        raise LoiPhanTich("Danh sach cot phan nhom 'theo' khong duoc rong.")
    if df.empty:
        cot_thong_ke = [
            "so_quan_sat", "tong", "trung_binh",
            "do_lech_chuan", "nho_nhat", "lon_nhat",
        ]
        return pd.DataFrame(columns=[*ds_theo, *cot_thong_ke])
    return PhanTichPhoiNhiem(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tong hop cac chi so ket luan chinh cua du an.

    Tham so:
        df: Bang du lieu dau vao da chuan hoa.

    Tra ve:
        Tu dien gom cac khoa kieu int, float, str tra loi cau hoi phan tich.

    Ngoai le:
        LoiPhanTich: Khi bang dau vao rong hoac khong du du lieu phan tich.
    """
    return PhanTichPhoiNhiem(df).tra_loi()