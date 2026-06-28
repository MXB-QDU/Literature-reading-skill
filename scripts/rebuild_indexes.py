#!/usr/bin/env python3
"""Rebuild Obsidian literature indexes from note YAML."""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault_common import (  # noqa: E402
    ROOT_INDEXES,
    as_list,
    cell_tags,
    escape_table,
    gene_tags,
    markdown_link,
    method_tags,
    model_tags,
    parse_note,
    short_list,
    vault_path,
    list_notes,
)


METHOD_CATEGORIES = [
    (
        "单细胞/单核与细胞状态解析",
        ["单细胞", "单核", "scrna", "snrna", "seurat", "harmony", "umap", "tsne", "t-sne", "cellchat", "nichenet", "monocle", "slingshot", "cytotrace", "scenic", "拟时序", "trajectory", "细胞通讯", "rna velocity"],
        "解析细胞类型、亚群、状态转换、拟时序和细胞通讯。",
    ),
    (
        "空间组学与组织定位",
        ["空间", "visium", "spatial", "rnascope", "组织定位"],
        "把表达、细胞状态和互作关系放回组织空间。",
    ),
    (
        "多组学、转录组与蛋白组整合",
        ["多组学", "rna-seq", "转录组", "bulk", "蛋白", "proteom", "lc-ms", "atac", "甲基化"],
        "连接 RNA、蛋白、表观遗传、代谢或临床表型以筛选候选机制。",
    ),
    (
        "遗传流行病学、GWAS 与 MR",
        ["gwas", "孟德尔", "mr", "eqtl", "pqtl", "smr", "prs", "遗传"],
        "用遗传变异、QTL 或风险评分推断风险结构和因果方向。",
    ),
    (
        "机器学习、深度学习与计算模型",
        ["机器学习", "深度学习", "transformer", "随机森林", "xgboost", "svm", "lasso", "cox", "预测", "模型", "聚类", "nmf", "算法", "表示学习"],
        "用于分型、预测、特征筛选、表示学习和复杂行为/细胞状态建模。",
    ),
    (
        "功能扰动、因果验证与谱系追踪",
        ["敲低", "敲除", "过表达", "shrna", "sirna", "crispr", "rescue", "救援", "抑制剂", "阻断", "干预", "谱系", "cre", "示踪", "药物", "中和抗体"],
        "用扰动、药物或谱系追踪验证候选因素是否驱动表型。",
    ),
    (
        "动物模型与体内干预",
        ["动物", "小鼠", "大鼠", "猕猴", "灵长", "macaque", "rat", "mouse", "c57", "模型", "体内", "注射"],
        "在完整组织和机体环境中验证机制、药物或细胞/EV干预。",
    ),
    (
        "组织学、细胞实验与分子验证",
        ["免疫", "western", "qpcr", "pcr", "elisa", "流式", "facs", "he", "masson", "染色", "tunel", "cck", "克隆", "edu", "alp", "co-ip", "显微"],
        "把计算或组学发现落到可重复的组织、细胞和分子读数。",
    ),
    (
        "影像、行为学与力学生物学",
        ["micro-ct", "ct", "mri", "spect", "pet", "影像", "行为", "rotarod", "treadmill", "actigraph", "力学", "机械", "运动"],
        "量化结构、动物行为、运动功能或力学性质。",
    ),
    (
        "胞外囊泡与分泌因子研究",
        ["胞外囊泡", "ev", "exosome", "外泌体", "nta", "透射电镜", "tsg101", "cd9", "cd81", "分泌因子", "条件培养基"],
        "分析 EV、外泌体或分泌因子作为细胞间通讯和治疗载体的作用。",
    ),
    (
        "综述与概念框架",
        ["综述", "review", "框架总结", "概念框架"],
        "建立领域地图、概念模型和研究问题清单。",
    ),
]


def link(note: dict) -> str:
    return markdown_link(note["_stem"])


def pdf_link(note: dict) -> str:
    raw = str(note.get("原文PDF") or "")
    if raw.startswith("[["):
        return raw.split("|", 1)[0] + "]]" if "|" in raw else raw
    return raw


def journal_year(note: dict) -> str:
    return f"{note.get('期刊') or '未识别'} / {note.get('年份') or '未识别'}"


def build_overview(notes: list[dict]) -> str:
    lines = [
        "# 文献总览",
        "",
        f"本库当前共有 **{len(notes)}** 篇文献笔记。索引根据每篇笔记 YAML 生成。",
        "",
        "## 使用方式",
        "",
        "- 先看 `01_方法学索引.md`，按方法路线进入对应文献。",
        "- 查疾病、模型、基因、分子或方法标签时，看 `02_疾病基因方法标签索引.md`。",
        "- 组会前优先看“研究问题与研究思路”“研究结论”“创新性”和“快速复习卡片”。",
        "",
        "## 文献清单",
        "",
        "| 序号 | 文献笔记 | 疾病/模型标签 | 基因/分子标签 | 研究类型 | 方法标签 | 期刊/年份 | DOI | 原文 PDF |",
        "|---:|---|---|---|---|---|---|---|---|",
    ]
    for i, note in enumerate(notes, 1):
        lines.append(
            "| {i} | {title} | {disease} | {genes} | {rtype} | {methods} | {jy} | {doi} | {pdf} |".format(
                i=i,
                title=escape_table(link(note)),
                disease=escape_table(short_list(model_tags(note), 4)),
                genes=escape_table(short_list(gene_tags(note), 5, empty="gene")),
                rtype=escape_table(note.get("研究类型") or "见笔记正文"),
                methods=escape_table(short_list(method_tags(note), 5)),
                jy=escape_table(journal_year(note)),
                doi=escape_table(note.get("DOI") or ""),
                pdf=escape_table(pdf_link(note)),
            )
        )
    return "\n".join(lines) + "\n"


def build_method_index(notes: list[dict]) -> str:
    grouped: dict[str, list[dict]] = {name: [] for name, _, _ in METHOD_CATEGORIES}
    hits: dict[str, collections.Counter] = {name: collections.Counter() for name, _, _ in METHOD_CATEGORIES}
    for note in notes:
        tags = method_tags(note)
        low = " ".join(tags).lower()
        for name, keys, _ in METHOD_CATEGORIES:
            if any(key.lower() in low for key in keys):
                grouped[name].append(note)
                for tag in tags:
                    if any(key.lower() in tag.lower() for key in keys):
                        hits[name][tag] += 1

    lines = [
        "# 方法学索引",
        "",
        "这个索引按“方法能解决什么问题”组织，由文献笔记 YAML 方法标签归类生成。",
        "",
        "## 方法选择速查",
        "",
        "| 方法路线 | 核心用途 | 文献数 |",
        "|---|---|---:|",
    ]
    for name, _, desc in METHOD_CATEGORIES:
        lines.append(f"| {name} | {desc} | {len(grouped[name])} |")
    lines += ["", "## 按方法进入文献"]
    for name, _, desc in METHOD_CATEGORIES:
        lines += ["", f"### {name}", "", f"- **核心用途**：{desc}"]
        common = "，".join([f"{k}（{v}）" for k, v in hits[name].most_common(8)])
        if common:
            lines.append(f"- **常见具体标签**：{common}")
        for note in grouped[name]:
            lines.append(f"- {link(note)}（{note.get('研究类型') or '见笔记正文'}）")
    return "\n".join(lines) + "\n"


def build_tag_section(title: str, getter: Callable[[dict], list[str]], notes: list[dict], threshold: int) -> list[str]:
    index: dict[str, list[dict]] = collections.defaultdict(list)
    for note in notes:
        for tag in getter(note):
            if tag:
                index[tag].append(note)
    repeated = [(tag, values) for tag, values in index.items() if len(values) >= threshold]
    repeated.sort(key=lambda item: (-len(item[1]), item[0]))
    lines = ["", f"## {title}"]
    for tag, values in repeated:
        lines += ["", f"### {tag}（{len(values)}）"]
        for note in sorted(values, key=lambda item: item["_stem"]):
            lines.append(f"- {link(note)}")
    singletons = sum(1 for values in index.values() if len(values) < threshold)
    if singletons:
        lines += ["", f"> 另有 {singletons} 个出现少于 {threshold} 次的特异标签，保留在对应笔记 YAML 中。"]
    return lines


def build_tag_index(notes: list[dict], threshold: int) -> str:
    lines = [
        "# 疾病基因方法标签索引",
        "",
        f"本索引根据各文献笔记 YAML 生成。为保持可读性，默认展开出现 **{threshold} 次及以上** 的标签。",
        "",
        "## 标签总览",
        "",
        f"- 文献笔记：{len(notes)} 篇",
    ]
    lines += build_tag_section("按疾病/模型标签", model_tags, notes, threshold)
    lines += build_tag_section("按基因/分子标签", gene_tags, notes, threshold)
    lines += build_tag_section("按方法标签", method_tags, notes, threshold)
    if any(cell_tags(note) for note in notes):
        lines += build_tag_section("按细胞/过程标签", cell_tags, notes, threshold)
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", default=".", help="Vault root. Defaults to current directory.")
    parser.add_argument("--write", action="store_true", help="Write indexes. Without this, dry-run only.")
    parser.add_argument("--min-tag-count", type=int, default=2, help="Minimum count for expanded tag index sections.")
    parser.add_argument("--preview-lines", type=int, default=8, help="Preview this many lines per file in dry-run.")
    args = parser.parse_args()

    vault = vault_path(args.vault)
    notes = [parse_note(path) for path in list_notes(vault)]
    outputs = {
        ROOT_INDEXES[0]: build_overview(notes),
        ROOT_INDEXES[1]: build_method_index(notes),
        ROOT_INDEXES[2]: build_tag_index(notes, args.min_tag_count),
    }

    if args.write:
        for name, content in outputs.items():
            (vault / name).write_text(content, encoding="utf-8")
            print(f"Wrote {name} ({len(content.splitlines())} lines)")
    else:
        print(f"Dry-run: {len(notes)} notes would rebuild {', '.join(ROOT_INDEXES)}")
        for name, content in outputs.items():
            print(f"\n--- {name} preview ---")
            print("\n".join(content.splitlines()[: args.preview_lines]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
