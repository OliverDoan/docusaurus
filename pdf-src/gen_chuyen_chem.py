"""Sinh so-tay-chuyen-chem.html từ docs/english-vocab/unit-XX.md.

Cách dùng: python3 pdf-src/gen_chuyen_chem.py [unit_đầu] [unit_cuối] [tên]
Mặc định unit 1–30, tên "chuyen-chem" (ra so-tay-<tên>.html).
Sau đó build PDF bằng: pdf-src/build.sh <tên>
"""
import html
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / "docs" / "english-vocab"
UNITS_PER_CHAPTER = 10
CHAPTER_NAMES = {
    1: "Bản thân, học hành &amp; thành phố",
    2: "Du lịch, văn hoá &amp; ẩm thực",
    3: "Thiên nhiên, sức khoẻ &amp; đi lại",
    4: "Nghệ thuật, con người &amp; cảm xúc",
    5: "Mua sắm, đời sống &amp; thế giới",
}
ROW_RE = re.compile(
    r"^\| (\d+) \| \*\*(.+?)\*\* \*\((.+?)\)\* \| (.*?) \| (.*?) \|")
PHRASE_RE = re.compile(r"^- \*\*(.+?)\*\* — (.+)$")


@dataclass(frozen=True)
class Word:
    no: int
    word: str
    pos: str
    ipa: str
    meaning: str


@dataclass(frozen=True)
class Unit:
    no: int
    title: str
    setting: str
    words: tuple
    story: tuple
    phrases: tuple


def section(text: str, name: str) -> str:
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise ValueError(f"Thiếu mục '## {name}'")
    return m.group(1).strip()


def parse_unit(no: int) -> Unit:
    path = DOCS / f"unit-{no:02d}.md"
    text = path.read_text(encoding="utf-8")
    title = re.search(r'^title: "Unit \d+: (.+)"', text, re.M).group(1)
    setting = re.search(r"^# Unit.*\n\n(.+)$", text, re.M).group(1).strip()
    words = tuple(
        Word(int(m[1]), m[2], m[3], m[4], m[5])
        for m in (ROW_RE.match(l) for l in text.splitlines()) if m)
    if len(words) != 24:
        raise ValueError(f"{path.name}: có {len(words)} từ, cần 24")
    story = tuple(p.strip() for p in section(text, "Chuyện chêm").split("\n\n"))
    phrases = tuple(
        (m[1], m[2]) for m in (PHRASE_RE.match(l)
                               for l in section(text, "Cụm từ hay dùng").splitlines())
        if m)
    return Unit(no, title, setting, words, story, phrases)


def inline(md: str) -> str:
    """Markdown tối giản: **x** thành từ được tô, *x* thành nghiêng."""
    out = html.escape(md, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<mark>\1</mark>", out)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", out)


def vocab_table(words) -> str:
    rows = "".join(
        f"<tr><td class='n'>{w.no}</td><td><b>{html.escape(w.word)}</b> "
        f"<i>({html.escape(w.pos)})</i></td><td class='ipa'>{html.escape(w.ipa)}</td>"
        f"<td>{html.escape(w.meaning)}</td></tr>" for w in words)
    return f"<table class='voc'>{rows}</table>"


def render_unit(u: Unit, first: bool) -> str:
    story = "".join(f"<p>{inline(p)}</p>" for p in u.story)
    phrases = "".join(
        f"<li><b>{inline(a)}</b>: {inline(b)}</li>" for a, b in u.phrases)
    cls = "unitpage first" if first else "unitpage"
    return f"""
<div class="{cls}">
  <div class="lesson unit">
    <div class="cue"><div class="no">{u.no}</div>
      <div class="q">{html.escape(u.setting)}</div>
      <div class="q">Đọc chuyện, đoán nghĩa từ in đậm trước khi nhìn bảng.</div></div>
    <div class="body">
      <h3>{html.escape(u.title)}</h3>
      <div class="story">{story}</div>
    </div>
  </div>
  <div class="vocab">{vocab_table(u.words[:12])}{vocab_table(u.words[12:])}</div>
  <div class="phr"><b>Cụm từ hay dùng</b><ul>{phrases}</ul></div>
</div>"""


def render_chapter(idx: int, units) -> str:
    names = "".join(f"<li>Unit {u.no}: {html.escape(u.title)}</li>" for u in units)
    quiz_words = [w for u in units for w in u.words[2::6]][:16]
    quiz = "".join(f"<li>{html.escape(w.meaning)} → ______</li>" for w in quiz_words)
    answers = " · ".join(html.escape(w.word) for w in quiz_words)
    body = "".join(render_unit(u, i == 0) for i, u in enumerate(units))
    return f"""
<div class="chapter">
  <div class="num">Chương {idx}</div>
  <h2>{CHAPTER_NAMES.get(idx, f'Chương {idx}')}</h2>
  <div class="goals one"><div><b>Unit {units[0].no}–{units[-1].no}</b><ul>{names}</ul></div></div>
</div>
{body}
<div class="review">
  <h4>Tự kiểm tra · Chương {idx}: viết từ tiếng Anh theo nghĩa</h4>
  <ol class="quiz">{quiz}</ol>
  <p class="ans">Đáp án: {answers}</p>
</div>"""


def render_index(units) -> str:
    entries = sorted(((w.word, u.no) for u in units for w in u.words),
                     key=lambda e: e[0].lower())
    items = "".join(f"<div><b>{html.escape(w)}</b> <span>{n}</span></div>"
                    for w, n in entries)
    return f"""
<section class="page">
  <div class="section-title"><small>phụ lục · tra từ ra unit</small>Bảng từ A–Z</div>
  <div class="idx">{items}</div>
</section>"""


def chapter_of(unit_no: int) -> int:
    return (unit_no - 1) // UNITS_PER_CHAPTER + 1


def group_chapters(units) -> tuple:
    """Gom unit theo chương thật (unit 31–40 là chương 4), không theo vị trí."""
    nums = sorted({chapter_of(u.no) for u in units})
    return tuple((n, tuple(u for u in units if chapter_of(u.no) == n)) for n in nums)


def render(units) -> str:
    first, last = units[0].no, units[-1].no
    total = len(units) * 24
    groups = group_chapters(units)
    chapters = "".join(render_chapter(n, us) for n, us in groups)
    toc = "".join(
        f"<div class='ch'><b>Chương {n} · {CHAPTER_NAMES.get(n, '')}</b>"
        f"<ol start='{us[0].no}'>"
        + "".join(f"<li>{html.escape(u.title)}</li>" for u in us)
        + "</ol></div>" for n, us in groups)
    template = (ROOT / "chuyen-chem-template.html").read_text(encoding="utf-8")
    return (template.replace("{{FIRST}}", str(first)).replace("{{LAST}}", str(last))
            .replace("{{TOTAL}}", str(total)).replace("{{TOC}}", toc)
            .replace("{{CHAPTERS}}", chapters).replace("{{INDEX}}", render_index(units)))


def main() -> None:
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    name = sys.argv[3] if len(sys.argv) > 3 else "chuyen-chem"
    if not 1 <= first <= last:
        raise SystemExit(f"Khoảng unit không hợp lệ: {first}–{last}")
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise SystemExit(f"Tên file chỉ gồm a-z, 0-9, '-': {name!r}")
    out = ROOT / f"so-tay-{name}.html"
    units = [parse_unit(n) for n in range(first, last + 1)]
    out.write_text(render(units), encoding="utf-8")
    print(f"Đã sinh {out.name}: unit {first}–{last}, {len(units) * 24} từ")


if __name__ == "__main__":
    main()
