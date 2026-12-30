import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw/api_response.json")
CLEAN_OUT = Path("data/output/scored_alerts.json")
AUDIT_OUT = Path("data/output/audit_log.json")


def tokenize_account(account_number: str) -> str:
    digest = hashlib.sha256(account_number.encode("utf-8")).hexdigest()[:12]
    last_four = account_number[-4:]
    return f"tok_{digest}_{last_four}"


def run_pipeline(raw_path: Path = RAW_PATH) -> dict:
    with raw_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    request_id = payload["request_id"]
    raw_df = pd.DataFrame(payload["alerts"])
    raw_count = len(raw_df)

    raw_df["account_token"] = (
        raw_df["account_number"].astype(str).map(tokenize_account)
    )
    clean_df = raw_df.drop(columns=["account_number", "customer_email"]).copy()

    clean_df["channel"] = clean_df["channel"].str.strip().str.upper()
    clean_df["country"] = clean_df["country"].str.strip().str.upper()
    clean_df = clean_df.drop_duplicates(subset=["alert_id"], keep="first")

    clean_df["amount"] = pd.to_numeric(clean_df["amount"], errors="coerce")
    valid_mask = clean_df["amount"].notna() & (clean_df["amount"] > 0)
    quarantined_ids = clean_df.loc[~valid_mask, "alert_id"].tolist()
    valid_df = clean_df.loc[valid_mask].copy()

    amounts = valid_df["amount"].to_numpy(dtype=np.float64)
    valid_df["log_amount"] = np.round(np.log1p(amounts), 4)

    high_risk = (amounts >= 2500.0) | (
        (valid_df["country"].to_numpy() != "US") & (amounts >= 1000.0)
    )
    medium_risk = (amounts >= 250.0) & (~high_risk)
    valid_df["risk_tier"] = np.select(
        [high_risk, medium_risk],
        ["HIGH", "MEDIUM"],
        default="LOW",
    )

    acct_group = valid_df.groupby("account_token")["amount"]
    valid_df["account_alert_count"] = acct_group.transform("count").astype(int)
    valid_df["account_total_amount"] = np.round(
        acct_group.transform("sum").to_numpy(dtype=np.float64), 2
    )

    acct_mean = acct_group.transform("mean").to_numpy(dtype=np.float64)
    acct_std = acct_group.transform("std").fillna(0.0).to_numpy(dtype=np.float64)
    z_scores = np.where(
        acct_std > 0,
        (amounts - acct_mean) / np.where(acct_std > 0, acct_std, 1.0),
        0.0,
    )
    valid_df["amount_z_score"] = np.round(z_scores, 4)

    CLEAN_OUT.parent.mkdir(parents=True, exist_ok=True)
    records = valid_df.to_dict(orient="records")
    with CLEAN_OUT.open("w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2)

    audit_entry = {
        "request_id": request_id,
        "processed_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_records": int(raw_count),
        "deduplicated_records": int(len(clean_df)),
        "valid_records": int(len(valid_df)),
        "quarantined_alert_ids": quarantined_ids,
        "high_risk_count": int(np.sum(valid_df["risk_tier"].to_numpy() == "HIGH")),
    }
    with AUDIT_OUT.open("w", encoding="utf-8") as handle:
        json.dump(audit_entry, handle, indent=2)

    return audit_entry


if __name__ == "__main__":
    summary = run_pipeline()
    print(json.dumps(summary, indent=2))

