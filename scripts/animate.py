import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path

base_dir = Path(__file__).resolve().parents[1]
results_dir = base_dir / "results"
figures_dir = base_dir / "figures"

figures_dir.mkdir(parents=True, exist_ok=True)

au = 1.495978707e11
mars_radius_km = 3389.5

trajectory = np.loadtxt(results_dir / "trajectory.txt")
telemetry = np.loadtxt(results_dir / "telemetry.txt")

t = trajectory[:, 0]

earth = trajectory[:, 1:3] / au
mars = trajectory[:, 3:5] / au
ship = trajectory[:, 5:7] / au

time_tel = telemetry[:, 0]
distance_mars_km = telemetry[:, 2]
speed_mars_relative_kms = telemetry[:, 5]
mass_kg = telemetry[:, 6]
captured_flag = telemetry[:, 7]

ship_rel_km = (trajectory[:, 5:7] - trajectory[:, 3:5]) / 1000.0
rel_x_km = ship_rel_km[:, 0]
rel_y_km = ship_rel_km[:, 1]

capture_candidates = np.where((captured_flag[1:] > 0.5) & (captured_flag[:-1] < 0.5))[0]

if len(capture_candidates) > 0:
    i_capture = capture_candidates[0] + 1
else:
    captured_indices = np.where(captured_flag > 0.5)[0]
    i_capture = captured_indices[0] if len(captured_indices) > 0 else None

if i_capture is not None:
    i_close = np.argmin(distance_mars_km[:i_capture + 1])
else:
    i_close = np.argmin(distance_mars_km)

closest_km = distance_mars_km[i_close]
closest_day = time_tel[i_close]

bg = "#05070d"
panel = "#080b12"
grid = "#263241"
text = "#e6edf3"
muted = "#9da7b3"

sun_color = "#ffd166"
earth_color = "#4dabf7"
mars_color = "#ff6b35"
ship_color = "#f8f9fa"
trail_color = "#80ffdb"
burn_color = "#ffcc00"
close_color = "#c77dff"

plt.rcParams["figure.facecolor"] = bg
plt.rcParams["axes.facecolor"] = panel
plt.rcParams["savefig.facecolor"] = bg
plt.rcParams["text.color"] = text
plt.rcParams["axes.labelcolor"] = text
plt.rcParams["xtick.color"] = muted
plt.rcParams["ytick.color"] = muted
plt.rcParams["axes.edgecolor"] = muted
plt.rcParams["font.size"] = 10

frame_stride_full = 8
trail_full = 170
indices_full = np.arange(0, len(t), frame_stride_full)

fig1, ax1 = plt.subplots(figsize=(8, 8))

ax1.set_xlim(-1.75, 1.75)
ax1.set_ylim(-1.75, 1.75)
ax1.set_aspect("equal")
ax1.set_xlabel("x [AU]")
ax1.set_ylabel("y [AU]")
ax1.set_title("Mars Mission Simulation", fontsize=15, pad=14)

ax1.grid(color=grid, linewidth=0.7, alpha=0.55)

ax1.plot(earth[:, 0], earth[:, 1], color=earth_color, linewidth=0.9, alpha=0.25)
ax1.plot(mars[:, 0], mars[:, 1], color=mars_color, linewidth=0.9, alpha=0.25)

ax1.scatter([0], [0], s=160, color=sun_color, edgecolors="none", label="Sun", zorder=5)

earth_point, = ax1.plot([], [], marker="o", markersize=6, color=earth_color, linestyle="None", label="Earth", zorder=6)
mars_point, = ax1.plot([], [], marker="o", markersize=6, color=mars_color, linestyle="None", label="Mars", zorder=6)
ship_point, = ax1.plot([], [], marker="o", markersize=5, color=ship_color, linestyle="None", label="Spacecraft", zorder=8)

earth_trail, = ax1.plot([], [], color=earth_color, linewidth=1.4, alpha=0.75)
mars_trail, = ax1.plot([], [], color=mars_color, linewidth=1.4, alpha=0.75)
ship_trail, = ax1.plot([], [], color=trail_color, linewidth=2.2, alpha=0.95)

launch_point = ax1.scatter([ship[0, 0]], [ship[0, 1]], s=35, color=burn_color, edgecolors="none", label="Launch", zorder=7)

if i_capture is not None:
    capture_marker_full = ax1.scatter(
        [ship[i_capture, 0]],
        [ship[i_capture, 1]],
        s=55,
        color=burn_color,
        edgecolors="none",
        label="Capture burn",
        zorder=7
    )

time_text1 = ax1.text(
    0.03,
    0.96,
    "",
    transform=ax1.transAxes,
    va="top",
    fontsize=10,
    bbox=dict(facecolor="#000000", alpha=0.35, edgecolor="none", boxstyle="round,pad=0.35")
)

dist_text1 = ax1.text(
    0.03,
    0.90,
    "",
    transform=ax1.transAxes,
    va="top",
    fontsize=10,
    bbox=dict(facecolor="#000000", alpha=0.35, edgecolor="none", boxstyle="round,pad=0.35")
)

legend1 = ax1.legend(loc="upper right", frameon=True)
legend1.get_frame().set_facecolor("#0c111b")
legend1.get_frame().set_edgecolor("#30363d")
legend1.get_frame().set_alpha(0.9)

def init_full():
    earth_point.set_data([], [])
    mars_point.set_data([], [])
    ship_point.set_data([], [])

    earth_trail.set_data([], [])
    mars_trail.set_data([], [])
    ship_trail.set_data([], [])

    time_text1.set_text("")
    dist_text1.set_text("")

    return earth_point, mars_point, ship_point, earth_trail, mars_trail, ship_trail, time_text1, dist_text1

def update_full(frame_id):
    i = indices_full[frame_id]
    j0 = max(0, i - trail_full)

    earth_point.set_data([earth[i, 0]], [earth[i, 1]])
    mars_point.set_data([mars[i, 0]], [mars[i, 1]])
    ship_point.set_data([ship[i, 0]], [ship[i, 1]])

    earth_trail.set_data(earth[j0:i + 1, 0], earth[j0:i + 1, 1])
    mars_trail.set_data(mars[j0:i + 1, 0], mars[j0:i + 1, 1])
    ship_trail.set_data(ship[j0:i + 1, 0], ship[j0:i + 1, 1])

    status = "Cruise phase"

    if i_capture is not None and i >= i_capture:
        status = "Mars orbit insertion"
    elif i >= i_close:
        status = "Mars encounter"

    time_text1.set_text(f"Day {t[i]:.1f} | {status}")
    dist_text1.set_text(f"Distance to Mars: {distance_mars_km[i]:,.0f} km")

    return earth_point, mars_point, ship_point, earth_trail, mars_trail, ship_trail, time_text1, dist_text1

anim1 = FuncAnimation(
    fig1,
    update_full,
    frames=len(indices_full),
    init_func=init_full,
    interval=40,
    blit=True
)

anim1.save(figures_dir / "mars_mission_full_dark.gif", writer=PillowWriter(fps=20))
plt.close(fig1)


print("Saved:")
print(figures_dir / "mars_mission_full_dark.gif")


print(f"Closest Mars approach = {closest_km:.2f} km at day {closest_day:.2f}")