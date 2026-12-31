from pathlib import Path
import pandas as pd


RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "household_power_consumption.txt"
MISSING_MARKERS = ["?", "None", "null", ""]


def load_daily_kwh(file_path=RAW_FILE):
    df = pd.read_csv(
        file_path,
        sep=";",
        na_values=MISSING_MARKERS,
        low_memory=False,
    )
    df["timestamp"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Time"].astype(str),
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce",
    )
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
    df = df.drop_duplicates(subset=["timestamp"], keep="first").copy()
    df["Global_active_power"] = pd.to_numeric(df["Global_active_power"], errors="coerce")
    df = df.dropna(subset=["Global_active_power"]).copy()

    # Global_active_power is in kW sampled every minute -> divide by 60 for kWh
    df["kwh"] = df["Global_active_power"] / 60.0
    df["date"] = df["timestamp"].dt.normalize()

    daily = (
        df.groupby("date", as_index=False)
        .agg(total_kwh=("kwh", "sum"), readings=("kwh", "count"))
        .sort_values("date")
        .reset_index(drop=True)
    )
    daily["total_kwh"] = daily["total_kwh"].round(3)
    return daily


def fit_and_forecast(daily_df, horizon_days=7, trend_window=14):
    if horizon_days <= 0:
        raise ValueError(f"horizon_days must be positive, got {horizon_days}")
    if trend_window <= 0:
        raise ValueError(f"trend_window must be positive, got {trend_window}")

    if daily_df.empty:
        return pd.DataFrame(columns=["date", "day_name", "predicted_kwh"])

    work = daily_df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work = work.sort_values("date").reset_index(drop=True)
    work["dow"] = work["date"].dt.day_of_week

    overall_mean = work["total_kwh"].mean()
    dow_means = work.groupby("dow")["total_kwh"].mean().to_dict()
    recent_mean = work["total_kwh"].tail(trend_window).mean()

    last_date = work["date"].iloc[-1]
    future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=horizon_days, freq="D")

    rows = []
    for dt in future_dates:
        dow_avg = dow_means.get(dt.day_of_week, overall_mean)
        # 60% day-of-week average + 40% recent rolling level
        pred = 0.6 * dow_avg + 0.4 * recent_mean
        rows.append({
            "date": dt,
            "day_name": dt.day_name(),
            "predicted_kwh": round(float(pred), 3),
        })

    return pd.DataFrame(rows)


def evaluate_baseline(daily_df, test_days=7, trend_window=14):
    if test_days <= 0:
        raise ValueError(f"test_days must be positive, got {test_days}")
    if len(daily_df) <= test_days:
        raise ValueError(f"Need more than {test_days} days to evaluate, got {len(daily_df)}")

    work = daily_df.sort_values("date").reset_index(drop=True)
    train = work.iloc[:-test_days].copy()
    test = work.iloc[-test_days:].copy()

    preds = fit_and_forecast(train, horizon_days=test_days, trend_window=trend_window)
    merged = test[["date", "total_kwh"]].copy()
    merged["predicted_kwh"] = preds["predicted_kwh"].values
    merged["abs_error"] = (merged["total_kwh"] - merged["predicted_kwh"]).abs()
    merged["sq_error"] = (merged["total_kwh"] - merged["predicted_kwh"]) ** 2

    mae = round(float(merged["abs_error"].mean()), 3)
    rmse = round(float((merged["sq_error"].mean()) ** 0.5), 3)

    return {
        "train_days": len(train),
        "test_days": len(test),
        "mae": mae,
        "rmse": rmse,
        "comparison": merged[["date", "total_kwh", "predicted_kwh", "abs_error"]],
    }


def main():
    daily = load_daily_kwh()
    metrics = evaluate_baseline(daily, test_days=7, trend_window=14)
    forecast = fit_and_forecast(daily, horizon_days=7, trend_window=14)

    print("PowerPulse - Weekly Baseline Forecast (Daily kWh)")
    print("-" * 50)
    print(f"Total days analyzed: {len(daily)}")
    print(
        f"Hold-out evaluation ({metrics['test_days']} days): "
        f"MAE = {metrics['mae']} kWh | RMSE = {metrics['rmse']} kWh\n"
    )

    print("Next 7-Day Forecast:")
    print(forecast.to_string(index=False))


if __name__ == "__main__":
    main()
