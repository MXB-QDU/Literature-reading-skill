#!/usr/bin/env python3
"""Render representative full-page figure PNGs and optionally insert Obsidian links."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault_common import image_links, parse_note, resolve_pdf, vault_path, list_notes  # noqa: E402


FIG_RE = re.compile(r"\b(?:Fig\.|Figure)\s*(\d{1,2})\b", re.I)
EXCLUDE_RE = re.compile(r"Extended Data|Supplementary|Fig\.\s*S|Figure\s*S", re.I)


def tool_path(name: str, override: str | None = None) -> str:
    if override:
        return override
    found = shutil.which(name)
    if found:
        return found
    for bin_dir in (
        Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/bin",
        Path("/opt/homebrew/bin"),
        Path("/usr/local/bin"),
    ):
        bundled = bin_dir / name
        if bundled.exists():
            return str(bundled)
    raise FileNotFoundError(f"{name} not found; install Poppler or pass --{name}")


def extract_figures(pdf: Path, pdftotext: str, timeout: int) -> list[dict]:
    try:
        output = subprocess.check_output(
            [pdftotext, "-layout", str(pdf), "-"],
            stderr=subprocess.DEVNULL,
            timeout=timeout,
        )
    except Exception:
        return []
    pages = output.decode("utf-8", "ignore").split("\f")
    figures: list[dict] = []
    seen: set[int] = set()
    for page_no, page in enumerate(pages, 1):
        lines = page.splitlines()
        for line_no, line in enumerate(lines):
            if EXCLUDE_RE.search(line):
                continue
            for match in FIG_RE.finditer(line):
                num = int(match.group(1))
                if not 1 <= num <= 20:
                    continue
                context = " ".join(lines[line_no : line_no + 3])
                context = re.sub(r"\s+", " ", context).strip()
                if EXCLUDE_RE.search(context):
                    continue
                captionish = bool(re.search(r"^(Fig\.|Figure)\s*\d+\s*[\.:|]", line.strip(), re.I)) or line.strip().upper().startswith("FIGURE ")
                if num in seen and not captionish:
                    continue
                if num in seen and captionish:
                    figures = [item for item in figures if item["num"] != num]
                figures.append({"num": num, "page": page_no, "caption": context[:180]})
                seen.add(num)
    return sorted(figures, key=lambda item: (item["num"], item["page"]))


def choose_figures(figures: list[dict], per_note: int) -> list[dict]:
    if not figures:
        return [{"num": 1, "page": 1, "caption": "PDF 首页/摘要图页"}][:per_note]
    main = [item for item in figures if 1 <= item["num"] <= 10] or figures
    chosen: list[dict] = []
    first = next((item for item in main if item["num"] == 1), main[0])
    chosen.append(first)
    if per_note > 1:
        for item in reversed(main):
            if item["num"] != first["num"]:
                chosen.append(item)
                break
    return chosen[:per_note]


def render_page(pdf: Path, page: int, output: Path, pdftoppm: str, resolution: int, force: bool) -> None:
    if output.exists() and output.stat().st_size > 0 and not force:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="obsidian_fig_") as tmp:
        prefix = Path(tmp) / "page"
        subprocess.check_call(
            [
                pdftoppm,
                "-png",
                "-singlefile",
                "-r",
                str(resolution),
                "-f",
                str(page),
                "-l",
                str(page),
                str(pdf),
                str(prefix),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        shutil.move(str(prefix) + ".png", output)


def block_for(image_rel: str, figure: dict, purpose: str) -> str:
    caption = re.sub(r"\s+", " ", figure.get("caption", "")).strip()
    if len(caption) > 160:
        caption = caption[:160] + "..."
    label = f"原文 Fig. {figure['num']}，PDF 第 {figure['page']} 页"
    if caption:
        label += f"：{caption}"
    return f"\n![[{image_rel}]]\n*代表性图（{purpose}；{label}）。*\n"


def insert_before(text: str, heading_regex: str, block: str, marker: str) -> tuple[str, bool]:
    if marker in text:
        return text, False
    match = re.search(heading_regex, text, re.M)
    if not match:
        return text.rstrip() + "\n" + block + "\n", True
    return text[: match.start()].rstrip() + "\n" + block + "\n" + text[match.start() :], True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", default=".", help="Vault root. Defaults to current directory.")
    parser.add_argument("--per-note", type=int, default=2, help="Representative pages per note.")
    parser.add_argument("--write", action="store_true", help="Render image files. Without this, dry-run only.")
    parser.add_argument("--insert", action="store_true", help="Insert image wikilinks into notes. Requires --write.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing PNGs.")
    parser.add_argument("--limit", type=int, help="Process only the first N notes, useful for tests.")
    parser.add_argument("--resolution", type=int, default=130, help="PNG rendering resolution.")
    parser.add_argument("--pdftotext", help="Path to pdftotext.")
    parser.add_argument("--pdftoppm", help="Path to pdftoppm.")
    parser.add_argument("--timeout", type=int, default=16, help="pdftotext timeout per PDF.")
    args = parser.parse_args()

    if args.insert and not args.write:
        parser.error("--insert requires --write")
    if args.per_note < 1:
        parser.error("--per-note must be >= 1")

    vault = vault_path(args.vault)
    pdftotext = tool_path("pdftotext", args.pdftotext)
    pdftoppm = tool_path("pdftoppm", args.pdftoppm)
    notes = [parse_note(path) for path in list_notes(vault)]
    if args.limit:
        notes = notes[: args.limit]

    rendered = 0
    inserted = 0
    missing_pdf = []

    for note in notes:
        pdf = resolve_pdf(note, vault)
        if not pdf:
            missing_pdf.append(note["_path"].name)
            continue
        figures = choose_figures(extract_figures(pdf, pdftotext, args.timeout), args.per_note)
        print(f"{note['_path'].name}: " + ", ".join([f"Fig.{f['num']}@p{f['page']}" for f in figures]))
        text = note["_text"]
        changed = False
        for idx, figure in enumerate(figures):
            image_path = vault / "文献图片" / note["_stem"] / f"图{figure['num']}_第{figure['page']}页.png"
            image_rel = image_path.relative_to(vault).as_posix()
            if args.write:
                render_page(pdf, int(figure["page"]), image_path, pdftoppm, args.resolution, args.force)
                rendered += 1
            if args.insert:
                purpose = "研究设计/方法路线" if idx == 0 else "核心结果/转化验证"
                block = block_for(image_rel, figure, purpose)
                if idx == 0:
                    text, did = insert_before(text, r"^##\s*5[\.．、 ]", block, f"![[{image_rel}]]")
                else:
                    text, did = insert_before(text, r"^##\s*7[\.．、 ]", block, f"![[{image_rel}]]")
                if did:
                    changed = True
                    inserted += 1
        if changed:
            note["_path"].write_text(text, encoding="utf-8")

    print(f"Processed notes: {len(notes)}")
    print(f"Rendered images: {rendered}")
    print(f"Inserted links: {inserted}")
    print(f"Missing PDFs: {len(missing_pdf)}")
    for name in missing_pdf:
        print(f"Missing PDF: {name}")
    return 1 if missing_pdf else 0


if __name__ == "__main__":
    raise SystemExit(main())
