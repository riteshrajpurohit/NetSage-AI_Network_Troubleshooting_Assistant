"""
NetSage AI - Human Review & Responsible AI Audit Manager
Manages the Human-in-the-Loop review workflow, audit records, and agreement metrics.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"
REVIEWS_FILE = LOGS_DIR / "review_records.csv"
RESPONSIBLE_AI_LOG = LOGS_DIR / "responsible_ai_log.csv"

REVIEW_COLUMNS = [
    "case_id",
    "ai_root_cause",
    "human_decision",
    "final_root_cause",
    "review_comment",
    "timestamp"
]

AUDIT_COLUMNS = [
    "case_id",
    "original_ai_answer",
    "human_correction",
    "reason_for_correction",
    "final_decision",
    "timestamp"
]


def ensure_log_files():
    """Ensure log directory and review CSV files exist."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    if not REVIEWS_FILE.exists():
        pd.DataFrame(columns=REVIEW_COLUMNS).to_csv(REVIEWS_FILE, index=False)
    if not RESPONSIBLE_AI_LOG.exists():
        pd.DataFrame(columns=AUDIT_COLUMNS).to_csv(RESPONSIBLE_AI_LOG, index=False)


def load_reviews() -> pd.DataFrame:
    """Load all saved human reviews."""
    ensure_log_files()
    try:
        df = pd.read_csv(REVIEWS_FILE, dtype=str).fillna("")
        for col in REVIEW_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df
    except Exception as e:
        print(f"Error loading review records: {e}")
        return pd.DataFrame(columns=REVIEW_COLUMNS)


def save_human_review(
    case_id: str,
    ai_root_cause: str,
    human_decision: str,
    final_root_cause: str,
    review_comment: str,
    timestamp: Optional[str] = None
) -> bool:
    """
    Save or update a human review for a given case.
    If decision is 'Edited' or 'Rejected', append to responsible AI log.
    """
    ensure_log_files()
    ts = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_decision = str(human_decision).strip().capitalize()
    if clean_decision not in ["Accepted", "Edited", "Rejected"]:
        clean_decision = "Accepted"

    df_reviews = load_reviews()

    # If case already reviewed, update the record; otherwise append
    new_row = {
        "case_id": case_id.strip(),
        "ai_root_cause": ai_root_cause.strip(),
        "human_decision": clean_decision,
        "final_root_cause": final_root_cause.strip(),
        "review_comment": review_comment.strip(),
        "timestamp": ts
    }

    if not df_reviews.empty and case_id.strip() in df_reviews["case_id"].values:
        idx = df_reviews[df_reviews["case_id"] == case_id.strip()].index[0]
        for k, v in new_row.items():
            df_reviews.at[idx, k] = v
    else:
        df_reviews = pd.concat([df_reviews, pd.DataFrame([new_row])], ignore_index=True)

    df_reviews.to_csv(REVIEWS_FILE, index=False)

    # If decision was Edited or Rejected, also log to Responsible AI Audit Trail
    if clean_decision in ["Edited", "Rejected"]:
        log_audit_correction(
            case_id=case_id,
            original_ai_answer=ai_root_cause,
            human_correction=final_root_cause,
            reason_for_correction=review_comment or f"Human reviewer marked as {clean_decision}.",
            final_decision=clean_decision,
            timestamp=ts
        )

    return True


def log_audit_correction(
    case_id: str,
    original_ai_answer: str,
    human_correction: str,
    reason_for_correction: str,
    final_decision: str,
    timestamp: Optional[str] = None
) -> None:
    """Append a human correction record to responsible_ai_log.csv."""
    ensure_log_files()
    ts = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        df_audit = pd.read_csv(RESPONSIBLE_AI_LOG, dtype=str).fillna("")
    except Exception:
        df_audit = pd.DataFrame(columns=AUDIT_COLUMNS)

    new_entry = {
        "case_id": case_id.strip(),
        "original_ai_answer": original_ai_answer.strip(),
        "human_correction": human_correction.strip(),
        "reason_for_correction": reason_for_correction.strip(),
        "final_decision": final_decision.strip(),
        "timestamp": ts
    }

    df_audit = pd.concat([df_audit, pd.DataFrame([new_entry])], ignore_index=True)
    df_audit.to_csv(RESPONSIBLE_AI_LOG, index=False)


def get_case_review(case_id: str) -> Optional[Dict[str, str]]:
    """Get the saved review for a specific case if it exists."""
    df = load_reviews()
    if df.empty or "case_id" not in df.columns:
        return None
    matched = df[df["case_id"] == case_id.strip()]
    if not matched.empty:
        return matched.iloc[-1].to_dict()
    return None


def calculate_agreement_metrics(df_reviews: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """
    Calculate AI vs Human Agreement metrics:
    AI Agreement Rate = (number of Accepted AI diagnoses / total reviewed diagnoses) * 100
    """
    if df_reviews is None:
        df_reviews = load_reviews()

    if df_reviews.empty or "human_decision" not in df_reviews.columns:
        return {
            "total_reviewed": 0,
            "accepted_count": 0,
            "edited_count": 0,
            "rejected_count": 0,
            "agreement_rate": 0.0,
            "agreement_rate_str": "0.0%"
        }

    total_reviewed = len(df_reviews)
    decisions = df_reviews["human_decision"].str.strip().str.capitalize()
    accepted = int((decisions == "Accepted").sum())
    edited = int((decisions == "Edited").sum())
    rejected = int((decisions == "Rejected").sum())

    rate = (accepted / total_reviewed * 100.0) if total_reviewed > 0 else 0.0

    return {
        "total_reviewed": total_reviewed,
        "accepted_count": accepted,
        "edited_count": edited,
        "rejected_count": rejected,
        "agreement_rate": round(rate, 1),
        "agreement_rate_str": f"{round(rate, 1)}%"
    }
