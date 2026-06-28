#!/usr/bin/env python3
"""Validate a Chinese Obsidian literature vault."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault_common import (  # noqa: E402
    REQUIRED_SECTIONS,
    find_cache_files,
    image_links,
    list_images,
    list_notes,
    parse_note,
    resolve_pdf,
    vault_path,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", default=".", help="Vault root. Defaults to current directory.")
    parser.add_argument("--expect-notes", type=int, help="Fail unless this many notes exist.")
    parser.add_argument("--expect-images", type=int, help="Fail unless this many PNG images exist.")
    parser.add_argument("--require-images", action="store_true", help="Fail if any note has no image links.")
    args = parser.parse_args()

    vault = vault_path(args.vault)
    notes = [parse_note(path) for path in list_notes(vault)]
    images = list_images(vault)
    failures: list[str] = []
    warnings: list[str] = []

    if args.expect_notes is not None and len(notes) != args.expect_notes:
        failures.append(f"Expected {args.expect_notes} notes, found {len(notes)}")
    if args.expect_images is not None and len(images) != args.expect_images:
        failures.append(f"Expected {args.expect_images} images, found {len(images)}")

    total_image_links = 0
    notes_with_images = 0
    for note in notes:
        name = note["_path"].name
        text = note["_text"]
        missing_sections = [section for section in REQUIRED_SECTIONS if section not in text]
        if missing_sections:
            failures.append(f"{name}: missing sections/keywords: {', '.join(missing_sections)}")
        if not resolve_pdf(note, vault):
            failures.append(f"{name}: 原文PDF wikilink does not resolve to 论文原文/*.pdf")
        links = image_links(text)
        total_image_links += len(links)
        if links:
            notes_with_images += 1
        elif args.require_images:
            failures.append(f"{name}: no representative image links")
        for link in links:
            if not (vault / link).exists():
                failures.append(f"{name}: broken image link {link}")

    cache_files = find_cache_files(vault)
    for path in cache_files:
        warnings.append(f"cache/temp file: {path.relative_to(vault)}")

    print(f"Vault: {vault}")
    print(f"Notes: {len(notes)}")
    print(f"Images: {len(images)}")
    print(f"Notes with images: {notes_with_images}")
    print(f"Image links: {total_image_links}")
    print(f"Warnings: {len(warnings)}")
    print(f"Failures: {len(failures)}")

    for warning in warnings:
        print(f"WARNING: {warning}")
    for failure in failures:
        print(f"FAIL: {failure}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
