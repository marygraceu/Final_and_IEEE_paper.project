import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go

from pathlib import Path


# FILE PATHS
import os

DEFAULT_DATASET_PATH = (
    Path.home()
    / "Downloads"
    / "PV_Battery_EMS_Operational_Dataset"
    / "PV_Battery_EMS_Operational_Dataset"
    / "Dataset"
    / "02.February"
    / "february_combined.csv"
)

CSV_FILE = Path(
    os.environ.get("DATASET_PATH", str(DEFAULT_DATASET_PATH))
)

RESEARCH_FOLDER = Path("flask_app/static/research")
RESEARCH_FOLDER.mkdir(parents=True, exist_ok=True)
# FUNCTION 1: LOAD AND FILTER DATASET
def load_and_filter_data():
    df = pd.read_csv(CSV_FILE)

    df["TIME"] = pd.to_datetime(df["TIME"])

    start_date = "2019-02-13"
    end_date = "2019-02-28 23:59:00"

    df = df[
        (df["TIME"] >= start_date) &
        (df["TIME"] <= end_date)
    ].copy()

    print("\n--- UNIQUE FILTER SUMMARY ---")
    print("Filter: February 13–28, 2019")
    print("Rows after filtering:", len(df))
    print("Start:", df["TIME"].min())
    print("End:", df["TIME"].max())

    print("\n--- DATASET COLUMNS ---")
    print(df.columns.tolist())

    print("\n--- FIRST 5 ROWS ---")
    print(df.head().to_string())

    return df


# FUNCTION 2: CLEAN DATASET
def clean_dataset(df):
    print("\n--- DATA CLEANING SUMMARY ---")

    original_rows = len(df)
    original_columns = len(df.columns)

    print("\n--- MISSING VALUES ---")
    print(df.isna().sum())

    empty_columns = df.columns[df.isna().all()].tolist()
    df = df.dropna(axis=1, how="all")

    duplicate_rows = df.duplicated().sum()
    df = df.drop_duplicates()

    print("\nOriginal rows:", original_rows)
    print("Rows after cleaning:", len(df))
    print("Original columns:", original_columns)
    print("Columns after cleaning:", len(df.columns))
    print("Empty columns removed:", empty_columns)
    print("Duplicate rows removed:", duplicate_rows)





    return df


# FUNCTION 3: CLASSIFY BATTERY OPERATING MODES
def classify_battery_modes(df):
    df["Battery_Mode"] = "Idle"

    df.loc[
        df["P_BAT"] < 0,
        "Battery_Mode"
    ] = "Charging"

    df.loc[
        df["P_BAT"] > 0,
        "Battery_Mode"
    ] = "Discharging"

    print("\n--- BATTERY OPERATING MODES ---")

    mode_counts = df["Battery_Mode"].value_counts()
    print(mode_counts)

    mode_counts.to_csv(
        RESEARCH_FOLDER / "battery_mode_counts.csv"
    )

    print("\nBattery mode counts successfully saved.")

    print("\n--- AVERAGE VALUES PER BATTERY MODE ---")

    mode_averages = (
        df.groupby("Battery_Mode")[
            ["P_BAT", "LOAD", "P_PV", "P_GRID", "SOC_REAL"]
        ].mean().round(4)
    )

    print(mode_averages)

    mode_averages.to_csv(
        RESEARCH_FOLDER / "battery_mode_averages.csv"
    )

    print("\nBattery mode averages successfully saved.")

    preview = df.head(10)

    preview.to_csv(
        RESEARCH_FOLDER / "cleaned_dataset_preview.csv",
        index=False
    )

    print("\n--- CLEANED DATASET PREVIEW ---")
    print(preview.to_string(index=False))

    print("\n--- MODE DISTRIBUTION (%) ---")

    mode_distribution = (
        df["Battery_Mode"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    print(mode_distribution)

    mode_distribution.to_csv(
        RESEARCH_FOLDER / "battery_mode_distribution.csv",
        header=["Percentage"]
    )





    print("\nBattery mode distribution successfully saved.")

    return df


# FUNCTION 4: PERFORM STATISTICAL ANALYSIS
def perform_statistical_analysis(df):
    variables = ["LOAD", "P_BAT"]

    print("\n--- DESCRIPTIVE STATISTICAL ANALYSIS ---")

    for column in variables:
        data = df[column].dropna().to_numpy()

        print(f"\n{column}")
        print("Count:", len(data))
        print("Mean:", np.mean(data))
        print("Median:", np.median(data))
        print("Standard Deviation:", np.std(data, ddof=1))
        print("Variance:", np.var(data, ddof=1))

    print("\n--- SKEWNESS ANALYSIS ---")

    for column in variables:
        print(column, "Skewness:", df[column].skew())

    print("\n--- IQR OUTLIER ANALYSIS ---")

    for column in variables:
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1

        lower_limit = Q1 - 1.5 * IQR
        upper_limit = Q3 + 1.5 * IQR

        outliers = df[
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        ]

        print(f"\n{column}")
        print("Q1:", Q1)
        print("Q3:", Q3)
        print("IQR:", IQR)
        print("Lower Limit:", lower_limit)
        print("Upper Limit:", upper_limit)
        print("Number of Potential Outliers:", len(outliers))

    print("\n--- CORRELATION ANALYSIS ---")

    correlation = df[
        ["LOAD", "P_BAT", "P_PV", "P_GRID", "SOC_REAL"]
    ].corr()

    print(correlation)

    correlation.to_csv(
        RESEARCH_FOLDER / "correlation_matrix.csv"
    )

    print("\nCorrelation matrix successfully saved.")

    return correlation


# FUNCTION 5: CREATE STATIC VISUALIZATIONS
def create_static_visualizations(df, correlation):

    # Battery Power Boxplot





    plt.figure(figsize=(10, 5))

    plt.boxplot(
        df["P_BAT"].dropna(),
        orientation="horizontal"
    )

    plt.title("Boxplot of Battery Power (P_BAT)")
    plt.xlabel("Battery Power (kW)")
    plt.grid(axis="x", alpha=0.3)

    plt.savefig(
        RESEARCH_FOLDER / "battery_power_boxplot.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Battery power boxplot successfully saved.")

    # Correlation Heatmap
    plt.figure(figsize=(10, 7))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5
    )

    plt.title("Correlation Heatmap of Energy Management Variables")
    plt.tight_layout()

    plt.savefig(
        RESEARCH_FOLDER / "correlation_heatmap.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Correlation heatmap successfully saved.")

    # Electrical Load Time-Series Graph
    print("\nStarting electrical load time-series graph...")

    plot_data = df.iloc[::10]

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(
        plot_data["TIME"],
        plot_data["LOAD"],
        linewidth=0.6
    )

    ax.set_title("Electrical Load Over Time")
    ax.set_xlabel("Date and Time")
    ax.set_ylabel("Electrical Load (kW)")

    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        RESEARCH_FOLDER / "electrical_load_timeseries.png",
        dpi=150,





        bbox_inches="tight"
    )

    plt.close(fig)

    print("Electrical load time-series graph successfully saved!")

    # Battery Operating Mode Distribution
    mode_percentages = (
        df["Battery_Mode"].value_counts(normalize=True) * 100
    )

    plt.figure(figsize=(8, 5))

    mode_percentages.plot(
        kind="bar",
        title="Battery Operating Mode Distribution",
        xlabel="Battery Operating Mode",
        ylabel="Percentage (%)"
    )

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        RESEARCH_FOLDER / "battery_mode_distribution.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # Average Electrical Load per Battery Mode
    average_load = df.groupby("Battery_Mode")["LOAD"].mean()

    plt.figure(figsize=(8, 5))

    average_load.plot(
        kind="bar",
        title="Average Electrical Load per Battery Operating Mode",
        xlabel="Battery Operating Mode",
        ylabel="Average Load (kW)"
    )

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        RESEARCH_FOLDER / "average_load_per_battery_mode.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # Battery Power vs State of Charge
    plt.figure(figsize=(8, 5))

    plt.scatter(
        df["SOC_REAL"],
        df["P_BAT"],
        alpha=0.3
    )

    plt.title("Battery Power vs. State of Charge")
    plt.xlabel("State of Charge (%)")
    plt.ylabel("Battery Power (kW)")

    plt.tight_layout()





    plt.savefig(
        RESEARCH_FOLDER / "battery_power_vs_soc.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("\nAll static visualizations successfully saved.")


# FUNCTION 6: CREATE INTERACTIVE DATA ANIMATIONS
def create_interactive_animations(df):

    # Interactive Animation 1: Electrical Load and Battery Power
    print("\nCreating Interactive Electrical Load and Battery Power Animation...")

    animation_data = df.iloc[::60].copy().reset_index(drop=True)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],
            mode="lines",
            name="Electrical Load",
            yaxis="y"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],
            mode="lines",
            name="Battery Power",
            yaxis="y2"
        )
    )

    frames = []

    for i in range(1, len(animation_data) + 1):
        current_data = animation_data.iloc[:i]

        frames.append(
            go.Frame(
                name=str(i),
                data=[
                    go.Scatter(
                        x=current_data["TIME"],
                        y=current_data["LOAD"]
                    ),
                    go.Scatter(
                        x=current_data["TIME"],
                        y=current_data["P_BAT"]
                    )
                ],
                traces=[0, 1]
            )
        )

    fig.frames = frames

    fig.update_layout(
        title="Electrical Load and Battery Power Over Time",
        xaxis=dict(title="Date and Time"),
        yaxis=dict(
            title="Electrical Load (kW)",





            rangemode="tozero"
        ),
        yaxis2=dict(
            title="Battery Power (kW)",
            overlaying="y",
            side="right"
        ),
        updatemenus=[
            {
                "type": "buttons",
                "buttons": [
                     {
                         "label": "Play",
                         "method": "animate",
                         "args": [
                             None,
                             {
                                 "frame": {"duration": 60, "redraw": True},
                                 "fromcurrent": True,
                                 "transition": {"duration": 0}
                             }
                         ]
                     },
                     {
                         "label": "Pause",
                         "method": "animate",
                         "args": [
                             [None],
                             {
                                 "mode": "immediate",
                                 "frame": {"duration": 0, "redraw": False},
                                 "transition": {"duration": 0}
                             }
                         ]
                     }
                ]
            }
        ],
        sliders=[
            {
                "steps": [
                     {
                         "label": str(i),
                         "method": "animate",
                         "args": [
                             [str(i)],
                             {
                                 "mode": "immediate",
                                 "frame": {"duration": 0, "redraw": True},
                                 "transition": {"duration": 0}
                             }
                         ]
                     }
                     for i in range(1, len(animation_data) + 1)
                ]
            }
        ]
    )

    fig.write_html(
        RESEARCH_FOLDER / "electrical_load_battery_interactive.html",
        include_plotlyjs=True
    )

    print("First interactive animation successfully saved!")

    # Interactive Animation 2: Battery State of Charge
    print("\nCreating Interactive Battery SOC Animation...")

    soc_data = df.iloc[::60].copy().reset_index(drop=True)





    soc_fig = go.Figure(
        data=[
            go.Scatter(
                x=[],
                y=[],
                mode="lines",
                name="Battery SOC"
            )
        ],
        frames=[
            go.Frame(
                name=str(i),
                data=[
                    go.Scatter(
                         x=soc_data["TIME"].iloc[:i + 1],
                         y=soc_data["SOC_REAL"].iloc[:i + 1]
                    )
                ]
            )
            for i in range(len(soc_data))
        ]
    )

    soc_fig.update_layout(
        title="Battery State of Charge Over Time",
        xaxis_title="Date and Time",
        yaxis_title="State of Charge (%)",
        yaxis=dict(range=[0, 100]),
        updatemenus=[
            {
                "type": "buttons",
                "buttons": [
                    {
                        "label": "Play",
                        "method": "animate",
                        "args": [
                             None,
                             {
                                 "frame": {"duration": 60, "redraw": True},
                                 "fromcurrent": True
                             }
                        ]
                    },
                    {
                        "label": "Pause",
                        "method": "animate",
                        "args": [
                             [None],
                             {
                                 "mode": "immediate",
                                 "frame": {"duration": 0, "redraw": False}
                             }
                        ]
                    }
                ]
            }
        ],
        sliders=[
            {
                "steps": [
                    {
                        "label": str(i + 1),
                        "method": "animate",
                        "args": [
                             [str(i)],
                             {
                                 "mode": "immediate",
                                 "frame": {"duration": 0, "redraw": True}
                             }





                        ]
                    }
                    for i in range(len(soc_data))
                ]
            }
        ]
    )

    soc_fig.write_html(
        RESEARCH_FOLDER / "battery_soc_interactive.html",
        include_plotlyjs=True
    )

    print("Second interactive animation successfully saved!")


# MAIN PROGRAM
def main():
    df = load_and_filter_data()

    df = clean_dataset(df)

    df = classify_battery_modes(df)

    correlation = perform_statistical_analysis(df)

    create_static_visualizations(df, correlation)

    create_interactive_animations(df)

    print("\n--- DATA ANALYSIS PIPELINE COMPLETED ---")


if __name__ == "__main__":
    main()