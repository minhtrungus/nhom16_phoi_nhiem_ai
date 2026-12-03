"""Chạy chương trình phân tích."""

import argparse


def _tham_so() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline phơi nhiễm GenAI")
    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        required=True,
    )
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return parser.parse_args()


def main() -> int:
    """Chạy chương trình theo tham số dòng lệnh."""
    _tham_so()
    raise NotImplementedError("Pipeline chưa được tích hợp.")


if __name__ == "__main__":
    raise SystemExit(main())
