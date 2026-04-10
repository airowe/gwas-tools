from __future__ import annotations

from pathlib import Path

import polars as pl


def read_summary_stats(path: str | Path) -> pl.DataFrame:
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix == ".parquet":
        data = pl.read_parquet(file_path)
    else:
        separator = "\t" if suffix in {".tsv", ".txt"} else ","
        data = pl.read_csv(file_path, separator=separator)

    return data.filter(pl.any_horizontal(pl.all().is_not_null()))
