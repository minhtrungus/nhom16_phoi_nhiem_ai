"""Nối và làm sạch dữ liệu."""

import logging

import pandas as pd

from .nap import NguonILOSTAT, NguonDiemPhoiNhiem, NguonWorldBank
from .cau_hinh import CauHinhDuAn
from .lop_co_so import BangRongError, LoiDuLieu, NguonDuLieu

LOGGER = logging.getLogger(__name__)


class BoNoiDuLieu:
    """Nối dữ liệu từ các nguồn khác nhau."""

    def __init__(
        self,
        ilostat: NguonILOSTAT,
        diem_phoi_nhiem: NguonDiemPhoiNhiem,
        world_bank: NguonWorldBank,
    ) -> None:
        """Khởi tạo bộ nạp dữ liệu.

        Tham so:
            ilostat: Nguồn dữ liệu ILOSTAT
            diem: Nguồn dữ liệu điểm phơi nhiễm
            world_bank: Nguồn dữ liệu World Bank

        Tra ve:
            Khong có
        """
        self.ilostat = ilostat
        self.diem_phoi_nhiem = diem_phoi_nhiem
        self.world_bank = world_bank
        self._bang_doi_soat: pd.DataFrame | None = None

    def noi(self) -> pd.DataFrame:
        """Nạp và nối ba nguồn dữ liệu."""
        df_ilostat = self.ilostat.nap().copy()
        df_diem = self.diem_phoi_nhiem.nap().copy()
        df_world_bank = self.world_bank.nap().copy()

        # Nối điểm phơi nhiễm theo mã nghề isco2.
        ket_qua = df_ilostat.merge(
            df_diem,
            on="isco2",
            how="left",
            validate="many_to_one",
        )

        ket_qua["ref_area"] = ket_qua["ref_area"].astype("string").str.strip()

        wb = df_world_bank[["ref_area", "name", "ma_vung", "ma_thu_nhap"]].copy()

        wb = wb.rename(columns={"ref_area": "ma_quoc_gia"})
        wb["name"] = wb["name"].astype("string").str.strip()

        # Nối ILOSTAT với World Bank theo tên quốc gia
        ket_qua = ket_qua.merge(
            wb,
            left_on="ref_area",
            right_on="name",
            how="left",
            validate="many_to_one",
        )

        ket_qua = (ket_qua.drop(columns=["ref_area", "name"]).rename(columns={"ma_quoc_gia": "ref_area"}))

        self._bang_doi_soat = self._tao_bang_doi_soat(
            df_ilostat, df_diem, df_world_bank
        )
        LOGGER.info(
            "nap: so dong khoa khong khop nghe=%d, quoc gia=%d",
            int(self._bang_doi_soat.loc[0, "so_dong_khoa_khong_khop"]),
            int(self._bang_doi_soat.loc[2, "so_dong_khoa_khong_khop"]),
        )

        return ket_qua[
            [
                "ref_area",
                "source",
                "sex",
                "isco2",
                "Title",
                "time",
                "obs_value",
                "diem_phoi_nhiem_isco2",
                "ma_vung",
                "ma_thu_nhap",
            ]
        ]

    @staticmethod
    def _tao_bang_doi_soat(
        df_ilostat: pd.DataFrame,
        df_diem: pd.DataFrame,
        df_world_bank: pd.DataFrame,
    ) -> pd.DataFrame:
        """Tạo bảng đối soát số dòng, số cột và số dòng khóa không khớp."""
        isco_ilostat = df_ilostat["isco2"].astype("string").str.strip()
        isco_diem = df_diem["isco2"].astype("string").str.strip()
        ten_ilostat = df_ilostat["ref_area"].astype("string").str.strip()
        ten_wb = df_world_bank["name"].astype("string").str.strip()

        khong_khop_nghe = int((~isco_ilostat.isin(isco_diem)).sum())
        khong_khop_quoc_gia = int((~ten_ilostat.isin(ten_wb)).sum())

        return pd.DataFrame(
            {
                "nguon": ["ILOSTAT", "DiemPhoiNhiem", "WorldBank"],
                "so_dong": [len(df_ilostat), len(df_diem), len(df_world_bank)],
                "so_cot": [
                    len(df_ilostat.columns),
                    len(df_diem.columns),
                    len(df_world_bank.columns),
                ],
                "so_dong_khoa_khong_khop": [
                    khong_khop_nghe,
                    0,
                    khong_khop_quoc_gia,
                ],
            }
        )

    @property
    def bang_doi_soat(self) -> pd.DataFrame:
        """Trả về bảng đối soát giữa các nguồn dữ liệu.

        Tham so:
            Khong co

        Tra ve:
            DataFrame đối soát số dòng, số cột và khóa không khớp.

        Ngoai le:
            LoiDuLieu: khi có lỗi trong quá trình nạp dữ liệu.
        """
        if self._bang_doi_soat is None:
            df_ilostat = self.ilostat.nap()
            df_diem = self.diem_phoi_nhiem.nap()
            df_world_bank = self.world_bank.nap()
            self._bang_doi_soat = self._tao_bang_doi_soat(
                df_ilostat, df_diem, df_world_bank
            )
        return self._bang_doi_soat

    def __len__(self) -> int:
        """Trả về số lượng dòng dữ liệu hợp nhất.

        Tham so:
            Khong co

        Tra ve:
            Số lượng dòng dữ liệu hợp nhất

        Ngoai le:
            LoiDuLieu: khi có lỗi trong quá trình nạp dữ liệu.
        """
        return len(self.noi())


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
        LOGGER.info(
            "Lam_sach: vao %d dong, ra %d dong, loai %d dong",
            so_vao,
            len(df),
            so_vao - len(df),
        )
        return df.reset_index(drop=True)

    def _cac_buoc(self) -> list:
        """Các bước làm sạch theo đúng thứ tự chạy"""
        return [
            ("sua_kieu", self._sua_kieu),
            ("chuan_hoa_danh_muc", self._chuan_hoa_danh_muc),
            ("bo_trung", self._bo_trung),
            ("xu_ly_thieu", self._xu_ly_thieu),
        ]

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiểm tra: bảng rỗng, thiếu cột, cột toàn giá trị thiếu"""
        if df.empty:
            raise BangRongError("Bang dau vao khong co dong nao")
        cot = self._cfg["cot_bat_buoc"]["bang_noi"]
        NguonDuLieu.kiem_tra_cot(df, cot)
        for ten in cot:
            if df[ten].isna().all():
                raise LoiDuLieu(f"Cot {ten} toan gia tri thieu.")

    def _sua_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Sửa kiểu các giá trị trong cột cho chuẩn"""
        for cot in self._cfg["cot_so"]:
            df[cot] = pd.to_numeric(df[cot], errors="coerce")
        df["isco2"] = (
            df["isco2"].astype("string").str.strip().str.removesuffix(".0").str.zfill(2)
        )
        return df

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo khoang trang thua o cot danh muc; doi nhan gioi sang SEX_T/SEX_M/SEX_F"""
        for cot in self._cfg["cot_danh_muc"]:
            df[cot] = (
                df[cot].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
            )
        gioi = df["sex"].str.upper()
        df["sex"] = gioi.map(self._cfg["anh_xa_gioi"]).fillna(gioi)
        return df

    def _bo_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bỏ các quan sát trùng trogn DataFrame"""
        return df.drop_duplicates()

    def _xu_ly_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly gia tri thieu"""
        giu = df["obs_value"] >= 0
        for cot in self._cfg["bo_dong_neu_thieu"]:
            giu = giu & df[cot].notna()
        df = df[giu].copy()
        df["time"] = df["time"].astype("int64")
        return df

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Đếm số ô, số dòng đã xử lý theo bốn loại khuyết tâm
        Tham so:
            truoc: bảng trước khi làm sạch
            sau: ket_qua cua lam_sach(truoc)

        Tra ve:
            Từ điển đúng 4 khóa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa

        Ngoai le:
            LoiDuLieu: khi 'sau' không là ket qua làm sạch của 'truoc'
        """
        b1 = self._sua_kieu(truoc.copy())
        kieu_sai = sum(
            int((truoc[c].notna() & b1[c].isna()).sum()) for c in self._cfg["cot_so"]
        )
        b2 = self._chuan_hoa_danh_muc(b1.copy())
        danh_muc = sum(
            int(self._o_doi(b1[c], b2[c]).sum()) for c in self._cfg["cot_danh_muc"]
        )
        b3 = self._bo_trung(b2)
        b4 = self._xu_ly_thieu(b3)
        if not b4.reset_index(drop=True).equals(
            sau.reset_index(drop=True)
        ):
            raise LoiDuLieu("'sau' khong phai ket qua lam sach cua 'truoc'")
        return {
            "gia_tri_thieu": len(b3) - len(b4),
            "ban_ghi_trung": len(b2) - len(b3),
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc,
        }

    @staticmethod
    def _o_doi(truoc: pd.Series, sau: pd.Series) -> pd.Series:
        """Danh dau o co gia tri khac nhau; hai o cung thieu thi coi la giong nhau."""
        return truoc.astype("string").fillna("<thieu>") != sau.astype("string").fillna(
            "<thieu>"
        )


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
    """Thong ke ket qua lam sach.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: ket qua cua lam_sach(truoc).

    Tra ve:
        Tu dien 4 khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        LoiDuLieu: khi `sau` khong phai ket qua lam sach cua `truoc`.
    """
    return BoLamSach().thong_ke(truoc, sau)
