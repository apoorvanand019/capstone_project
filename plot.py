"""Scatter plot of population vs. area for the stored countries."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Render to file without needing a display.

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from database import CountryDatabaseManager

PLOT_PATH = Path(__file__).resolve().parent / "population_vs_area.png"


def build_plot(output_path: Path = PLOT_PATH) -> Path:
    df = pd.DataFrame(CountryDatabaseManager().read_all())

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(data=df, x="population", y="area", s=80, ax=ax)
    ax.set_title("Population vs. Area of the First 20 Countries")
    ax.set_xlabel("Population")
    ax.set_ylabel("Area (km²)")
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


if __name__ == "__main__":
    print(f"Saved plot to {build_plot()}")
