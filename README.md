# Obsidian 中文文献精读工作流 Skill

这是一个个人 Codex Skill，用来把一批学术 PDF 整理成结构清晰、可复用、可检索的中文 Obsidian 文献知识库。

它的重点不是自动生成摘要，而是约束 agent 按“全文精读”的方式工作：识别论文题名、整理 PDF、撰写中文文献笔记、提炼方法学适用场景、插入代表性图页、重建索引，并在结束前验证链接和清理缓存。

## 适用场景

- 老师给了一批 PDF，需要整理进 Obsidian。
- `待整理文献/` 中新增了论文，需要继续补充知识库。
- 需要把论文笔记统一改写成更完整的精读格式。
- 希望重点分析文章的方法学、适用条件、限制和可复用性。
- 希望给每篇笔记插入研究设计图或核心结果图。
- 需要重建文献总览、方法学索引、疾病/基因/方法标签索引。

## 默认知识库结构

```text
待整理文献/      # 新增待处理 PDF
论文原文/        # 已按论文题名整理的 PDF
文献笔记/        # 中文 Obsidian 文献笔记
文献图片/        # 每篇文章的代表性图页 PNG
00_文献总览.md
01_方法学索引.md
02_疾病基因方法标签索引.md
```

## 安装

把仓库克隆到 Codex skills 目录下。建议本地目录名保持为 skill 名称：

```bash
git clone https://github.com/MXB-QDU/Literature-reading-skill.git ~/.codex/skills/obsidian-literature-workflow
```

安装后，重启 Codex 或开启新会话即可使用。

## 使用方式

在 Codex 中可以这样调用：

```text
Use $obsidian-literature-workflow to organize newly added literature into my Chinese Obsidian literature vault.
```

也可以直接用中文描述任务，例如：

```text
我在待整理文献中新增了几篇论文，请用 obsidian-literature-workflow 帮我整理进知识库，要求全文精读、更新索引并插入代表性图片。
```

## 笔记要求

每篇文献笔记应尽量包含：

- 研究背景
- 研究现状和研究瓶颈
- 研究问题与研究思路
- 方法学说明，包括适用场景、前提条件和局限
- 关键结果与证据链
- 研究创新性
- 研究结论
- 局限性与可延伸问题
- 疾病、基因、分子、细胞、模型、方法等标签

笔记优先使用中文，但保留英文题名、DOI、关键技术名词、数据库名、基因/蛋白/药物名等必要英文信息。

## 脚本工具

所有脚本都在 `scripts/` 目录下，默认以当前目录作为 vault。建议显式传入 `--vault`。

### 审计知识库

```bash
python3 scripts/audit_literature_vault.py --vault /path/to/vault
```

用于统计 PDF、笔记、图片和缺失链接。该脚本只读，不会修改文件。

### 验证知识库

```bash
python3 scripts/validate_literature_vault.py --vault /path/to/vault
```

用于检查核心章节、PDF wikilink、图片 wikilink 和缓存残留。验证失败时会返回非零退出码。

### 重建索引

```bash
python3 scripts/rebuild_indexes.py --vault /path/to/vault --write
```

根据文献笔记 YAML 重建：

- `00_文献总览.md`
- `01_方法学索引.md`
- `02_疾病基因方法标签索引.md`

不加 `--write` 时为 dry-run，不会写入文件。

### 渲染并插入代表性图页

```bash
python3 scripts/render_representative_figures.py --vault /path/to/vault --per-note 2 --write --insert
```

默认每篇文章选择 2 张代表性图页：

- Fig. 1 或研究设计图
- 最靠后的核心结果或转化验证主图

图片会保存到 `文献图片/<笔记名>/`，并插入到笔记对应段落，而不是新建一个统一的“代表性图表”标题。

该脚本依赖 Poppler：

```bash
brew install poppler
```

## 重要原则

- 不只读摘要，必须阅读正文、图表、方法和讨论。
- 不编造 DOI、样本量、模型、方法、数据集或结论。
- 不覆盖用户已有的无关修改。
- 不把论文全文、私人笔记或版权图片上传到公开仓库。
- 结束前必须验证链接，并清理 `.tmp`、`.cache`、`__pycache__`、`.DS_Store` 等临时文件。

## 目录说明

```text
SKILL.md                              # Skill 主说明
agents/openai.yaml                    # 默认调用提示
references/note_schema.md             # 文献笔记结构和质量标准
references/methodology_reading.md     # 方法学阅读指南
references/obsidian_vault_rules.md    # Obsidian 目录、链接和索引规则
scripts/                              # 审计、验证、索引和图片脚本
```

## 版权提醒

这个 skill 适合个人学习和本地文献管理。若公开分享笔记或图片，请遵守论文出版方版权要求，并保留必要来源信息。
