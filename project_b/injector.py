import random
import numpy as np
import pandas as pd

PROBLEM_TYPES = [
    "a_renamed_or_dropped_col",
    "b_column_type_change",
    "c_date_format_switch",
    "d_lat_lon_swapped",
    "e_exact_duplicates",
    "f_near_duplicates",
    "g_null_spike_one_agency",
    "h_closed_before_created",
    "i_zip_borough_mismatch",
    "j_complaint_descriptor_mismatch",
    "k_resolution_status_contradiction",
    "l_pii_in_free_text",
]


def inject_corruption(df: pd.DataFrame, problem: str, rate: float = 0.05, seed: int = 42) -> tuple[pd.DataFrame, int]:
    """Returns (corrupted_df, n_corrupted_rows)."""
    rng = random.Random(seed)
    out = df.copy().reset_index(drop=True)
    n = max(1, int(len(out) * rate))
    idxs = rng.sample(range(len(out)), min(n, len(out)))

    if problem == "a_renamed_or_dropped_col":
        out = out.rename(columns={"incident_zip": "zip_code"})
        return out, len(out)

    elif problem == "b_column_type_change":
        out["latitude"] = out["latitude"].astype(str)
        out.loc[idxs, "latitude"] = "NOT_A_FLOAT"
        return out, len(idxs)

    elif problem == "c_date_format_switch":
        out["created_date"] = out["created_date"].astype(str)
        for i in idxs:
            val = str(out.at[i, "created_date"])[:10]
            if "-" in val:
                y, m, d = val.split("-")
                out.at[i, "created_date"] = f"{d}/{m}/{y}"
        return out, len(idxs)

    elif problem == "d_lat_lon_swapped":
        lat_vals = out.loc[idxs, "latitude"].copy()
        out.loc[idxs, "latitude"] = out.loc[idxs, "longitude"]
        out.loc[idxs, "longitude"] = lat_vals
        return out, len(idxs)

    elif problem == "e_exact_duplicates":
        dup_rows = out.iloc[idxs].copy()
        out = pd.concat([out, dup_rows], ignore_index=True)
        return out, len(dup_rows)

    elif problem == "f_near_duplicates":
        dup_rows = out.iloc[idxs].copy()
        dup_rows["descriptor"] = dup_rows["descriptor"].fillna("").astype(str) + " (reported again)"
        out = pd.concat([out, dup_rows], ignore_index=True)
        return out, len(dup_rows)

    elif problem == "g_null_spike_one_agency":
        top_agency = out["agency"].value_counts().idxmax()
        mask = out["agency"] == top_agency
        out.loc[mask, "descriptor"] = np.nan
        return out, int(mask.sum())

    elif problem == "h_closed_before_created":
        for i in idxs:
            out.at[i, "closed_date"] = "2020-01-01T00:00:00"
        return out, len(idxs)

    elif problem == "i_zip_borough_mismatch":
        out.loc[idxs, "borough"] = "MANHATTAN"
        out.loc[idxs, "incident_zip"] = "11201"  # Brooklyn ZIP
        return out, len(idxs)

    elif problem == "j_complaint_descriptor_mismatch":
        out.loc[idxs, "complaint_type"] = "Noise - Residential"
        out.loc[idxs, "descriptor"] = "Pothole on highway ramp"
        return out, len(idxs)

    elif problem == "k_resolution_status_contradiction":
        out.loc[idxs, "status"] = "Open"
        out.loc[idxs, "resolution_description"] = "The Police Department responded and closed this complaint with no further action."
        return out, len(idxs)

    elif problem == "l_pii_in_free_text":
        out.loc[idxs, "resolution_description"] = "Caller John Doe reached at 917-555-0192 or john.doe@example.com."
        return out, len(idxs)

    raise ValueError(f"Unknown problem type: {problem}")