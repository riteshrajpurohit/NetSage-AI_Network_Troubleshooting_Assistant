"""
NetSage AI - Data Loader Module
Handles loading, caching, and validating network troubleshooting cases and audit logs.
"""

from pathlib import Path
from typing import Dict, List, Optional
import os
import pandas as pd

# Define base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
CASES_FILE = DATA_DIR / "cases.csv"
RESPONSIBLE_AI_LOG = LOGS_DIR / "responsible_ai_log.csv"
REVIEWS_FILE = LOGS_DIR / "review_records.csv"

REQUIRED_CASE_COLUMNS = [
    "case_id",
    "issue_type",
    "symptom",
    "topology_note",
    "show_output",
    "expected_fault",
    "osi_layer",
    "concept",
    "severity",
]


def ensure_directories():
    """Ensure data and log directories exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def load_cases(file_path: Optional[Path] = None) -> pd.DataFrame:
    """
    Load cases from CSV file.
    Returns a pandas DataFrame.
    """
    ensure_directories()
    target_path = file_path or CASES_FILE
    if not target_path.exists():
        # Return empty DataFrame with required columns if file not found
        return pd.DataFrame(columns=REQUIRED_CASE_COLUMNS)

    try:
        df = pd.read_csv(target_path, dtype=str).fillna("")
        # Verify required columns exist
        missing_cols = [c for c in REQUIRED_CASE_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns in dataset: {missing_cols}")
        return df
    except Exception as e:
        print(f"Error loading cases from {target_path}: {e}")
        return pd.DataFrame(columns=REQUIRED_CASE_COLUMNS)


def get_case_by_id(case_id: str, df: Optional[pd.DataFrame] = None) -> Optional[Dict[str, str]]:
    """Retrieve a single case dictionary by case_id."""
    if df is None:
        df = load_cases()
    if df.empty or "case_id" not in df.columns:
        return None
    matched = df[df["case_id"].str.strip() == case_id.strip()]
    if not matched.empty:
        return matched.iloc[0].to_dict()
    return None


def get_unique_issue_types(df: Optional[pd.DataFrame] = None) -> List[str]:
    """Return sorted list of unique issue categories."""
    if df is None:
        df = load_cases()
    if df.empty or "issue_type" not in df.columns:
        return []
    return sorted([t for t in df["issue_type"].dropna().unique() if t])


def get_unique_severities(df: Optional[pd.DataFrame] = None) -> List[str]:
    """Return list of severities in standard hierarchy."""
    if df is None:
        df = load_cases()
    if df.empty or "severity" not in df.columns:
        return ["Low", "Medium", "High", "Critical"]
    severities = df["severity"].dropna().unique().tolist()
    order = ["Low", "Medium", "High", "Critical"]
    return [s for s in order if s in severities] + [s for s in severities if s not in order]


def load_responsible_ai_log(file_path: Optional[Path] = None) -> pd.DataFrame:
    """Load the responsible AI correction log."""
    ensure_directories()
    target_path = file_path or RESPONSIBLE_AI_LOG
    if not target_path.exists():
        cols = ["case_id", "original_ai_answer", "human_correction", "reason_for_correction", "final_decision", "timestamp"]
        return pd.DataFrame(columns=cols)
    try:
        return pd.read_csv(target_path, dtype=str).fillna("")
    except Exception as e:
        print(f"Error loading responsible AI log: {e}")
        cols = ["case_id", "original_ai_answer", "human_correction", "reason_for_correction", "final_decision", "timestamp"]
        return pd.DataFrame(columns=cols)
