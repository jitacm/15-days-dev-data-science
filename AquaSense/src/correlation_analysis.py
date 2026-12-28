
"""Correlation analysis for AquaSense water quality measurements."""

from pathlib import Path

import pandas as pd


def generate_correlation_report(
    frame: pd.DataFrame,
    method: str = "pearson",
) -> pd.DataFrame:
    """Calculate correlations between numeric measurements."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    if method not in {"pearson", "spearman", "kendall"}:
        raise ValueError("Unsupported correlation method.")

    numeric_data = frame.select_dtypes(include="number")

    if numeric_data.shape[1] < 2:
        raise ValueError("At least two numeric columns are required.")

    return numeric_data.corr(method=method).round(3)


def plot_correlation_heatmap(
    correlation: pd.DataFrame,
    save_path=None,
) -> None:
    """Plot and optionally save a correlation heatmap."""

    import matplotlib.pyplot as plt
    import seaborn as sns

    if not isinstance(correlation, pd.DataFrame):
        raise TypeError("Correlation must be a pandas DataFrame.")

    if correlation.empty:
        raise ValueError("Correlation matrix cannot be empty.")

    plt.figure(figsize=(12, 9))

    sns.heatmap(
        correlation,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
    )

    plt.title("AquaSense Water Quality Correlation Heatmap")
    plt.tight_layout()

    if save_path:
        output_path = Path(save_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches="tight")

    if save_path is None:
      plt.show()
    plt.close()


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()
    correlation = generate_correlation_report(dataset)

    print(correlation.to_string())

    output_path = (
        Path(__file__).resolve().parents[1]
        / "reports"
        / "figures"
        / "correlation_heatmap.png"
    )

    plot_correlation_heatmap(
        correlation,
        save_path=output_path,
    )
