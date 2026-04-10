# gwas-tools

Lightweight tooling for genome-wide association study summary statistics.

## What this does

- Loads TSV, CSV, or Parquet summary statistic files
- Validates a minimal common schema
- Runs basic QC checks
- Produces a compact summary report with top hits

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .[dev]
gwas-tools validate data/sample/pgc_mdd_sample.tsv
gwas-tools summarize data/sample/pgc_mdd_sample.tsv
```

## Schema

The internal schema uses these fields:

- `trait`
- `study`
- `snpid`
- `chr`
- `bp`
- `effect_allele`
- `other_allele`
- `beta_or_or`
- `se`
- `pval`
- `info`
- `source_file`
- `genome_build`

## Current scope

This is a v0 scaffold intended to be small, reproducible, and easy to extend.

