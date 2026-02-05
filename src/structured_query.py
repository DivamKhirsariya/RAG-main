import pandas as pd
from src.config import DATA_DIR

CSV_PATH = DATA_DIR / "csv_files/healthcare_dataset.csv"

# Load once
df = pd.read_csv(CSV_PATH)

# Normalize column names and values (VERY important)
df.columns = [c.strip().lower() for c in df.columns]
df["medical condition"] = df["medical condition"].str.lower().str.strip()


def count_patients_with_condition(condition: str) -> int:
    condition = condition.lower().strip()
    count = int((df["medical condition"] == condition).sum())
    return count, str(CSV_PATH.name)
