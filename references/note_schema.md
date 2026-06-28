# Literature Note Schema

Use this reference when creating or rewriting a paper note.

## YAML Frontmatter

Required fields:

```yaml
---
类型: "文献笔记"
中文题名: ""
英文题名: ""
作者: ""
期刊: ""
年份: ""
DOI: ""
原文PDF: "[[Paper Title|PDF原文]]"
研究类型: ""
疾病/模型标签:
  - ""
基因/分子标签:
  - ""
方法标签:
  - ""
tags:
  - "文献笔记"
---
```

Use `未突出单一基因/分子` only when the paper truly has no central gene, molecule, pathway, exposure, biomarker, or cargo. Prefer specific tags.

## Required Body Structure

Use Chinese section titles. The exact numbering may vary, but every note must contain these concepts:

1. **基本信息与一句话概括**
   - English title, authors, journal/year, DOI, research object, one-sentence takeaway.
2. **研究背景**
   - Why the topic matters and what biological/clinical/methodological context motivates the study.
3. **研究现状和研究瓶颈**
   - What prior work already knows.
   - What remains unsolved.
   - What bottleneck this paper targets.
4. **研究问题与研究思路**
   - State the concrete research question.
   - Explain how the study solves it through a chain of evidence.
5. **方法学设计**
   - Samples/models, intervention/comparison, omics/computational pipeline, experiments, validation, statistics.
   - Explain when each method is useful and when it should not be overextended.
6. **关键结果与证据链**
   - Organize by result logic, not by copying the abstract.
   - Link discovery, validation, mechanism, and translation layers.
7. **研究结论**
   - Separate strong conclusions from exploratory or correlational claims.
8. **研究创新性**
   - Name the specific conceptual, methodological, evidence-chain, or translational novelty.
9. **方法学适用场景**
   - Explain how this paper can guide the user's future projects.
10. **局限性与注意点**
    - Include sample/model limits, statistical limits, external validity, missing causal steps, and translational uncertainty.
11. **对课题设计的启发**
    - Practical design lessons.
12. **快速复习卡片**
    - Remember-this-paper summary, core method, strongest conclusion, most likely criticism.

## Quality Bar

- Make the note specific enough that the user can review the paper without reopening the PDF immediately.
- Cite concrete figures, models, cell types, genes, doses, cohorts, and validation steps when they are central.
- Explain methodology as a reusable pattern, not just a list of tools.
- Keep the reader's research use in mind: “what can I borrow, and under what conditions?”
