#!/usr/bin/env python3
"""Shared helpers for the Obsidian literature workflow scripts."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any


ROOT_INDEXES = [
    "00_文献总览.md",
    "01_方法学索引.md",
    "02_疾病基因方法标签索引.md",
]

REQUIRED_SECTIONS = [
    "研究背景",
    "研究现状",
    "研究问题",
    "研究思路",
    "方法学",
    "研究结论",
    "创新",
]

CACHE_PATTERNS = ["*.tmp", "*.cache", "*~", ".DS_Store", "*.pyc"]


def vault_path(value: str | None) -> Path:
    return Path(value or ".").expanduser().resolve()


def note_dir(vault: Path) -> Path:
    return vault / "文献笔记"


def pdf_dir(vault: Path) -> Path:
    return vault / "论文原文"


def pending_dir(vault: Path) -> Path:
    return vault / "待整理文献"


def image_dir(vault: Path) -> Path:
    return vault / "文献图片"


def list_notes(vault: Path) -> list[Path]:
    d = note_dir(vault)
    return sorted(d.glob("*.md")) if d.exists() else []


def list_pdfs(vault: Path) -> list[Path]:
    d = pdf_dir(vault)
    return sorted(d.glob("*.pdf")) if d.exists() else []


def list_pending_pdfs(vault: Path) -> list[Path]:
    d = pending_dir(vault)
    return sorted(d.glob("*.pdf")) if d.exists() else []


def list_images(vault: Path) -> list[Path]:
    d = image_dir(vault)
    return sorted(d.rglob("*.png")) if d.exists() else []


def strip_quotes(value: str) -> str:
    value = value.strip()
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        value = value[1:-1]
    return value.strip()


def parse_frontmatter(text: str) -> dict[str, Any]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    data: dict[str, Any] = {}
    current: str | None = None
    for raw in match.group(1).splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()
            if value == "":
                data[key] = []
                current = key
            else:
                data[key] = strip_quotes(value)
                current = None
        elif current and line.strip().startswith("- "):
            data.setdefault(current, [])
            data[current].append(strip_quotes(line.strip()[2:]))
    return data


def parse_note(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    data = parse_frontmatter(text)
    data["_path"] = path
    data["_stem"] = path.stem
    data["_text"] = text
    if not data.get("研究类型"):
        match = re.search(r"\*\*研究类型\*\*[:：]\s*([^\n]+)", text)
        if match:
            data["研究类型"] = match.group(1).strip()
    return data


def as_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    return [str(value).strip()]


def model_tags(note: dict[str, Any]) -> list[str]:
    values: list[str] = []
    values += as_list(note.get("疾病/模型标签"))
    values += as_list(note.get("研究对象/模型标签"))
    return values


def gene_tags(note: dict[str, Any]) -> list[str]:
    return as_list(note.get("基因/分子标签"))


def method_tags(note: dict[str, Any]) -> list[str]:
    return as_list(note.get("方法标签"))


def cell_tags(note: dict[str, Any]) -> list[str]:
    values: list[str] = []
    values += as_list(note.get("细胞标签"))
    values += as_list(note.get("细胞/过程标签"))
    values += as_list(note.get("机制标签"))
    return values


def normalize_title(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).lower()
    value = value.replace("：", ":")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def first_wikilink(value: str) -> str | None:
    match = re.search(r"\[\[([^\]|]+)", value or "")
    if match:
        return match.group(1).strip()
    return None


def pdf_index(vault: Path) -> dict[str, Path]:
    return {normalize_title(path.stem): path for path in list_pdfs(vault)}


def resolve_pdf(note: dict[str, Any], vault: Path) -> Path | None:
    index = pdf_index(vault)
    candidates: list[str] = []
    raw_pdf = note.get("原文PDF")
    if raw_pdf:
        link = first_wikilink(str(raw_pdf))
        candidates.append(link or str(raw_pdf))
    if note.get("英文题名"):
        candidates.append(str(note["英文题名"]))
    for candidate in candidates:
        candidate = candidate.replace("|PDF原文", "").replace("|PDF", "")
        key = normalize_title(candidate)
        if key in index:
            return index[key]
    title = normalize_title(str(note.get("英文题名") or ""))
    if title:
        for key, path in index.items():
            if title[:70] in key or key[:70] in title:
                return path
    return None


def image_links(text: str) -> list[str]:
    return re.findall(r"!\[\[([^\]]+\.png)\]\]", text)


def markdown_link(stem: str) -> str:
    return f"[[{stem}]]"


def escape_table(value: Any) -> str:
    return str(value or "").replace("|", "\\|").replace("\n", " ")


def short_list(values: list[str], max_items: int = 4, empty: str = "未填写") -> str:
    clean = [v for v in values if v and v != "未突出单一基因/分子"]
    if not clean:
        return "未突出单一基因/分子" if empty == "gene" else empty
    if len(clean) <= max_items:
        return "、".join(clean)
    return "、".join(clean[:max_items]) + f" 等{len(clean)}项"


def find_cache_files(vault: Path) -> list[Path]:
    found: list[Path] = []
    for pattern in CACHE_PATTERNS:
        found.extend(vault.glob(pattern))
        found.extend((vault / "文献笔记").glob(pattern) if (vault / "文献笔记").exists() else [])
        found.extend((vault / "论文原文").glob(pattern) if (vault / "论文原文").exists() else [])
        found.extend((vault / "待整理文献").glob(pattern) if (vault / "待整理文献").exists() else [])
    return sorted(set(found))


def json_print(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))
