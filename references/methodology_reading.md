# Methodology Reading Guide

Use this reference when analyzing methods and deciding what to emphasize in a note.

## Read Methods as an Evidence Chain

For each paper, identify:

1. **Question type**
   - Atlas/resource, mechanism, intervention, diagnostic/prognostic model, computational method, clinical association, review.
2. **Discovery layer**
   - Single-cell, spatial, bulk RNA-seq, proteomics, metabolomics, GWAS/MR, imaging, clinical cohort, behavioral assay.
3. **Prioritization layer**
   - Differential expression, enrichment, trajectory, cell communication, machine learning, network analysis, multi-omics overlap.
4. **Causal or functional layer**
   - Knockdown, knockout, overexpression, inhibitor, neutralizing antibody, rescue, lineage tracing, transplantation, in vivo intervention.
5. **Translation layer**
   - Human samples, nonhuman primates, external cohorts, organoids, explants, clinically relevant endpoints.

## What to Extract

- Sample source, model, age/sex/species, disease stage, group size if important.
- Method name and exact purpose.
- Why the method fits the research question.
- Controls, randomization/blinding, batch correction, validation cohort, and statistical threshold.
- What result depends on which method.
- Which claims remain correlational.

## Reuse Guidance

Write method applicability in “when useful / caution” form:

- **Single-cell or single-nucleus RNA-seq**: useful for cell heterogeneity and state transitions; check dissociation bias, annotation, batch integration, and sample count.
- **Spatial transcriptomics or histology mapping**: useful for localization and niche interpretation; check resolution and overinterpretation of proximity.
- **Multi-omics integration**: useful for candidate prioritization; check sample matching and cross-layer validation.
- **Machine learning**: useful for prediction, feature selection, and behavior/state classification; check leakage, external validation, and interpretability.
- **MR/GWAS/QTL**: useful for causal direction under genetic assumptions; check pleiotropy, instrument strength, and population match.
- **Animal models**: useful for in vivo mechanism; check human relevance, sex/age, induction method, and intervention timing.
- **Functional perturbation**: useful for causality; look for bidirectional tests, rescue, dose/time window, and off-target concerns.
- **EV/secretome work**: check EV purity, particle/protein dose, cargo causality, biodistribution, batch stability, and immune risk.

## Figure Selection Heuristic

- First representative image: study design, workflow, main atlas, or central method figure.
- Second representative image: strongest mechanism, intervention, translational result, or model summary.
- Prefer main figures over extended/supplementary figures.
- Use full-page PNGs by default to preserve captions and context.
