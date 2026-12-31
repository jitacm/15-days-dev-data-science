import pandas as pd
import pytest
from src.tariff_simulator import (
    classify_tou_window,
    simulate_tou_bill,
    run_scenarios,
    save_savings_chart,
)


def test_classify_tou_window():
    assert classify_tou_window(2) == "off_peak"
    assert classify_tou_window(12) == "standard"
    assert classify_tou_window(19) == "peak"
    assert classify_tou_window(23) == "off_peak"


def test_simulate_tou_bill_and_shift():
    sample = pd.DataFrame({
        "hour": [2, 12, 19],
        "kwh": [10.0, 10.0, 20.0],
    })

    base = simulate_tou_bill(sample, off_peak_rate=4.0, standard_rate=7.0, peak_rate=10.0, shift_pct=0.0)
    assert round(base["baseline_bill"], 2) == 310.0
    assert base["savings"] == 0.0

    shifted = simulate_tou_bill(sample, off_peak_rate=4.0, standard_rate=7.0, peak_rate=10.0, shift_pct=25.0)
    assert round(shifted["shifted_kwh"], 2) == 5.0
    assert round(shifted["simulated_bill"], 2) == 280.0
    assert round(shifted["savings"], 2) == 30.0


def test_invalid_inputs_raise():
    sample = pd.DataFrame({"hour": [19], "kwh": [5.0]})

    with pytest.raises(ValueError, match="must be positive"):
        simulate_tou_bill(sample, off_peak_rate=-1.0, standard_rate=7.0, peak_rate=10.0)

    with pytest.raises(ValueError, match="between 0 and 100"):
        simulate_tou_bill(sample, off_peak_rate=4.0, standard_rate=7.0, peak_rate=10.0, shift_pct=120.0)


def test_run_scenarios_and_chart(tmp_path):
    sample = pd.DataFrame({
        "hour": [2, 12, 19],
        "kwh": [10.0, 10.0, 20.0],
    })

    scenarios = run_scenarios(sample, 4.0, 7.0, 10.0, [0, 10, 20])
    assert len(scenarios) == 3
    assert scenarios.loc[2, "savings"] > scenarios.loc[1, "savings"]

    chart_file = tmp_path / "tou_savings.png"
    out = save_savings_chart(scenarios, chart_file)
    assert out.exists()
