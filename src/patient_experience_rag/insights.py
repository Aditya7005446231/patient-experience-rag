from __future__ import annotations

import pandas as pd

from .preprocessing import _detect_category, _detect_severity



def build_issue_summary(csv_path: str, top_n: int = 5) -> str:
    df = pd.read_csv(csv_path)
    if "review" not in df.columns:
        raise ValueError("CSV must contain a 'review' column")

    frame = pd.DataFrame(
        {
            "review_id": df["review_id"].astype(str),
            "category": df["review"].astype(str).map(_detect_category),
            "severity": df["review"].astype(str).map(_detect_severity),
        }
    )

    cat_counts = frame.groupby("category", as_index=False).size().sort_values("size", ascending=False)
    high_sev = frame[frame["severity"] == "high"].groupby("category", as_index=False).size()
    high_sev_map = {r["category"]: int(r["size"]) for _, r in high_sev.iterrows()}

    lines = ["Top Patient Experience Issues", ""]
    for idx, row in enumerate(cat_counts.head(top_n).itertuples(index=False), start=1):
        category = row.category
        total = int(row.size)
        high = high_sev_map.get(category, 0)
        lines.append(f"{idx}. {category}: {total} mentions (high severity: {high})")

    sample_ids = frame.head(8)["review_id"].tolist()
    lines.append("")
    lines.append("Sample evidence review IDs: " + ", ".join(sample_ids))
    return "\n".join(lines)
