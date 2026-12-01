import pandas as pd
from pathlib import Path


def export_workbook(
    sheets: dict[str, pd.DataFrame],
    output_path: Path,
    include_index: bool = False
) -> None:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with pd.ExcelWriter(
        output_path,
        engine="openpyxl"
    ) as writer:

        for sheet_name, df in sheets.items():

            data = df.copy()

            if isinstance(data.columns, pd.MultiIndex):
                data.columns = [
                    "_".join(map(str, column))
                    for column in data.columns
                ]

            data.to_excel(
                writer,
                sheet_name=sheet_name,
                index=include_index
            )