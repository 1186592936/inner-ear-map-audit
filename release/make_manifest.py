"""Assemble a frozen, portable benchmark release manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil

import pandas as pd


SCRIPTS = [
    "database_audit.py",
    "wp1_ncbi_mapping.py",
    "wp1_hcop_audit.py",
    "wp3_evaluate_utricle.py",
    "wp4_native_finetune.py",
    "wp4_native_embeddings.py",
    "wp4_native_label_budget.py",
    "wp4_native_head_full_paired.py",
    "wp5_gse137299_prepare.py",
    "wp5_gse137299_reannotate.py",
    "wp5_gse137299_representability.py",
    "wp6_conventional_baselines.py",
    "wp6_scanvi_baseline.py",
    "wp6_controlled_mapping_interventions.py",
    "wp6_module_audit.py",
    "wp6_composite_risk_score.py",
    "build_manuscript_figures.py",
    "build_jcr1_manuscript.py",
]

TABLES = [
    "work/wp1/wp1_ncbi_representability_summary.csv",
    "work/wp1/wp1_ncbi_expression_weighted.csv",
    "work/wp1/wp1_hcop_summary.json",
    "work/gse137299/representability/GSE137299_stage_visible_expression_summary.csv",
    "work/gse137299/reannotation/GSE137299_marker_reannotation_summary.csv",
    "work/wp3/wp3_utricle_metrics.csv",
    "work/wp3/wp3_human_metrics.csv",
    "work/wp6/baselines/conventional_baselines_metrics.csv",
    "work/wp6/baselines/foundation_vs_baseline_paired_bootstrap.csv",
    "work/wp6/statistics/sample_level_exact_signflip_tests.csv",
    "work/wp6/baselines/scanvi_metrics.csv",
    "work/wp6/baselines/scanvi_nlayers2_latent10_70_60/scanvi_metrics.csv",
    "work/wp6/baselines/scanvi_nlayers2_latent30_150_100/scanvi_metrics.csv",
    "work/wp6/baselines/scanvi_short_sensitivity/scanvi_metrics.csv",
    "work/wp6/controlled/controlled_intervention_summary.csv",
    "work/wp6/controlled/controlled_intervention_paired_seed_deltas.csv",
    "work/wp6/controlled/controlled_intervention_metrics_by_seed.csv",
    "work/wp6/modules/module_mapping_summary.csv",
    "work/wp6/modules/module_gene_audit.csv",
    "work/wp6/modules/biotype_mapping_summary.csv",
    "work/wp6/modules/adjusted_module_hcop_loss_logistic.csv",
    "work/wp6/risk_score/composite_risk_validation_metrics.csv",
    "work/wp4/native_context/native_full_finetune_fresh_runs.csv",
    "work/wp4/native_context/native_label_budget_summary.csv",
    "work/wp4/native_context/native_head_full_paired_fresh.csv",
    "work/wp4/native_context/native_head_full_paired_fresh_summary.csv",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    args = parser.parse_args()
    root = pathlib.Path(args.root).resolve()
    pkg = root / "software_package"
    table_dir = pkg / "benchmark_tables"
    script_dir = pkg / "scripts"
    table_dir.mkdir(parents=True, exist_ok=True)
    script_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for rel in TABLES:
        src = root / rel
        if not src.exists():
            continue
        dst = table_dir / src.name
        shutil.copyfile(src, dst)
        rows.append(
            {
                "source": rel,
                "release_path": str(dst.relative_to(root)),
                "bytes": dst.stat().st_size,
                "sha256": sha256(dst),
            }
        )
    pd.DataFrame(rows).to_csv(table_dir / "benchmark_tables_manifest.csv", index=False)

    for name in SCRIPTS:
        src = root / "work/scripts" / name
        if src.exists():
            shutil.copyfile(src, script_dir / name)

    models = []
    for path in [
        root / "work/models/Geneformer-V2-104M/model.safetensors",
        root / "work/models/Geneformer-V2-104M/config.json",
        root / "work/data/Geneformer_gc104M_token_dictionary.pkl",
        root / "work/data/Geneformer_gc104M_gene_median.pkl",
        root / "work/models/scGPT_whole_human/best_model.pt",
        root / "work/models/scGPT_whole_human/vocab.json",
        root / "work/models/scGPT_whole_human/args.json",
    ]:
        if path.exists():
            models.append(
                {
                    "path": str(path.relative_to(root)),
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                }
            )
    pd.DataFrame(models).to_csv(pkg / "model_hashes.csv", index=False)
    audit_path = root / "outputs/数据库完整性审计.csv"
    if audit_path.exists():
        audit = pd.read_csv(audit_path)
        audit.to_csv(pkg / "public_data_hashes.csv", index=False)
    meta = {
        "release_version": "0.1.0",
        "frozen_date": "2026-12-26",
        "benchmark_tables": len(rows),
        "models_hashed": len(models),
        "license": "MIT for original software; GEO/gEAR data and model weights retain source terms",
    }
    (pkg / "release_metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
