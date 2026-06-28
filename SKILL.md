---
name: obsidian-literature-workflow
description: Organize academic PDFs into a Chinese Obsidian literature vault. Use when the user asks to sort newly added papers, rename PDFs by paper title, write detailed Chinese literature notes from full-text reading, rebuild Obsidian indexes, insert representative paper figures, validate PDF/image wikilinks, or clean temporary files in a literature folder with directories such as 待整理文献, 论文原文, 文献笔记, and 文献图片.
---

# Obsidian Literature Workflow

## Core Promise

Turn a folder of papers into a clean Chinese Obsidian literature vault. Read full papers, not only abstracts. Keep filenames and note content Chinese where practical, while preserving English titles, DOI, methods, genes, datasets, and exact technical terms.

Default vault layout:

```text
待整理文献/      # new PDFs waiting to be processed
论文原文/        # renamed PDFs, using paper titles
文献笔记/        # Chinese Obsidian notes
文献图片/        # representative figure PNGs grouped by note title
00_文献总览.md
01_方法学索引.md
02_疾病基因方法标签索引.md
```

## Workflow

1. **Audit the vault first**
   - Run `scripts/audit_literature_vault.py --vault <path>` to count PDFs, notes, images, and broken links.
   - Inspect `待整理文献/` and `论文原文/` before changing names or moving files.
   - If there are existing notes, preserve user edits and only update the relevant note sections.

2. **Prepare PDFs**
   - Identify the real paper title from the PDF first page, DOI page, Crossref/PubMed if needed, or publisher metadata.
   - Rename/move PDFs into `论文原文/` using the paper title. Prefer English PDF titles for stable DOI lookup and readable Obsidian links.
   - Do not leave extraction text, temp images, helper scripts, or cache files inside the vault.

3. **Read and write each note**
   - Read the full article: introduction, figures, results, methods, discussion, limitations, supplement cues when relevant.
   - Write a detailed Chinese note using `references/note_schema.md`.
   - Emphasize methodology: what method was used, why it fits the research question, when it can be reused, and when it should not be overextended.
   - Include disease/model, gene/molecule, method, and cell/process tags in YAML.
   - Do not use generic filler such as “作者围绕某问题验证候选机制” unless the note then concretely names the actual mechanism and evidence.

4. **Insert representative figures**
   - Use `scripts/render_representative_figures.py --vault <path> --per-note 2 --write --insert`.
   - Default strategy: Fig. 1 or workflow figure near “研究问题与研究思路”; latest main result or translational figure near “关键结果与证据链”.
   - Insert images at the corresponding note position. Do not create a separate “代表性图表” heading unless the user asks.
   - Save full-page PNGs for traceability; do not do fragile figure cropping by default.

5. **Rebuild indexes**
   - Use `scripts/rebuild_indexes.py --vault <path> --write` after notes are updated.
   - Indexes should be generated from note YAML, not from stale manual lists.
   - Keep method indexes organized by reusable method routes instead of listing hundreds of one-off technical tags.

6. **Validate and clean**
   - Run `scripts/validate_literature_vault.py --vault <path>`.
   - Confirm no broken PDF/image links and no leftover `.tmp`, `.cache`, `*~`, `.DS_Store`, or temporary script files.
   - Remove temporary working directories under `/private/tmp` or `/tmp`.

## Script Guide

- `scripts/audit_literature_vault.py`
  - Read-only. Summarizes vault state and broken links.
  - Use `--json` for machine-readable output.
- `scripts/rebuild_indexes.py`
  - Dry-run by default. Add `--write` to update `00_文献总览.md`, `01_方法学索引.md`, and `02_疾病基因方法标签索引.md`.
- `scripts/render_representative_figures.py`
  - Dry-run by default. Add `--write` to render images.
  - Add `--insert` with `--write` to insert wikilinks into notes.
  - Requires Poppler tools: `pdftotext` and `pdftoppm`.
- `scripts/validate_literature_vault.py`
  - Read-only. Exits nonzero when validation fails.
  - Use `--expect-notes N` or `--expect-images N` for strict checks.

## References

- Read `references/note_schema.md` before writing or revising notes.
- Read `references/methodology_reading.md` before analyzing methods or deciding figure placement.
- Read `references/obsidian_vault_rules.md` before moving PDFs, inserting images, or rebuilding indexes.

## Non-Negotiables

- Do not claim a paper was fully read if only the abstract was inspected.
- Do not overwrite unrelated user edits.
- Do not fabricate titles, DOI, methods, sample sizes, or limitations.
- Do not expose private local notes or unpublished full text outside the local environment.
- Do not leave caches, extracted text, or temporary rendering folders in the vault.
