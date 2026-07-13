"""
Stage 1 — Data Understanding / "sequencing" a Business Genome (SDD section 6,
Stage 1; PRD Module 1). Phase 2 scope: validate a CSV, detect which of the
five dataset types it is, and produce a preview. Deeper schema inference
(entity relationships across files, unified business model) is Phase 3/4
work, once there's a dashboard/diagnosis consumer for it.
"""
from dataclasses import dataclass, field

import pandas as pd

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB — generous for a hackathon demo CSV
MAX_PREVIEW_ROWS = 8

# Column signatures used to auto-detect dataset_type. Matched case-insensitively
# against the CSV's header; the type with the most overlapping signature
# columns wins. Ties and no-matches fall back to "general" — the dashboard/
# diagnosis stages (Phase 3/4) degrade gracefully on "general" data rather
# than guessing wrong. Tuned against sample_data/*.csv.
DATASET_SIGNATURES: dict[str, set[str]] = {
    "sales": {"order_id", "total_amount", "quantity", "unit_price"},
    "customers": {"customer_id", "signup_date", "churned", "segment"},
    "support": {"ticket_id", "satisfaction_score", "resolved_at", "priority"},
    "inventory": {"stock_level", "reorder_point", "stockout_flag", "warehouse"},
    "marketing": {"impressions", "clicks", "spend", "channel"},
}


class CSVValidationError(Exception):
    """Raised when an uploaded file fails validation before parsing."""


@dataclass
class ParsedDataset:
    dataset_type: str
    row_count: int
    columns: list[str]
    preview: list[dict] = field(default_factory=list)
    missing_values: dict[str, int] = field(default_factory=dict)


def validate_extension(filename: str) -> None:
    if not filename.lower().endswith(".csv"):
        raise CSVValidationError("Only .csv files are supported.")


def validate_size(size_bytes: int) -> None:
    if size_bytes == 0:
        raise CSVValidationError("File is empty.")
    if size_bytes > MAX_FILE_SIZE_BYTES:
        mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        raise CSVValidationError(f"File exceeds the {mb}MB limit for this demo.")


def detect_dataset_type(columns: list[str]) -> str:
    normalized = {c.strip().lower() for c in columns}
    best_type, best_score = "general", 0
    for dataset_type, signature in DATASET_SIGNATURES.items():
        score = len(signature & normalized)
        if score > best_score:
            best_type, best_score = dataset_type, score
    return best_type


def parse_csv(file_path: str) -> ParsedDataset:
    """
    Reads a CSV already validated and saved to disk, and returns everything
    the Upload API needs: detected type, row count, columns, a preview, and
    a missing-value count per column (surfaced later so Diagnosis can flag
    data-quality issues rather than silently producing bad health scores).
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as exc:  # pandas raises several distinct error types
        raise CSVValidationError(f"Could not parse CSV: {exc}") from exc

    if df.shape[1] == 0:
        raise CSVValidationError("File has no columns.")
    if df.shape[0] == 0:
        raise CSVValidationError("File has a header but no data rows.")

    dataset_type = detect_dataset_type(list(df.columns))
    preview_df = df.head(MAX_PREVIEW_ROWS).fillna("")
    preview = preview_df.astype(str).to_dict(orient="records")
    missing_values = {col: int(df[col].isna().sum()) for col in df.columns}

    return ParsedDataset(
        dataset_type=dataset_type,
        row_count=int(df.shape[0]),
        columns=list(df.columns),
        preview=preview,
        missing_values=missing_values,
    )
