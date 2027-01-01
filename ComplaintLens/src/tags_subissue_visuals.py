from pathlib import Path
import matplotlib.pyplot as plt
from tags_subissue_analysis import load_data, tag_group_summary


def plot_tag_outcomes(summary_df, out_path=None):
    x = range(len(summary_df))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(
        [i - width / 2 for i in x],
        summary_df["untimely_rate"],
        width=width,
        label="Untimely Rate (%)",
        color="#d9534f",
    )
    ax.bar(
        [i + width / 2 for i in x],
        summary_df["monetary_relief_rate"],
        width=width,
        label="Monetary Relief Rate (%)",
        color="#5cb85c",
    )

    ax.set_xticks(list(x))
    ax.set_xticklabels(summary_df["tag_group"], rotation=15, ha="right")
    ax.set_ylabel("Rate (%)")
    ax.set_title("Complaint Outcomes by Consumer Tag Group")
    ax.legend()
    plt.tight_layout()

    if out_path:
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
    else:
        plt.show()


if __name__ == "__main__":
    csv_file = Path("ComplaintLens/data/consumer_complaints.csv")
    df = load_data(csv_file)
    summary = tag_group_summary(df)
    plot_tag_outcomes(summary, out_path="tag_group_outcomes.png")
    print("Saved chart to tag_group_outcomes.png")
