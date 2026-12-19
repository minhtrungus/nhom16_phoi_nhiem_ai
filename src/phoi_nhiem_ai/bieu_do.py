"""Vẽ biểu đồ kết quả."""

from pathlib import Path
import pandas as pd
from .phan_tich import PhanTichPhoiNhiem, tong_hop, tra_loi_cau_hoi


class TrucQuanPhoiNhiem:
    """Ve va xuat cac bieu do phoi nhiem AI ra file PNG tu ket qua phan tich.

    Lop ap dung quan he chua (composition): nhan mot doi tuong PhanTichPhoiNhiem
    va chi goi cac phuong thuc phan tich co san de tao bieu do.
    """

    def __init__(self, phan_tich: PhanTichPhoiNhiem, dpi: int | None = None) -> None:
        """Khoi tao bo truc quan hoa ket qua phoi nhiem AI.

        Tham so:
            phan_tich: Doi tuong PhanTichPhoiNhiem da duoc khoi tao hop le.
            dpi: Do phan giai anh PNG ghi de (neu None se doc tu cau hinh).

        Tra ve:
            None.

        Ngoai le:
            TypeError: Khi phan_tich khong phai la doi tuong PhanTichPhoiNhiem.
            ValueError: Khi dpi truyen vao khong phai so nguyen >= 150.
        """
        if not isinstance(phan_tich, PhanTichPhoiNhiem):
            raise TypeError("phan_tich phai la mot doi tuong PhanTichPhoiNhiem.")
        if dpi is not None and (
            not isinstance(dpi, int) or dpi < 150
        ):
            raise ValueError("dpi phai la so nguyen >= 150.")
        self.phan_tich = phan_tich
        self._dpi = dpi


    @property
    def dpi(self) -> int:
        """Tra ve do phan giai anh PNG (>= 150), uu tien gia tri ghi de
        hoac doc tu cau hinh (mac dinh 150 neu khong co cau hinh).

        Tra ve:
            So nguyen do phan giai DPI (>= 150).

        Ngoai le:
            ValueError: Khi dpi trong cau hinh nho hon 150 hoac sai kieu.
        """
        if self._dpi is not None:
            return self._dpi

        cau_hinh = self.phan_tich.cau_hinh
        if cau_hinh is not None:
            # Sua "bieu_do" dung voi ten khoa chua 'dpi' trong file cau hinh cua ban
            gia_tri = cau_hinh.du_lieu.get("bieu_do", {}).get("dpi", 150)
        else:
            gia_tri = 150

        if not isinstance(gia_tri, int) or gia_tri < 150:
            raise ValueError(
                f"dpi trong cau hinh phai la so nguyen >= 150, nhan {gia_tri}."
            )
        return gia_tri


    def ve_nhom_thu_nhap(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do cot thay doi diem phoi nhiem AI trung binh theo nhom thu nhap.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('nhom_thu_nhap.png').

        Ngoai le:
            ValueError: Khi bang ket qua nhom thu nhap rong sau khi loc NaN.
        """
        import matplotlib.pyplot as plt

        df_tn = self.phan_tich.theo_nhom_thu_nhap().dropna(subset=["ma_thu_nhap", "thay_doi_tb"])
        if df_tn.empty:
            raise ValueError("Khong co du lieu nhom thu nhap de ve bieu do.")

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "nhom_thu_nhap.png"

        fig, ax = plt.subplots(figsize=(8, 5))
        try:
            nhan_x = df_tn["ma_thu_nhap"].astype(str)
            gia_tri = df_tn["thay_doi_tb"]

            cot = ax.bar(nhan_x, gia_tri, color="#2563EB", label="Thay đổi trung bình")
            ax.bar_label(cot, fmt="%+.4f", padding=3, fontsize=9)
            ax.axhline(0.0, color="#374151", linewidth=1.0, linestyle="--", label="Mốc 0")

            y_min = min(0.0, float(gia_tri.min()))
            y_max = max(0.0, float(gia_tri.max()))
            dem = (y_max - y_min) * 0.25
            if dem == 0:
                ax.set_ylim(-0.01, 0.01)
            else:
                if y_min < 0:
                    y_min -= dem
                if y_max > 0:
                    y_max += dem
                ax.set_ylim(y_min, y_max)

            ax.set_xlabel("Nhóm thu nhập (mã World Bank)")
            ax.set_ylabel("Thay đổi điểm phơi nhiễm AI (điểm, thang 0-1)")
            ax.set_title("Thay đổi điểm phơi nhiễm AI trung bình theo nhóm thu nhập")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.legend()

            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan


    def ve_diem_theo_nhom_tn_theo_nam(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do duong diem phoi nhiem AI tung nam cua 4 nhom thu nhap.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('diem_theo_nhom_tn_theo_nam.png').

        Ngoai le:
            ValueError: Khi khong co du lieu hop le de ve bieu do.
        """
        import matplotlib.pyplot as plt

        df = self.phan_tich.df
        ds_nuoc = self.phan_tich.thay_doi_theo_nuoc()["ref_area"]
        dieu_kien = (df["sex"] == "SEX_T") & df["ref_area"].isin(ds_nuoc)
        df_loc = df[dieu_kien].dropna(subset=["ref_area", "ma_thu_nhap", "time", "obs_value", "diem_phoi_nhiem_isco2"])
        if df_loc.empty:
            raise ValueError("Khong co du lieu diem theo nam cho cac nhom thu nhap.")

        bang_nuoc = PhanTichPhoiNhiem.tinh_diem_theo_nhom(df_loc, ["ref_area", "ma_thu_nhap", "time"])
        bang_nam = bang_nuoc.groupby(["ma_thu_nhap", "time"], as_index=False)["diem"].mean()
        bang_nam = bang_nam.dropna(subset=["diem"]).sort_values(["ma_thu_nhap", "time"])
        if bang_nam.empty:
            raise ValueError("Khong tinh duoc diem trung binh theo nam cho cac nhom thu nhap.")

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "diem_theo_nhom_tn_theo_nam.png"

        fig, ax = plt.subplots(figsize=(9, 5))
        try:
            bang_mau = {"HIC": "#2563EB", "UMC": "#059669", "LMC": "#D97706", "LIC": "#DC2626"}
            for ma, nhom in bang_nam.groupby("ma_thu_nhap"):
                ma_str = str(ma)
                mau = bang_mau.get(ma_str, "#6B7280")
                ax.plot(nhom["time"].astype(int), nhom["diem"], marker="o", linewidth=2.0, color=mau, label=ma_str)

            y_min = float(bang_nam["diem"].min())
            y_max = float(bang_nam["diem"].max())
            dem = (y_max - y_min) * 0.15
            if dem == 0:
                y_duoi = max(0.0, y_min - 0.01)
                y_tren = y_max + 0.01
            else:
                y_duoi = max(0.0, y_min - dem)
                y_tren = y_max + dem
            ax.set_ylim(y_duoi, y_tren)

            if y_duoi > 0:
                nhan_y = "Điểm phơi nhiễm AI TB"
            else:
                nhan_y = "Điểm phơi nhiễm AI TB"

            ds_nam = sorted(bang_nam["time"].astype(int).unique())
            ax.set_xticks(ds_nam)
            ax.set_xlabel("Năm")
            ax.set_ylabel(nhan_y)
            ax.set_title("Điểm phơi nhiễm AI trung bình từng năm theo 4 nhóm thu nhập")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.legend(title="Nhóm thu nhập")

            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan


    def ve_chenh_lech_gioi(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do 2 duong diem phoi nhiem AI cua Nam va Nu qua cac nam.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('phoi_nhiem_nam_nu.png').

        Ngoai le:
            ValueError: Khi bang chenh lech gioi rong sau khi loc NaN.
        """
        import matplotlib.pyplot as plt

        cot_nam = "diem_SEX_M"
        cot_nu = "diem_SEX_F"

        df_gioi = self.phan_tich.chenh_lech_gioi().dropna(subset=["time", cot_nam, cot_nu])
        if df_gioi.empty:
            raise ValueError("Khong co du lieu Nam/Nu de ve bieu do.")

        bang_nam = df_gioi.groupby("time", as_index=False)[[cot_nam, cot_nu]].mean().sort_values("time")
        nam = bang_nam["time"].astype(int)
        diem_nam = bang_nam[cot_nam]
        diem_nu = bang_nam[cot_nu]

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "chenh_lech_gioi.png"

        nam_dau = int(nam.min())
        nam_cuoi = int(nam.max())
        if nam_dau == nam_cuoi:
            tieu_de = f"Điểm phơi nhiễm AI trung bình của Nam và Nữ ({nam_dau})"
        else:
            tieu_de = f"Điểm phơi nhiễm AI trung bình của Nam và Nữ ({nam_dau}-{nam_cuoi})"

        fig, ax = plt.subplots(figsize=(8, 5))
        try:
            ax.plot(nam, diem_nu, marker="o", linewidth=2.0, color="#DC2626", label="Nữ")
            ax.plot(nam, diem_nam, marker="s", linewidth=2.0, color="#2563EB", label="Nam")

            for x, y_nu, y_nam in zip(nam, diem_nu, diem_nam):
                if y_nu >= y_nam:
                    ax.annotate(f"{y_nu:.4f}", (x, y_nu), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#DC2626")
                    ax.annotate(f"{y_nam:.4f}", (x, y_nam), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8, color="#2563EB")
                else:
                    ax.annotate(f"{y_nu:.4f}", (x, y_nu), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8, color="#DC2626")
                    ax.annotate(f"{y_nam:.4f}", (x, y_nam), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#2563EB")

            y_min = min(float(diem_nam.min()), float(diem_nu.min()))
            y_max = max(float(diem_nam.max()), float(diem_nu.max()))
            dem = (y_max - y_min) * 0.25
            if dem == 0:
                y_duoi = max(0.0, y_min - 0.01)
                y_tren = y_max + 0.01
            else:
                y_duoi = max(0.0, y_min - dem)
                y_tren = y_max + dem
            ax.set_ylim(y_duoi, y_tren)

            nhan_y = "Điểm phơi nhiễm AI TB"
            ax.set_xticks(nam)
            ax.set_xlabel("Năm (mốc thời gian)")
            ax.set_ylabel(nhan_y)
            ax.set_title(tieu_de)
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.legend()

            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan


    def ve_top_nghe(self, thu_muc_ra: Path, top_n: int = 7) -> Path:
        """Ve 1 hinh gom 2 bieu do cot ngang top nghe theo diem va dong gop.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('top_nghe.png').

        Ngoai le:
            ValueError: Khi mot trong hai bang top nghe rong sau khi loc NaN.
        """
        import textwrap
        import matplotlib.pyplot as plt

        top_diem, top_dg = self.phan_tich.top_nghe(top_n=top_n)
        cot_diem = "diem_phoi_nhiem_isco2"
        cot_dg = "ty_le_dong_gop"

        df_diem = top_diem.dropna(subset=["Title", cot_diem]).sort_values(cot_diem, ascending=True)
        df_dg = top_dg.dropna(subset=["Title", cot_dg]).sort_values(cot_dg, ascending=True)
        if df_diem.empty or df_dg.empty:
            raise ValueError("Khong co du lieu top nghe de ve bieu do.")

        nhan_diem = [textwrap.fill(ten, width=25) for ten in df_diem["Title"].astype(str)] # goi Title trong 1 khoang de khong qua dai
        nhan_dg = [textwrap.fill(ten, width=25) for ten in df_dg["Title"].astype(str)]

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "top_nghe.png"

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 12), constrained_layout=True)
        fig.get_layout_engine().set(hspace=0.15) # giu khoang cach giua 2 bieu do
        try:
            # Hinh 1: theo diem phoi nhiem ky thuat
            cot1 = ax1.barh(nhan_diem, df_diem[cot_diem], color="#2563EB")
            ax1.bar_label(cot1, fmt="%.4f", padding=3, fontsize=9)
            x1_max = float(df_diem[cot_diem].max())
            if x1_max == 0:
                ax1.set_xlim(0.0, 1.0)
            else:
                ax1.set_xlim(0.0, x1_max * 1.2)
            ax1.set_xlabel("Điểm phơi nhiễm AI (điểm, thang 0-1)")
            ax1.set_ylabel("Nhóm nghề")
            ax1.set_title(f"Top {len(df_diem)} nghề theo điểm kỹ thuật")
            ax1.tick_params(axis="y", labelsize=9) # dan nhan vach chia tren truc
            ax1.grid(axis="x", linestyle="--", alpha=0.4)
            ax1.set_axisbelow(True) # bring behind cac axis

            # Hinh 2: theo dong gop thuc te
            gia_tri_dg = df_dg[cot_dg] * 100
            cot2 = ax2.barh(nhan_dg, gia_tri_dg, color="#059669")
            ax2.bar_label(cot2, fmt="%.2f%%", padding=3, fontsize=9)
            x2_max = float(gia_tri_dg.max())
            if x2_max == 0:
                ax2.set_xlim(0.0, 1.0)
            else:
                ax2.set_xlim(0.0, x2_max * 1.2)
            ax2.set_xlabel("Tỷ lệ đóng góp (%)")
            ax2.set_ylabel("Nhóm nghề")
            ax2.set_title(f"Top {len(df_dg)} nghề theo đóng góp thực tế")
            ax2.tick_params(axis="y", labelsize=9)
            ax2.grid(axis="x", linestyle="--", alpha=0.4)
            ax2.set_axisbelow(True)

            fig.suptitle("So sánh top nhóm nghề chịu tác động của AI", fontsize=13)
            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan


    def ve_chuyen_dich_theo_diem_phoi_nhiem(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do duong % thay doi viec lam theo 3 tang diem phoi nhiem AI.
        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('chuyen_dich_theo_diem_phoi_nhiem.png').

        Ngoai le:
            ValueError: Khi bang chuyen dich theo tang rong.
        """
        import matplotlib.pyplot as plt

        bang = self.phan_tich.chuyen_dich_viec_lam("tang")
        if bang.empty:
            raise ValueError("Khong co du lieu chuyen dich theo diem phoi nhiem de ve.")

        cac_nam = sorted(int(v) for v in bang["time"].unique())
        nam_moc = cac_nam[0]
        nam_ket = cac_nam[-1]
        so_nuoc = int(bang["so_nuoc"].max())
        so_nghe = int(bang.drop_duplicates("tang")["so_nghe"].sum())

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "chuyen_dich_theo_diem_phoi_nhiem.png"

        bang_mau = {"Cao": "#DC2626", "Trung bình": "#D97706", "Thấp": "#059669"}
        bang_marker = {"Cao": "o", "Trung bình": "s", "Thấp": "^"}

        fig, ax = plt.subplots(figsize=(9.5, 5.5))
        try:
            ax.axhline(0.0, color="#374151", linewidth=1.0, linestyle="--", label=f"Mốc {nam_moc} (0%)")
            for ten_tang in ["Cao", "Trung bình", "Thấp"]:
                nhom = bang[bang["tang"] == ten_tang].sort_values("time")
                if nhom.empty:
                    continue
                dau = nhom.iloc[0]
                delta = float(nhom["chi_so"].iloc[-1])
                nhan = f"{ten_tang} ({dau['diem_min']:.2f}-{dau['diem_max']:.2f}): {delta:+.1f}%"
                ax.plot(nhom["time"].astype(int), nhom["chi_so"], marker=bang_marker[ten_tang], linewidth=2.2, color=bang_mau[ten_tang], label=nhan)

            ax.set_ylim(-1, 12)
            ax.margins(x=0.06, y=0.18)
            ax.set_xticks(cac_nam)
            ax.set_xlabel("Năm")
            ax.set_ylabel(f"Thay đổi việc làm so với {nam_moc} (%)")
            ax.set_title(f"Chuyển dịch việc làm theo 3 tầng phơi nhiễm AI, {nam_moc}-{nam_ket} (n={so_nuoc} nước, k={so_nghe} nghề)")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=8.5, frameon=True)

            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan


    def ve_chuyen_dich_theo_ma_thu_nhap(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do duong % thay doi viec lam theo nhom thu nhap World Bank.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('chuyen_dich_theo_ma_thu_nhap.png').

        Ngoai le:
            ValueError: Khi bang chuyen dich theo ma thu nhap rong.
        """
        import matplotlib.pyplot as plt

        bang = self.phan_tich.chuyen_dich_viec_lam("ma_thu_nhap")
        if bang.empty:
            raise ValueError("Khong co du lieu chuyen dich theo ma thu nhap de ve.")

        cac_nam = sorted(int(v) for v in bang["time"].unique())
        nam_moc = cac_nam[0]
        nam_ket = cac_nam[-1]
        tong_nuoc = int(bang.drop_duplicates("ma_thu_nhap")["so_nuoc"].sum())

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc / "chuyen_dich_theo_ma_thu_nhap.png"

        bang_mau = {"HIC": "#2563EB", "UMC": "#059669", "LMC": "#D97706", "LIC": "#DC2626"}
        bang_marker = {"HIC": "o", "UMC": "s", "LMC": "^", "LIC": "D"}
        ds_ma = list(bang["ma_thu_nhap"].unique())
        thu_tu = [m for m in ["HIC", "UMC", "LMC", "LIC"] if m in ds_ma] + sorted([m for m in ds_ma if m not in ["HIC", "UMC", "LMC", "LIC"]])

        fig, ax = plt.subplots(figsize=(9.5, 5.5))
        try:
            ax.axhline(0.0, color="#374151", linewidth=1.0, linestyle="--", label=f"Mốc {nam_moc} (0%)")
            for ma in thu_tu:
                nhom = bang[bang["ma_thu_nhap"] == ma].sort_values("time")
                if nhom.empty:
                    continue
                so_nuoc = int(nhom["so_nuoc"].iloc[0])
                delta = float(nhom["chi_so"].iloc[-1])
                mau = bang_mau.get(ma, "#6B7280")
                ky_hieu = bang_marker.get(ma, "o")
                nhan = f"{ma} ({so_nuoc} nước): {delta:+.1f}%"
                ax.plot(nhom["time"].astype(int), nhom["chi_so"], marker=ky_hieu, linewidth=2.2, color=mau, label=nhan)

            ax.margins(x=0.06, y=0.18)
            ax.set_xticks(cac_nam)
            ax.set_xlabel("Năm")
            ax.set_ylabel(f"Thay đổi việc làm so với {nam_moc} (%)")
            ax.set_title(f"Chuyển dịch việc làm theo nhóm thu nhập, {nam_moc}-{nam_ket} ({tong_nuoc} nước)")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, fontsize=8.5, frameon=True)

            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        finally:
            plt.close(fig)

        return duong_dan
    

    def ve_co_cau_gioi_theo_nghe(self, thu_muc_ra: Path) -> Path:
        """Ve bieu do so sanh ty trong lao dong Nam va Nu trong 10 nghe.

        Tham so:
            thu_muc_ra: Thu muc luu tep anh PNG dau ra.

        Tra ve:
            Duong dan Path toi tep PNG da luu ('co_cau_gioi_theo_nghe.png').
        """
        import numpy as np, matplotlib.pyplot as plt
        bang = self.phan_tich.co_cau_gioi_theo_nghe()
        nam, so_nuoc = int(bang["nam"].iloc[0]), int(bang["so_nuoc"].iloc[0])
        nhom = [(t, d, m) for t, d, m in [
            ("Nữ cao hơn Nam", bang[bang["lech_pct"] >= 0], "#E11D48"),
            ("Nam cao hơn Nữ", bang[bang["lech_pct"] < 0].iloc[::-1], "#2563EB"),
        ] if not d.empty]

        duong_dan = Path(thu_muc_ra) / "co_cau_gioi_theo_nghe.png"
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        x_max = float(bang[["ty_trong_nu", "ty_trong_nam"]].to_numpy().max()) * 1.15

        fig, axes = plt.subplots(
            len(nhom), 1, figsize=(10.5, 1.8 + 0.7 * len(bang)), sharex=True,
            gridspec_kw={"height_ratios": [len(d) for _, d, _ in nhom], "hspace": 0.35},
        )
        axes = np.atleast_1d(axes)
        for ax, (tieu_de, df, mau) in zip(axes, nhom):
            y = np.arange(len(df))
            b_nu = ax.barh(y + 0.18, df["ty_trong_nu"], height=0.35, color="#E11D48", alpha=0.88, label="Nữ (% trong tổng LĐ Nữ)")
            b_nam = ax.barh(y - 0.18, df["ty_trong_nam"], height=0.35, color="#2563EB", alpha=0.85, label="Nam (% trong tổng LĐ Nam)")
            for b, c in [(x, "#E11D48") for x in b_nu] + [(x, "#2563EB") for x in b_nam]:
                ax.text(b.get_width() + x_max * 0.01, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=8, color=c)
            ax.set_yticks(y, [f"{str(r.Title).strip()} ({r.diem:.2f})" for r in df.itertuples()], fontsize=8.5)
            ax.set_title(tieu_de, loc="left", fontsize=10, fontweight="bold", color=mau, pad=6)
            ax.set(xlim=(0, x_max))
            ax.grid(axis="x", linestyle="--", alpha=0.35)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)

        axes[-1].set_xlabel("Tỷ trọng trong tổng việc làm của từng giới (%)")
        fig.suptitle(f"Top {len(bang)} nghề tạo chênh lệch phơi nhiễm AI Nữ - Nam ({nam}, n={so_nuoc} nước)", fontweight="bold", y=0.98)
        fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.93), ncol=2, frameon=False)
        fig.subplots_adjust(left=0.38, right=0.97, top=0.85, bottom=0.09)
        fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return duong_dan
    

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve va luu tat ca cac bieu do cua du an.

        Tham so:
            thu_muc_ra: Thu muc luu cac tep anh PNG dau ra.

        Tra ve:
            Danh sach duong dan Path toi cac tep PNG da luu.

        Ngoai le:
            ValueError: Khi mot trong cac bang du lieu bieu do bi rong.
        """
        import matplotlib
        matplotlib.use("Agg")

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        duong_dan_1 = self.ve_nhom_thu_nhap(thu_muc)
        duong_dan_2 = self.ve_diem_theo_nhom_tn_theo_nam(thu_muc)
        duong_dan_3 = self.ve_chenh_lech_gioi(thu_muc)
        duong_dan_4 = self.ve_top_nghe(thu_muc)
        duong_dan_5 = self.ve_chuyen_dich_theo_diem_phoi_nhiem(thu_muc)
        duong_dan_6 = self.ve_chuyen_dich_theo_ma_thu_nhap(thu_muc)
        duong_dan_7 = self.ve_co_cau_gioi_theo_nghe(thu_muc)

        return [duong_dan_1, duong_dan_2, duong_dan_3,
                duong_dan_4, duong_dan_5, duong_dan_6,
                duong_dan_7]


    

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ và lưu các biểu đồ."""
    phan_tich = PhanTichPhoiNhiem(df)
    truc_quan = TrucQuanPhoiNhiem(phan_tich)
    return truc_quan.ve_tat_ca(thu_muc_ra)


def main():
    import sys
    sys.path.insert(0, str(Path.cwd().parent / "src"))
    from phoi_nhiem_ai.cau_hinh import CauHinhDuAn

    duong_dan_goc = Path.cwd().parent
    cau_hinh = CauHinhDuAn.tu_tep(duong_dan_goc / "cau_hinh.yaml")
    path_data = duong_dan_goc / "data" / "processed" / "phoi_nhiem_viec_lam.csv"
    thu_muc_ra = duong_dan_goc / "ket_qua" / "hinh"

    df_noi = pd.read_csv(path_data)
    print(df_noi.head())

    ket_qua = ve_bieu_do(df_noi, thu_muc_ra)
    for p in ket_qua:
        print("Da ve ", p)


if __name__ == "__main__":
    main()