#!/usr/bin/env python3
"""Audit a Chinese Obsidian literature vault without modifying it."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault_common import (  # noqa: E402
    find_cache_files,
    image_links,
    json_print,
    list_images,
    list_notes,
    list_pdfs,
    list_pending_pdfs,
    parse_note,
    resolve_pdf,
    vault_path,
)


def build_audit(vault: Path) -> dict:
    notes = [parse_note(path) for path in list_notes(vault)]
    pdfs = list_pdfs(vault)
    pending = list_pending_pdfs(vault)
    images = list_images(vault)

    missing_pdf_links = []
    broken_image_links = []
    notes_with_images = 0
    image_link_count = 0

    for note in notes:
        if not resolve_pdf(note, vault):
            missing_pdf_links.append(note["_path"].name)
        links = image_links(note["_text"])
        if links:
            notes_with_images += 1
        image_link_count += len(links)
        for link in links:
            if not (vault / link).exists():
                broken_image_links.append({"note": note["_path"].name, "image": link})

    return {
        "vault": str(vault),
        "notes": len(notes),
        "pdfs": len(pdfs),
        "pending_pdfs": len(pending),
        "images": len(images),
        "notes_with_images": notes_with_images,
        "image_links": image_link_count,
        "missing_pdf_links": missing_pdf_links,
        "broken_image_links": broken_image_links,
        "cache_files": [str(path.relative_to(vault)) for path in find_cache_files(vault)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", default=".", help="Vault root. Defaults to current directory.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of a human summary.")
    args = parser.parse_args()

    audit = build_audit(vault_path(args.vault))
    if args.json:
        json_print(audit)
        return 0

    print(f"Vault: {audit['vault']}")
    print(f"Notes: {audit['notes']}")
    print(f"PDFs in 论文原文: {audit['pdfs']}")
    print(f"PDFs in 待整理文献: {audit['pending_pdfs']}")
    print(f"Images: {audit['images']}")
    print(f"Notes with image links: {audit['notes_with_images']}")
    print(f"Image links: {audit['image_links']}")
    print(f"Missing PDF wikilinks: {len(audit['missing_pdf_links'])}")
    print(f"Broken image links: {len(audit['broken_image_links'])}")
    print(f"Cache/temp files: {len(audit['cache_files'])}")
    if audit["missing_pdf_links"]:
        print("\nMissing PDF wikilinks:")
        for name in audit["missing_pdf_links"]:
            print(f"- {name}")
    if audit["broken_image_links"]:
        print("\nBroken image links:")
        for item in audit["broken_image_links"]:
            print(f"- {item['note']}: {item['image']}")
    if audit["cache_files"]:
        print("\nCache/temp files:")
        for name in audit["cache_files"]:
            print(f"- {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
