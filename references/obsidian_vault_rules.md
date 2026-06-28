# Obsidian Vault Rules

Use this reference when moving files, inserting wikilinks, or rebuilding indexes.

## Naming

- Notes: use Chinese paper title when practical.
- PDFs: use the original English paper title when practical, because DOI/title lookup and publisher names are more stable.
- Image folders: `文献图片/<中文题名>/`.
- Image files: `图<figure-number>_第<pdf-page>页.png`.

## Wikilinks

Use Obsidian wikilinks:

```markdown
[[Paper PDF Title|PDF原文]]
![[文献图片/中文题名/图1_第3页.png]]
```

Inside Markdown tables, avoid `|PDF原文` aliases unless the table renderer is known to handle escaped pipes. Plain `[[Paper PDF Title]]` is safer in generated index tables.

## Image Placement

- Insert the design/workflow figure after the “研究问题与研究思路” section and before “方法学设计”.
- Insert the strongest result/translation figure after the “关键结果与证据链” section and before “研究结论”.
- Do not add a new “代表性图表” heading unless requested.
- Add a short italic caption explaining why the image is included and where it came from.

## Index Files

Maintain these root files:

- `00_文献总览.md`
- `01_方法学索引.md`
- `02_疾病基因方法标签索引.md`

Indexes should be rebuilt from YAML rather than hand-maintained when many notes change.

## Cleanup

Do not leave:

- extracted full-text `.txt` files,
- render temp folders,
- one-off `.py` scripts,
- `.tmp`, `.cache`, `*~`, or `.DS_Store` files.
