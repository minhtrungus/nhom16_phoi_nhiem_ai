"""Đọc và kiểm tra cấu hình YAML của dự án."""

from pathlib import Path

import yaml


class LoiCauHinh(Exception):
    """Lỗi cấu hình dự án."""


class CauHinhDuAn:
    """Cấu hình dùng chung của dự án."""

    def __init__(self, du_lieu: dict, thu_muc_goc: Path):
        self._du_lieu = du_lieu
        self._thu_muc_goc = thu_muc_goc
        self._kiem_tra()

    @property
    def du_lieu(self) -> dict:
        """Lấy dữ liệu cấu hình."""
        return self._du_lieu

    @property
    def thu_muc_goc(self) -> Path:
        """Lấy thư mục gốc của dự án."""
        return self._thu_muc_goc

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinhDuAn":
        """Đọc YAML từ tệp."""
        tep_cau_hinh = Path(duong_dan)

        if not tep_cau_hinh.is_file():
            raise LoiCauHinh(f"Không có tệp YAML: {tep_cau_hinh}")

        try:
            with tep_cau_hinh.open(encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except Exception as loi:
            raise LoiCauHinh(f"Không đọc được tệp YAML: {tep_cau_hinh}") from loi

        return cls(du_lieu, tep_cau_hinh.parent)

    def duong_dan(self, ten: str | Path) -> Path:
        """Tạo đường dẫn đến một tệp trong dự án."""
        return self.thu_muc_goc / ten

    def _kiem_tra(self):
        """Kiểm tra các mục cấu hình chính."""
        if not isinstance(self.du_lieu, dict):
            raise LoiCauHinh("Nội dung YAML phải là một dictionary")

        cac_muc = [
            "duong_dan",
            "lam_sach",
            "phan_tich",
            "bieu_do",
            "thong_tin",
        ]

        for muc in cac_muc:
            if not isinstance(self.du_lieu.get(muc), dict):
                raise LoiCauHinh(f"Không có mục cấu hình: {muc}")

        nam_dau = self.du_lieu["lam_sach"].get("nam_bat_dau")
        nam_cuoi = self.du_lieu["lam_sach"].get("nam_ket_thuc")

        if (
            not isinstance(nam_dau, int)
            or not isinstance(nam_cuoi, int)
            or nam_dau > nam_cuoi
        ):
            raise LoiCauHinh(
                f"Năm bắt đầu và kết thúc không hợp lệ: {nam_dau} - {nam_cuoi}"
            )

        dpi = self.du_lieu["bieu_do"].get("dpi")

        if not isinstance(dpi, int) or dpi <= 150:
            raise LoiCauHinh(f"bieu_do.dpi phải là số nguyên lớn hơn 150: {dpi}")
