from __future__ import annotations

from pathlib import Path

from .io import read_summary_stats
from .schema import SummaryReport


def summarize_summary_stats(path: str | Path, top_n: int = 10) -> SummaryReport:
    data = read_summary_stats(path)

    top_hits = []
    required_top_hit_columns = {"snpid", "chr", "bp", "pval"}
    if required_top_hit_columns.issubset(set(data.columns)):
        top_hits = (
            data.sort("pval")
            .select([column for column in ["snpid", "chr", "bp", "pval", "trait", "study"] if column in data.columns])
            .head(top_n)
            .to_dicts()
        )

    chromosome_counts = {}
    if "chr" in data.columns:
        chromosome_counts = {
            str(key): int(value)
            for key, value in zip(
                data.group_by("chr").len().sort("chr").get_column("chr").to_list(),
                data.group_by("chr").len().sort("chr").get_column("len").to_list(),
                strict=True,
            )
        }

    traits = sorted({str(value) for value in data.get_column("trait").drop_nulls().to_list()}) if "trait" in data.columns else []
    studies = sorted({str(value) for value in data.get_column("study").drop_nulls().to_list()}) if "study" in data.columns else []
    genome_builds = (
        sorted({str(value) for value in data.get_column("genome_build").drop_nulls().to_list()})
        if "genome_build" in data.columns
        else []
    )
    min_p_value = float(data.get_column("pval").min()) if "pval" in data.columns and data.height else None

    return SummaryReport(
        path=str(path),
        rows=data.height,
        columns=data.columns,
        traits=traits,
        studies=studies,
        chromosome_counts=chromosome_counts,
        min_p_value=min_p_value,
        genome_builds=genome_builds,
        top_hits=top_hits,
    )

