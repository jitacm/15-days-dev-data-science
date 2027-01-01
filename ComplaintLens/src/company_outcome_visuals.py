from pathlib import Path
import matplotlib.pyplot as plt
from company_outcome_analysis import load_data, company_summary


def plot_top_untimely(summary_df, top_n=10, out_path=None):
    top = summary_df.head(top_n).iloc[::-1]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top["Company"], top["untimely_rate"], color="#d9534f")
    ax.set_xlabel("Untimely Response Rate (%)")
    ax.set_title(f"Top {len(top)} Companies by Untimely Response Rate")
    plt.tight_layout()

    if out_path:
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
    else:
        plt.show()


if __name__ == "__main__":
    csv_file = Path("ComplaintLens/data/consumer_complaints.csv")
    df = load_data(csv_file)
    summary = company_summary(df, min_complaints=5)
    plot_top_untimely(summary, top_n=10, out_path="top_untimely_companies.png")
    print("Saved chart to top_untimely_companies.png")
