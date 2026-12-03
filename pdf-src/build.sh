#!/usr/bin/env bash
# Xuất sổ tay ra PDF: bản màu + bản in trắng đen, mỗi tờ A4 ngang chứa 2 trang A5.
# Cách dùng: pdf-src/build.sh git react      (không truyền gì = build tất cả so-tay-*.html)
# Cần: Google Chrome, Python 3 có pypdf (pip install pypdf), mạng để tải Google Fonts.
set -euo pipefail

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_DIR="$SRC_DIR/../static/files"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
PYTHON="${PYTHON:-python3}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

[[ -x "$CHROME" ]] || { echo "Không thấy Chrome ở: $CHROME (đặt biến CHROME)"; exit 1; }
"$PYTHON" -c "import pypdf" 2>/dev/null || { echo "Thiếu pypdf: $PYTHON -m pip install pypdf (hoặc đặt biến PYTHON)"; exit 1; }

print_pdf() { # $1 = URL, $2 = file ra
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
    --virtual-time-budget=8000 --print-to-pdf="$2" "$1" 2>/dev/null
  [[ -s "$2" ]] || { echo "Chrome không xuất được: $1"; exit 1; }
}

names=("$@")
if [[ ${#names[@]} -eq 0 ]]; then
  for f in "$SRC_DIR"/so-tay-*.html; do n="$(basename "$f" .html)"; names+=("${n#so-tay-}"); done
fi

mkdir -p "$OUT_DIR"
for name in "${names[@]}"; do
  html="$SRC_DIR/so-tay-$name.html"
  [[ -f "$html" ]] || { echo "Không có $html"; exit 1; }
  print_pdf "file://$html" "$TMP/$name-a5.pdf"
  print_pdf "file://$html#in" "$TMP/$name-a5-bw.pdf"
  "$PYTHON" "$SRC_DIR/nup.py" "$TMP/$name-a5.pdf" "$OUT_DIR/so-tay-$name.pdf"
  "$PYTHON" "$SRC_DIR/nup.py" "$TMP/$name-a5-bw.pdf" "$OUT_DIR/so-tay-$name-in-trang-den.pdf"
done
