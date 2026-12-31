import pandas as pd
from src.generate_report import generate_report


def test_generate_report_creates_outputs(tmp_path):
    raw_file = tmp_path / "sample.txt"
    raw_file.write_text(
        "Date;Time;Global_active_power;Global_reactive_power;Voltage;Global_intensity;Sub_metering_1;Sub_metering_2;Sub_metering_3\n"
        "16/12/2006;17:24:00;3.0;0.2;235.0;12.0;0.0;10.0;15.0\n"
        "18/12/2006;19:25:00;6.0;0.3;242.0;24.0;0.0;20.0;30.0\n",
        encoding="utf-8",
    )

    figures_dir = tmp_path / "reports" / "figures"
    summary_file = tmp_path / "reports" / "powerpulse_summary.md"

    df = generate_report(raw_file, figures_dir, summary_file)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert (figures_dir / "unmetered_daily_energy.png").exists()
    assert (figures_dir / "voltage_distribution.png").exists()
    assert (figures_dir / "weekday_weekend_hourly.png").exists()
    assert summary_file.exists()
    assert "PowerPulse Summary Report" in summary_file.read_text(encoding="utf-8")
