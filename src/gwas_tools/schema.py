from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

REQUIRED_COLUMNS = [
    "trait",
    "study",
    "snpid",
    "chr",
    "bp",
    "effect_allele",
    "other_allele",
    "beta_or_or",
    "se",
    "pval",
]

OPTIONAL_COLUMNS = [
    "info",
    "source_file",
    "genome_build",
]

STANDARD_COLUMNS = REQUIRED_COLUMNS + OPTIONAL_COLUMNS

VALID_CHROMOSOMES = {str(value) for value in range(1, 23)} | {"X", "Y", "MT"}
VALID_ALLELE_CHARS = {"A", "C", "G", "T"}


class ValidationReport(BaseModel):
    path: str
    rows: int
    columns: list[str]
    missing_columns: list[str] = Field(default_factory=list)
    duplicate_variant_rows: int = 0
    invalid_p_values: int = 0
    invalid_chromosomes: int = 0
    invalid_alleles: int = 0
    null_counts: dict[str, int] = Field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return (
            not self.missing_columns
            and self.duplicate_variant_rows == 0
            and self.invalid_p_values == 0
            and self.invalid_chromosomes == 0
            and self.invalid_alleles == 0
        )

    def to_dict(self) -> dict[str, Any]:
        data = self.model_dump()
        data["ok"] = self.ok
        return data


class SummaryReport(BaseModel):
    path: str
    rows: int
    columns: list[str]
    traits: list[str]
    studies: list[str]
    chromosome_counts: dict[str, int]
    min_p_value: float | None
    genome_builds: list[str]
    top_hits: list[dict[str, Any]]

