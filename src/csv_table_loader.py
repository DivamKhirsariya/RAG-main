import pandas as pd
from langchain_core.documents import Document
from pathlib import Path
from typing import List


def load_csv_as_table(csv_path: Path, rows_per_chunk: int = 100) -> List[Document]:
    df = pd.read_csv(csv_path)

    documents = []
    columns = list(df.columns)

    for start in range(0, len(df), rows_per_chunk):
        chunk_df = df.iloc[start:start + rows_per_chunk]# [0:100], [100:200], etc.

        rows_text = []
        for _, row in chunk_df.iterrows():#_ ignores row index, row contains column-value mapping
            row_text = ", ".join(
                f"{col}: {row[col]}" for col in columns
            )
            rows_text.append(row_text)

        content = f"""
Table: {csv_path.name}

Columns:
{', '.join(columns)}

Rows:
""" + "\n".join(rows_text)

        documents.append(
            Document(
                page_content=content.strip(),
                metadata={
                    "source": str(csv_path),
                    "file_type": "csv",
                    "row_range": f"{start}-{start + len(chunk_df) - 1}"
                }
            )
        )

    return documents