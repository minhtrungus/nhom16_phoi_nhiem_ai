"""Nối và làm sạch dữ liệu."""

import pandas as pd

from .nap import NguonILOSTAT, NguonDiemPhoiNhiem, NguonWorldBank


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

        # Chuẩn hóa tên quốc gia 2 bảng
        ket_qua["ref_area"] = ket_qua["ref_area"].astype("string").str.strip()
        wb = df_world_bank[["name", "ma_vung", "ma_thu_nhap"]].copy()
        wb["name"] = wb["name"].astype("string").str.strip()

        # Nối thông tin quốc gia theo tên (ILOSTAT.ref_area = tên, WB.name = tên)
        ket_qua = ket_qua.merge(
            wb,
            left_on="ref_area",
            right_on="name",
            how="left",
            validate="many_to_one",
        ).drop(columns=["name"])

        return ket_qua[
            [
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
        ]

    @property
    def bang_doi_soat(self) -> pd.DataFrame:
        """Trả về bảng đối soát giữa các nguồn dữ liệu.

        Tham so:
            Khong co

        Tra ve:
            DataFrame đối soát giữa các nguồn dữ liệu

        Ngoai le:
            LoiDuLieu: khi có lỗi trong quá trình nạp dữ liệu.
        """
        df_ilostat = self.ilostat.nap()
        df_diem = self.diem_phoi_nhiem.nap()
        df_world_bank = self.world_bank.nap()

        # Tạo bảng đối soát
        bang_doi_soat = pd.DataFrame(
            {
                "nguon": ["ILOSTAT", "DiemPhoiNhiem", "WorldBank"],
                "so_dong": [len(df_ilostat), len(df_diem), len(df_world_bank)],
                "so_cot": [
                    len(df_ilostat.columns),
                    len(df_diem.columns),
                    len(df_world_bank.columns),
                ],
            }
        )

        return bang_doi_soat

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
    """Làm sạch bảng dữ liệu."""


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng dữ liệu."""
    raise NotImplementedError


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê kết quả làm sạch."""
    raise NotImplementedError
