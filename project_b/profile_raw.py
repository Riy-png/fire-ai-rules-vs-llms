import urllib.parse
import urllib.request
from pathlib import Path
import pandas as pd

DATA_DIR = Path("project_b/data")
CSV_PATH = DATA_DIR / "nyc_311_2023_sample.csv"

# Properly URL-encoded 10,000-row slice of calendar year 2023 NYC 311 Service Requests
_params = urllib.parse.urlencode({
    "$where": "created_date >= '2023-01-01T00:00:00' AND created_date < '2024-01-01T00:00:00'",
    "$limit": 10000,
})
SOCRATA_URL = f"https://data.cityofnewyork.us/resource/erm2-nwe9.csv?{_params}"

COLS_OF_INTEREST = [
    "unique_key", "created_date", "closed_date", "agency",
    "complaint_type", "descriptor", "incident_zip", "borough",
    "status", "resolution_description", "latitude", "longitude",
]


def download_sample() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CSV_PATH.exists():
        print("Downloading 10,000-row NYC 311 (2023) sample...")
        urllib.request.urlretrieve(SOCRATA_URL, CSV_PATH)
        print(f"Saved to {CSV_PATH}")
    return CSV_PATH


def profile_raw(df: pd.DataFrame) -> None:
    print(f"\n=== Raw NYC 311 (2023) Profile (n={len(df):,} rows) ===")
    missing = df.isna().sum()
    print("\n1. Missing / Null Counts:")
    for col, cnt in missing[missing > 0].items():
        print(f"   - {col}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

    # Closed before created
    c_dt = pd.to_datetime(df["created_date"], errors="coerce")
    cl_dt = pd.to_datetime(df["closed_date"], errors="coerce")
    bad_dates = df[(cl_dt.notna()) & (cl_dt < c_dt)]
    print(f"\n2. Closed date earlier than created date: {len(bad_dates):,}")

    # Exact duplicate unique_key
    dups = df.duplicated(subset=["unique_key"]).sum()
    print(f"3. Duplicate unique_key rows: {dups:,}")

    # Unspecified borough / invalid zip
    unspec = (df["borough"].fillna("").str.upper().isin(["", "UNSPECIFIED"])).sum()
    print(f"4. Missing/UNSPECIFIED borough: {unspec:,}")

    # Status Closed but missing resolution description
    closed_no_res = df[
        (df["status"].str.lower() == "closed") & (df["resolution_description"].isna())
    ].shape[0]
    print(f"5. Closed status with null resolution_description: {closed_no_res:,}")


if __name__ == "__main__":
    path = download_sample()
    df = pd.read_csv(path, low_memory=False)
    keep = [c for c in COLS_OF_INTEREST if c in df.columns]
    profile_raw(df[keep])