"""Ghép 2 trang A5 dọc thành 1 tờ A4 ngang (trái | phải), như cuốn sổ mở ra."""
import sys

from pypdf import PageObject, PdfReader, PdfWriter, Transformation


def main(src: str, dst: str) -> None:
    pages = list(PdfReader(src).pages)
    if not pages:
        raise SystemExit(f"{src}: PDF rỗng")
    width = float(pages[0].mediabox.width)
    height = float(pages[0].mediabox.height)
    writer = PdfWriter()
    for i in range(0, len(pages), 2):
        sheet = PageObject.create_blank_page(width=2 * width, height=height)
        sheet.merge_transformed_page(pages[i], Transformation())
        if i + 1 < len(pages):
            sheet.merge_transformed_page(pages[i + 1], Transformation().translate(width, 0))
        writer.add_page(sheet)
    with open(dst, "wb") as fh:
        writer.write(fh)
    print(f"{dst}: {len(pages)} trang A5 -> {len(writer.pages)} tờ A4 ngang")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Cách dùng: python nup.py <vào-A5.pdf> <ra-A4-ngang.pdf>")
    main(sys.argv[1], sys.argv[2])
