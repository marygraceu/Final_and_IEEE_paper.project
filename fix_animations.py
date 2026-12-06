import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path
import numpy as np

# ==========================================
# FILE PATHS
# ==========================================

DATASET_PATH = (
    Path.home()
    / "Downloads"
    / "PV_Battery_EMS_Operational_Dataset"
    / "PV_Battery_EMS_Operational_Dataset"
    / "Dataset"
    / "02.February"
    / "february_combined.csv"
)

OUTPUT_FOLDER = Path("flask_app/static/research")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# ==========================================
# LOAD DATA
# ==========================================

print("Loading research dataset...")

df = pd.read_csv(DATASET_PATH)

df["TIME"] = pd.to_datetime(df["TIME"])

df = df[
    (df["TIME"] >= "2019-02-13") &
    (df["TIME"] < "2019-03-01")
].copy()

df = df.sort_values("TIME").reset_index(drop=True)

required_columns = ["TIME", "SOC_REAL", "LOAD", "P_BAT"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

df = df.dropna(subset=required_columns)

# Reduce data points for smoother and manageable GIF files
number_of_points = min(600, len(df))

indices = np.linspace(
    0,
    len(df) - 1,
    number_of_points,
    dtype=int
)

data = df.iloc[indices].reset_index(drop=True)

print(f"Data points loaded: {len(df)}")
print(f"Animation points: {len(data)}")

# ==========================================
# ANIMATION 1: BATTERY STATE OF CHARGE
# ==========================================

print("Creating battery SOC animation...")

fig1, ax1 = plt.subplots(figsize=(12, 5))

ax1.set_title(
    "Battery State of Charge Over Time",
    fontsize=16,
    fontweight="bold"
)

ax1.set_xlabel("Time")
ax1.set_ylabel("State of Charge (%)")

ax1.set_xlim(data["TIME"].min(), data["TIME"].max())

soc_min = data["SOC_REAL"].min()
soc_max = data["SOC_REAL"].max()
padding = max((soc_max - soc_min) * 0.10, 1)

ax1.set_ylim(soc_min - padding, soc_max + padding)

ax1.grid(True, alpha=0.3)
ax1.xaxis.set_major_formatter(
    mdates.DateFormatter("%b %d")
)

line1, = ax1.plot(
    [],
    [],
    linewidth=2.5,
    color="#C90016"
)

point1, = ax1.plot(
    [],
    [],
    marker="o",
    markersize=8,
    color="#FFC928"
)

time_text1 = ax1.text(
    0.02,
    0.92,
    "",
    transform=ax1.transAxes,
    fontsize=10
)

def update_soc(frame):
    current = data.iloc[:frame + 1]

    line1.set_data(
        current["TIME"],
        current["SOC_REAL"]
    )

    point1.set_data(
        [current["TIME"].iloc[-1]],
        [current["SOC_REAL"].iloc[-1]]
    )

    time_text1.set_text(
        f"Time: {current['TIME'].iloc[-1]} | "
        f"SOC: {current['SOC_REAL'].iloc[-1]:.2f}%"
    )

    return line1, point1, time_text1

animation1 = FuncAnimation(
    fig1,
    update_soc,
    frames=len(data),
    interval=100,
    blit=False
)

animation1.save(
    OUTPUT_FOLDER / "new_battery_soc_animation.gif",
    writer=PillowWriter(fps=10)
)

plt.close(fig1)

# ==========================================
# ANIMATION 2: LOAD AND BATTERY POWER
# ==========================================

print("Creating electrical load and battery animation...")

fig2, ax2 = plt.subplots(figsize=(12, 5))

ax2.set_title(
    "Electrical Load and Battery Power Over Time",
    fontsize=16,
    fontweight="bold"
)

ax2.set_xlabel("Time")
ax2.set_ylabel("Power")

ax2.set_xlim(data["TIME"].min(), data["TIME"].max())

power_min = min(
    data["LOAD"].min(),
    data["P_BAT"].min()
)

power_max = max(
    data["LOAD"].max(),
    data["P_BAT"].max()
)

padding = max((power_max - power_min) * 0.10, 1)

ax2.set_ylim(
    power_min - padding,
    power_max + padding
)

ax2.grid(True, alpha=0.3)
ax2.xaxis.set_major_formatter(
    mdates.DateFormatter("%b %d")
)

load_line, = ax2.plot(
    [],
    [],
    linewidth=2,
    color="#C90016",
    label="Electrical Load"
)

battery_line, = ax2.plot(
    [],
    [],
    linewidth=2,
    color="#E6A800",
    label="Battery Power"
)

load_point, = ax2.plot(
    [],
    [],
    marker="o",
    markersize=7,
    color="#C90016"
)

battery_point, = ax2.plot(
    [],
    [],
    marker="o",
    markersize=7,
    color="#E6A800"
)

ax2.legend(loc="upper right")

time_text2 = ax2.text(
    0.02,
    0.92,
    "",
    transform=ax2.transAxes,
    fontsize=10
)

def update_power(frame):
    current = data.iloc[:frame + 1]

    load_line.set_data(
        current["TIME"],
        current["LOAD"]
    )

    battery_line.set_data(
        current["TIME"],
        current["P_BAT"]
    )

    load_point.set_data(
        [current["TIME"].iloc[-1]],
        [current["LOAD"].iloc[-1]]
    )

    battery_point.set_data(
        [current["TIME"].iloc[-1]],
        [current["P_BAT"].iloc[-1]]
    )

    time_text2.set_text(
        f"Time: {current['TIME'].iloc[-1]}"
    )

    return (
        load_line,
        battery_line,
        load_point,
        battery_point,
        time_text2
    )

animation2 = FuncAnimation(
    fig2,
    update_power,
    frames=len(data),
    interval=100,
    blit=False
)

animation2.save(
    OUTPUT_FOLDER / "new_electrical_load_battery_animation.gif",
    writer=PillowWriter(fps=10)
)

plt.close(fig2)

print("\nBoth animations were created successfully!")
print("Check the flask_app/static/research folder.")