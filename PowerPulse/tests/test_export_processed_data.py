import pandas as pd
import pytest
from src.export_processed_data import (
    export_processed_csvs,
    load_and_clean_raw,
)


def test_export_processed_csvs(tmp_path):
    raw_file = tmp_path / "sample.txt"
    raw_file.write_text(
        "Date;Time;Global_active_power;Global_reactive_power;Voltage;Global_intensity;Sub_metering_1;Sub_metering_2;Sub_metering_3\n"
        "16/12/2006;17:24:00;3.0;0.2;235.0;12.0;0.0;10.0;15.0\n"
        "16/12/2006;17:25:00;6.0;0.3;236.0;24.0;0.0;20.0;30.0\n",
        encoding="utf-8",
    )

    out_dir = tmp_path / "processed"
    hourly_df, daily_df, hourly_path, daily_path = export_processed_csvs(raw_file, out_dir)

    assert hourly_path.exists()
    assert daily_path.exists()
    assert len(hourly_df) == 1
    assert len(daily_df) == 1
    assert hourly_df.loc[0, "valid_minutes"] == 2
    assert round(daily_df.loc[0, "total_kwh"], 4) == 0.15


def test_missing_required_column_raises(tmp_path):
    bad_file = tmp_path / "bad.txt"
    bad_file.write_text("Date;Time;Global_active_power\n16/12/2006;17:24:00;3.0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Missing required columns"):
        load_and_clean_raw(bad_file)
