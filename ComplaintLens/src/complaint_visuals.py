from pathlib import Path
import matplotlib.pyplot as plt

from complaint_analytics import (
    compute_dispatch_delay,
    compute_timeliness_summary,
    load_complaints,
)


def generate_charts(data_path: Path, output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    df = load_complaints(data_path)
    saved: list[Path] = []

    timely = compute_timeliness_summary(df)
    top_products = timely["by_product"].head(8).sort_values("timely_pct")

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top_products.index, top_products["timely_pct"], color="#2563eb")
    ax.set_xlabel("Timely Response Rate (%)")
    ax.set_title("Timely Response Rate by Top Complaint Products")
    ax.set_xlim(0, 105)
    plt.tight_layout()
    chart1 = output_dir / "timely_rate_by_product.png"
    fig.savefig(chart1, dpi=150)
    plt.close(fig)
    saved.append(chart1)

    delay = compute_dispatch_delay(df)
    by_channel = delay["by_channel"].sort_values("mean_days")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(by_channel.index, by_channel["mean_days"], color="#f59e0b")
    ax.set_xlabel("Mean Dispatch Delay (Days)")
    ax.set_title("Average Dispatch Delay by Submission Channel")
    plt.tight_layout()
    chart2 = output_dir / "dispatch_delay_by_channel.png"
    fig.savefig(chart2, dpi=150)
    plt.close(fig)
    saved.append(chart2)

    return saved


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    charts = generate_charts(
        base_dir / "data" / "consumer_complaints.csv",
        base_dir / "reports",
    )
    for path in charts:
        print(f"Saved chart: {path}")
