from __future__ import annotations

from pathlib import Path

import polars as pl

from .io import read_summary_stats
from .schema import REQUIRED_COLUMNS, VALID_ALLELE_CHARS, VALID_CHROMOSOMES, ValidationReport


def _invalid_allele(value: str | None) -> bool:
    if value is None:
        return True
    normalized = value.upper().strip()
    return not normalized or any(char not in VALID_ALLELE_CHARS for char in normalized)


def validate_summary_stats(path: str | Path) -> ValidationReport:
    data = read_summary_stats(path)
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]

    if missing_columns:
        return ValidationReport(
            path=str(path),
            rows=data.height,
            columns=data.columns,
            missing_columns=missing_columns,
        )

    chr_series = data.get_column("chr").cast(pl.String).str.to_uppercase()
    invalid_chromosomes = data.filter(~chr_series.is_in(sorted(VALID_CHROMOSOMES))).height

    invalid_p_values = data.filter(
        pl.col("pval").is_null() | (pl.col("pval") < 0) | (pl.col("pval") > 1)
    ).height

    duplicate_variant_rows = data.group_by(["snpid", "chr", "bp"]).len().filter(pl.col("len") > 1)[
        "len"
    ].sum()
    duplicate_variant_rows = 0 if duplicate_variant_rows is None else int(duplicate_variant_rows)

    invalid_alleles = data.select(
        (
            pl.col("effect_allele")
            .map_elements(_invalid_allele, return_dtype=pl.Boolean)
            | pl.col("other_allele").map_elements(_invalid_allele, return_dtype=pl.Boolean)
        ).sum()
    ).item()

    null_counts = {
        column: int(count)
        for column, count in zip(
            data.columns,
            data.null_count().row(0, named=False),
            strict=True,
        )
    }

    return ValidationReport(
        path=str(path),
        rows=data.height,
        columns=data.columns,
        missing_columns=missing_columns,
        duplicate_variant_rows=duplicate_variant_rows,
        invalid_p_values=invalid_p_values,
        invalid_chromosomes=invalid_chromosomes,
        invalid_alleles=int(invalid_alleles),
        null_counts=null_counts,
    )

