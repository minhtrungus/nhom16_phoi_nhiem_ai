"""Chạy và điều phối các giai đoạn của dự án."""

import argparse
import json
import logging
import sys
from pathlib import Path

import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from phoi_nhiem_ai.cau_hinh import CauHinhDuAn, LoiCauHinh
from phoi_nhiem_ai.lam_sach import BoLamSach, BoNoiDuLieu
from phoi_nhiem_ai.lop_co_so import LoiDuLieu
from phoi_nhiem_ai.nap import (
    BoTaiDuLieu,
    NguonDiemPhoiNhiem,
    NguonILOSTAT,
    NguonWorldBank,
)


LOGGER = logging.getLogger(__name__)


def _tham_so() -> argparse.Namespace:
    """Đọc tham số dòng lệnh."""

    parser = argparse.ArgumentParser(description="Pipeline phơi nhiễm GenAI")
    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        required=True,
    )
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return parser.parse_args()


class DieuPhoi:
    """Chạy các giai đoạn, ghi nhật ký và ghi kết quả ra đĩa."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khởi tạo bộ điều phối với cấu hình dự án."""

        self.cau_hinh = cau_hinh
        self.bang_noi = None
        self.bang_sach = None

    def chay(self, giai_doan: str) -> None:
        """Chạy một giai đoạn hoặc toàn bộ pipeline."""

        if giai_doan == "tat-ca":
            cac_giai_doan = ["nap", "lam-sach", "phan-tich", "bieu-do"]
        else:
            cac_giai_doan = [giai_doan]

        for ten in cac_giai_doan:
            LOGGER.info("Bắt đầu giai đoạn %s", ten)

            if ten == "nap":
                self._chay_nap()
            elif ten == "lam-sach":
                self._chay_lam_sach()
            elif ten == "phan-tich":
                self._chay_phan_tich()
            elif ten == "bieu-do":
                self._chay_bieu_do()
            else:
                raise LoiCauHinh(f"Giai đoạn không hợp lệ: {ten}")

            print(f"[xong] {ten}")

    def _chay_nap(self) -> None:
        """Nạp ba nguồn, nối dữ liệu và ghi bảng vào data/interim."""

        bo_tai = BoTaiDuLieu(self.cau_hinh)

        tep_ilostat = bo_tai.lay_tep("ilostat")
        tep_diem = bo_tai.lay_tep("diem_phoi_nhiem")
        tep_quoc_gia = bo_tai.lay_tep("quoc_gia")

        nguon_ilostat = NguonILOSTAT(tep_ilostat, self.cau_hinh)
        nguon_diem = NguonDiemPhoiNhiem(tep_diem, self.cau_hinh)
        nguon_quoc_gia = NguonWorldBank(tep_quoc_gia, self.cau_hinh)

        bo_noi = BoNoiDuLieu(
            nguon_ilostat,
            nguon_diem,
            nguon_quoc_gia,
        )
        self.bang_noi = bo_noi.noi()
        so_dong_vao = len(self.bang_noi)

        tep_ra = self._lay_duong_dan("du_lieu_noi")
        self._ghi_csv(self.bang_noi, tep_ra)
        self._ghi_log("nap", so_dong_vao, len(self.bang_noi))

    def _chay_lam_sach(self) -> None:
        """Làm sạch bảng đã nối và ghi vào data/processed."""

        tep_vao = self._lay_duong_dan("du_lieu_noi")

        if self.bang_noi is None:
            self.bang_noi = self._doc_csv(tep_vao)

        bo_lam_sach = BoLamSach(self.cau_hinh)
        so_dong_vao = len(self.bang_noi)

        try:
            self.bang_sach = bo_lam_sach.lam_sach(self.bang_noi)
        except LoiDuLieu as loi:
            raise LoiDuLieu(f"Lỗi trong tệp {tep_vao}: {loi}") from loi

        tep_ra = self._lay_duong_dan("du_lieu_sach")
        self._ghi_csv(self.bang_sach, tep_ra)

        self._ghi_log("lam-sach", so_dong_vao, len(self.bang_sach))

    def _chay_phan_tich(self) -> None:
        """Phân tích bảng sạch và ghi các bảng kết quả."""

        raise LoiDuLieu(
            "Giai đoạn phân tích chưa hoàn thành. Cần cac_bang() và tra_loi_cau_hoi()."
        )

    def _chay_bieu_do(self) -> None:
        """Vẽ và ghi các biểu đồ kết quả."""

        raise LoiDuLieu("Giai đoạn biểu đồ chưa hoàn thành. Cần ve_bieu_do().")

    def ghi_tom_tat(self, ket_qua: dict) -> Path:
        """Ghi kết quả vào ket_qua/tom_tat.json bằng UTF-8."""

        thu_muc_ket_qua = self._lay_duong_dan("thu_muc_ket_qua")
        tep_ra = thu_muc_ket_qua / "tom_tat.json"
        tep_ra.parent.mkdir(parents=True, exist_ok=True)

        try:
            with tep_ra.open("w", encoding="utf-8") as tep:
                json.dump(
                    ket_qua,
                    tep,
                    ensure_ascii=False,
                    indent=2,
                )
        except (OSError, TypeError) as loi:
            raise LoiDuLieu(f"Không ghi được tệp {tep_ra}: {loi}") from loi

        return tep_ra

    def _lay_duong_dan(self, khoa: str) -> Path:
        """Lấy một đường dẫn từ cấu hình dự án."""

        try:
            ten_duong_dan = self.cau_hinh.du_lieu["duong_dan"][khoa]
        except KeyError as loi:
            raise LoiCauHinh(f"Thiếu cấu hình duong_dan.{khoa}") from loi

        return self.cau_hinh.duong_dan(ten_duong_dan)

    @staticmethod
    def _doc_csv(duong_dan: Path) -> pd.DataFrame:
        """Đọc tệp CSV và chuyển lỗi thành LoiDuLieu."""

        try:
            return pd.read_csv(
                duong_dan,
                dtype={"isco2": str},
            )
        except FileNotFoundError as loi:
            raise LoiDuLieu(f"Không tìm thấy tệp: {duong_dan}") from loi
        except pd.errors.EmptyDataError as loi:
            raise LoiDuLieu(f"Tệp dữ liệu rỗng: {duong_dan}") from loi

    @staticmethod
    def _ghi_csv(bang: pd.DataFrame, duong_dan: Path) -> None:
        """Ghi một DataFrame thành tệp CSV."""

        try:
            duong_dan.parent.mkdir(parents=True, exist_ok=True)
            bang.to_csv(
                duong_dan,
                index=False,
                encoding="utf-8",
            )
        except OSError as loi:
            raise LoiDuLieu(f"Không ghi được tệp {duong_dan}: {loi}") from loi

    @staticmethod
    def _ghi_log(
        giai_doan: str,
        so_dong_vao: int,
        so_dong_ra: int,
    ) -> None:
        """Ghi số dòng vào, ra và bị loại của một giai đoạn."""

        so_dong_loai = so_dong_vao - so_dong_ra

        LOGGER.info(
            "%s: vào=%d, ra=%d, loại=%d",
            giai_doan,
            so_dong_vao,
            so_dong_ra,
            so_dong_loai,
        )


def _cau_hinh_logging(cau_hinh: CauHinhDuAn) -> None:
    """Cấu hình tệp nhật ký của chương trình."""

    try:
        ten_tep = cau_hinh.du_lieu["duong_dan"]["tep_nhat_ky"]
    except KeyError as loi:
        raise LoiCauHinh("Thiếu cấu hình duong_dan.tep_nhat_ky") from loi

    tep_nhat_ky = cau_hinh.duong_dan(ten_tep)
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=tep_nhat_ky,
        level=logging.INFO,
        encoding="utf-8",
        format="%(asctime)s %(levelname)s: %(message)s",
    )


def main() -> int:
    """Đọc cấu hình, chạy pipeline và trả mã thoát."""

    tham_so = _tham_so()

    try:
        cau_hinh = CauHinhDuAn.tu_tep(tham_so.cau_hinh)
        _cau_hinh_logging(cau_hinh)

        dieu_phoi = DieuPhoi(cau_hinh)
        dieu_phoi.chay(tham_so.giai_doan)

        return 0

    except (LoiDuLieu, LoiCauHinh) as loi:
        print(f"[lỗi] {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
