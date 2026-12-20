"""Chạy và điều phối các giai đoạn của dự án."""

import argparse
import json
import logging
import sys
import time
from pathlib import Path

import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))


from phoi_nhiem_ai.bieu_do import TrucQuanPhoiNhiem
from phoi_nhiem_ai.cau_hinh import CauHinhDuAn, LoiCauHinh
from phoi_nhiem_ai.lam_sach import BoLamSach, BoNoiDuLieu
from phoi_nhiem_ai.lop_co_so import LoiDuLieu
from phoi_nhiem_ai.phan_tich import PhanTichPhoiNhiem, tra_loi_cau_hoi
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
        self.so_dong_tho: int | None = None
        self.so_dong_sach: int | None = None
        self.thong_ke_lam_sach: dict[str, int] = {}
        self.ket_qua: dict[str, int | float | str] = {}
        self.ds_bang: list[str] = []
        self.ds_hinh: list[str] = []
        self._bat_dau = time.perf_counter()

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
        LOGGER.info(
            "nap: đối soát: %s",
            bo_noi.bang_doi_soat.to_dict("records"),
        )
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
        self.so_dong_tho = so_dong_vao
        self.so_dong_sach = len(self.bang_sach)
        self.thong_ke_lam_sach = bo_lam_sach.thong_ke(
            self.bang_noi, self.bang_sach
        )

        self._ghi_log("lam-sach", so_dong_vao, len(self.bang_sach))

    def _chay_phan_tich(self) -> None:
        """Phân tích bảng sạch và ghi các bảng kết quả."""

        tep_vao = self._lay_duong_dan("du_lieu_sach")
        if self.bang_sach is None:
            self.bang_sach = self._doc_csv(tep_vao)

        if self.so_dong_tho is None:
            try:
                bang_noi = self.bang_noi
                if bang_noi is None:
                    bang_noi = self._doc_csv(self._lay_duong_dan("du_lieu_noi"))
                self.so_dong_tho = len(bang_noi)
                self.thong_ke_lam_sach = BoLamSach(self.cau_hinh).thong_ke(bang_noi, self.bang_sach)
            except LoiDuLieu as loi:
                raise LoiDuLieu(f"Không tính được thống kê làm sạch từ tệp {tep_vao}: {loi}") from loi

        self.so_dong_sach = len(self.bang_sach)

        try:
            phan_tich = PhanTichPhoiNhiem(self.bang_sach, self.cau_hinh)
            top_ky_thuat, top_dong_gop = phan_tich.top_nghe()
            cac_bang = {
                "thay_doi_theo_nuoc": phan_tich.thay_doi_theo_nuoc(),
                "chenh_lech_gioi": phan_tich.chenh_lech_gioi(),
                "theo_nhom_thu_nhap": phan_tich.theo_nhom_thu_nhap(),
                "top_nghe_ky_thuat": top_ky_thuat,
                "top_nghe_dong_gop": top_dong_gop,
            }
            self.ket_qua = tra_loi_cau_hoi(self.bang_sach)
        except (LoiDuLieu, ValueError, KeyError, TypeError) as loi:
            raise LoiDuLieu(f"Lỗi phân tích tệp {tep_vao}: {loi}") from loi

        thu_muc_bang = self._lay_duong_dan("thu_muc_ket_qua") / "bang"
        self.ds_bang = []
        for ten, bang in cac_bang.items():
            duong_dan = thu_muc_bang / f"{ten}.csv"
            self._ghi_csv(bang, duong_dan)
            self.ds_bang.append(self._duong_dan_tuong_doi(duong_dan))

        self._ghi_log("phan-tich", len(self.bang_sach), len(self.bang_sach))
        LOGGER.info(
            "phan-tich: vào=%d dòng, tạo=%d bảng, loại=0",
            len(self.bang_sach),
            len(self.ds_bang),
        )
        self._dung_va_ghi_tom_tat()

    def _chay_bieu_do(self) -> None:
        """Vẽ và ghi các biểu đồ kết quả."""

        tep_vao = self._lay_duong_dan("du_lieu_sach")
        if self.bang_sach is None:
            self.bang_sach = self._doc_csv(tep_vao)

        thu_muc_hinh = self._lay_duong_dan("thu_muc_ket_qua") / "hinh"
        try:
            phan_tich = PhanTichPhoiNhiem(self.bang_sach, self.cau_hinh)
            truc_quan = TrucQuanPhoiNhiem(phan_tich)
            ds_hinh = truc_quan.ve_tat_ca(thu_muc_hinh)
        except (LoiDuLieu, ValueError, KeyError, TypeError) as loi:
            raise LoiDuLieu(f"Lỗi vẽ biểu đồ từ tệp {tep_vao}: {loi}") from loi

        self.ds_hinh = [self._duong_dan_tuong_doi(Path(p)) for p in ds_hinh]
        self._ghi_log("bieu-do", len(self.bang_sach), len(self.bang_sach))
        LOGGER.info(
            "bieu-do: vào=%d dòng, tạo=%d biểu đồ, loại=0",
            len(self.bang_sach),
            len(self.ds_hinh),
        )
        self._dung_va_ghi_tom_tat()

    def _duong_dan_tuong_doi(self, duong_dan: Path) -> str:
        """Đổi đường dẫn thành dạng tương đối từ thư mục gốc dự án."""

        try:
            return duong_dan.resolve().relative_to(self.cau_hinh.thu_muc_goc.resolve()).as_posix()
        except ValueError:
            return duong_dan.as_posix()

    def _dung_va_ghi_tom_tat(self) -> Path:
        """Dựng đủ các khóa mục 5.4 rồi ghi ket_qua/tom_tat.json."""

        thu_muc_ket_qua = self._lay_duong_dan("thu_muc_ket_qua")
        tep_cu = thu_muc_ket_qua / "tom_tat.json"
        du_lieu_cu: dict = {}
        if tep_cu.is_file():
            try:
                with tep_cu.open(encoding="utf-8") as tep:
                    du_lieu_cu = json.load(tep)
            except (OSError, json.JSONDecodeError):
                du_lieu_cu = {}

        if not self.ket_qua:
            self.ket_qua = du_lieu_cu.get("ket_qua", {})
        if not self.ds_bang:
            self.ds_bang = du_lieu_cu.get("bang", [])
        if self.so_dong_tho is None:
            self.so_dong_tho = int(du_lieu_cu.get("so_dong_tho", 0))
        if self.so_dong_sach is None:
            self.so_dong_sach = (
                len(self.bang_sach) if self.bang_sach is not None else 0
            )
        if not self.thong_ke_lam_sach:
            self.thong_ke_lam_sach = du_lieu_cu.get(
                "thong_ke_lam_sach",
                {
                    "gia_tri_thieu": 0,
                    "ban_ghi_trung": 0,
                    "kieu_sai": 0,
                    "danh_muc_chuan_hoa": 0,
                },
            )

        thong_tin = self.cau_hinh.du_lieu["thong_tin"]
        duong_dan = self.cau_hinh.du_lieu["duong_dan"]
        thanh_vien = [
            str(thanh).split(" - ")[0].strip()
            for thanh in thong_tin["thanh_vien"]
        ]

        tom_tat = {
            "nhom": str(thong_tin["nhom"]),
            "thanh_vien": thanh_vien,
            "cau_hoi": thong_tin["cau_hoi"],
            "nguon_du_lieu": [
                {
                    "ten": "ILOSTAT",
                    "loai": "csv",
                    "duong_dan": duong_dan["ilostat"],
                },
                {
                    "ten": "ILO-NASK",
                    "loai": "xlsx",
                    "duong_dan": duong_dan["diem_phoi_nhiem"],
                },
                {
                    "ten": "World Bank",
                    "loai": "json",
                    "duong_dan": duong_dan["quoc_gia"],
                },
            ],
            "so_dong_tho": int(self.so_dong_tho),
            "so_dong_sach": int(self.so_dong_sach),
            "thong_ke_lam_sach": self.thong_ke_lam_sach,
            "ket_qua": self.ket_qua,
            "hinh": (
                list(self.ds_hinh)
                if self.ds_hinh
                else du_lieu_cu.get("hinh", [])
            ),
            "bang": list(self.ds_bang),
            "seed": int(self.cau_hinh.du_lieu["phan_tich"]["seed"]),
            "phien_ban_python": sys.version.split()[0],
            "thoi_gian_chay_giay": round(
                time.perf_counter() - self._bat_dau, 2
            ),
        }
        return self.ghi_tom_tat(tom_tat)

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
        filemode="w",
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
