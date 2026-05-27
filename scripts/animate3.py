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
mars_radius_au = mars_radius_km * 1000.0 / au

trajectory = np.loadtxt(results_dir / "trajectory.txt")
telemetry = np.loadtxt(results_dir / "telemetry.txt")

t = trajectory[:, 0]

earth = trajectory[:, 1:3] / au
mars = trajectory[:, 3:5] / au
ship = trajectory[:, 5:7] / au

distance_mars_km = telemetry[:, 2]
speed_mars_relative_kms = telemetry[:, 5]
mass_kg = telemetry[:, 6]
captured_flag = telemetry[:, 7]

capture_candidates = np.where((captured_flag[1:] > 0.5) & (captured_flag[:-1] < 0.5))[0]

if len(capture_candidates) > 0:
    i_capture = capture_candidates[0] + 1
else:
    captured_indices = np.where(captured_flag > 0.5)[0]
    i_capture = captured_indices[0] if len(captured_indices) > 0 else None

if i_capture is None:
    raise RuntimeError("No capture event found in telemetry.txt")

i_close = np.argmin(distance_mars_km[:i_capture + 1])

before = 100
after = 1800

k0 = max(0, i_capture - before)
k1 = min(len(t), i_capture + after)

frame_stride = 2
trail = 450

indices = np.arange(k0, k1, frame_stride)

ship_rel = ship - mars
local_radius_au = np.max(np.sqrt(ship_rel[k0:k1, 0]**2 + ship_rel[k0:k1, 1]**2))
plot_radius = max(local_radius_au * 1.25, 0.0045)

bg = "#05070d"
panel = "#080b12"
grid = "#263241"
text = "#e6edf3"
muted = "#9da7b3"

earth_color = "#4dabf7"
mars_color = "#ff6b35"
ship_color = "#f8f9fa"
trail_color = "#80ffdb"
orbit_color = "#4dabf7"
burn_color = "#ffcc00"
close_color = "#c77dff"
old_path_color = "#53687e"

plt.rcParams["figure.facecolor"] = bg
plt.rcParams["axes.facecolor"] = panel
plt.rcParams["savefig.facecolor"] = bg
plt.rcParams["text.color"] = text
plt.rcParams["axes.labelcolor"] = text
plt.rcParams["xtick.color"] = muted
plt.rcParams["ytick.color"] = muted
plt.rcParams["axes.edgecolor"] = muted
plt.rcParams["font.size"] = 10

fig, ax = plt.subplots(figsize=(8.5, 8.5))

ax.set_aspect("equal")
ax.set_xlabel("x [AU]")
ax.set_ylabel("y [AU]")
ax.set_title("Mars Orbit After Capture - Sun Frame Following Mars", fontsize=15, pad=14)
ax.grid(color=grid, linewidth=0.7, alpha=0.55)

mars_orbit_bg, = ax.plot(
    mars[:, 0],
    mars[:, 1],
    color=mars_color,
    linewidth=0.9,
    alpha=0.18,
    label="Mars orbit"
)

ship_path_bg, = ax.plot(
    ship[k0:k1, 0],
    ship[k0:k1, 1],
    color=old_path_color,
    linewidth=1.0,
    alpha=0.35,
    label="Spacecraft path",
    zorder=2
)

mars_trail, = ax.plot([], [], color=mars_color, linewidth=1.4, alpha=0.8, zorder=4)
ship_trail, = ax.plot([], [], color=trail_color, linewidth=2.5, alpha=0.95, zorder=7)

mars_point, = ax.plot([], [], marker="o", markersize=7, color=mars_color, linestyle="None", label="Mars", zorder=8)
ship_point, = ax.plot([], [], marker="o", markersize=5, color=ship_color, linestyle="None", label="Spacecraft", zorder=10)

closest_point, = ax.plot(
    [ship[i_close, 0]],
    [ship[i_close, 1]],
    marker="o",
    markersize=6,
    color=close_color,
    linestyle="None",
    label="Closest approach",
    zorder=9
)

capture_point, = ax.plot(
    [ship[i_capture, 0]],
    [ship[i_capture, 1]],
    marker="o",
    markersize=7,
    color=burn_color,
    linestyle="None",
    label="Capture burn",
    zorder=9
)

mars_glow_1 = plt.Circle((mars[i_capture, 0], mars[i_capture, 1]), mars_radius_au * 80.0, color=mars_color, alpha=0.04, zorder=1)
mars_glow_2 = plt.Circle((mars[i_capture, 0], mars[i_capture, 1]), mars_radius_au * 35.0, color=mars_color, alpha=0.08, zorder=1)
mars_body = plt.Circle((mars[i_capture, 0], mars[i_capture, 1]), mars_radius_au * 8.0, color=mars_color, alpha=0.95, zorder=6)

ax.add_patch(mars_glow_1)
ax.add_patch(mars_glow_2)
ax.add_patch(mars_body)

burn_ring, = ax.plot([], [], color=burn_color, linewidth=2.0, alpha=0.0, zorder=6)

time_text = ax.text(
    0.03,
    0.96,
    "",
    transform=ax.transAxes,
    va="top",
    fontsize=10,
    bbox=dict(facecolor="#000000", alpha=0.42, edgecolor="none", boxstyle="round,pad=0.35")
)

dist_text = ax.text(
    0.03,
    0.90,
    "",
    transform=ax.transAxes,
    va="top",
    fontsize=10,
    bbox=dict(facecolor="#000000", alpha=0.42, edgecolor="none", boxstyle="round,pad=0.35")
)

speed_text = ax.text(
    0.03,
    0.84,
    "",
    transform=ax.transAxes,
    va="top",
    fontsize=10,
    bbox=dict(facecolor="#000000", alpha=0.42, edgecolor="none", boxstyle="round,pad=0.35")
)

phase_text = ax.text(
    0.03,
    0.08,
    "",
    transform=ax.transAxes,
    va="bottom",
    fontsize=12,
    color=burn_color,
    bbox=dict(facecolor="#000000", alpha=0.48, edgecolor="none", boxstyle="round,pad=0.35")
)

legend = ax.legend(loc="upper right", frameon=True)
legend.get_frame().set_facecolor("#0c111b")
legend.get_frame().set_edgecolor("#30363d")
legend.get_frame().set_alpha(0.92)

def update(frame_id):
    i = indices[frame_id]

    cx = mars[i, 0]
    cy = mars[i, 1]

    ax.set_xlim(cx - plot_radius, cx + plot_radius)
    ax.set_ylim(cy - plot_radius, cy + plot_radius)

    j0 = max(k0, i - trail)

    mars_point.set_data([mars[i, 0]], [mars[i, 1]])
    ship_point.set_data([ship[i, 0]], [ship[i, 1]])

    mars_trail.set_data(mars[j0:i + 1, 0], mars[j0:i + 1, 1])
    ship_trail.set_data(ship[j0:i + 1, 0], ship[j0:i + 1, 1])

    mars_glow_1.center = (mars[i, 0], mars[i, 1])
    mars_glow_2.center = (mars[i, 0], mars[i, 1])
    mars_body.center = (mars[i, 0], mars[i, 1])

    if i < i_capture - 5:
        phase = "Following Mars before capture"
        phase_color = text
    elif abs(i - i_capture) <= 5:
        phase = "CAPTURE BURN"
        phase_color = burn_color
    else:
        phase = "Spacecraft orbiting Mars"
        phase_color = trail_color

    phase_text.set_text(phase)
    phase_text.set_color(phase_color)

    time_text.set_text(f"Day = {t[i]:.2f}")
    dist_text.set_text(f"Distance to Mars = {distance_mars_km[i]:,.0f} km")
    speed_text.set_text(f"Relative speed = {speed_mars_relative_kms[i]:.2f} km/s")

    if abs(i - i_capture) <= 22:
        theta = np.linspace(0.0, 2.0 * np.pi, 220)
        pulse = 1.0 - abs(i - i_capture) / 22.0
        radius = (0.00007 + (1.0 - pulse) * 0.00025)

        x_ring = ship[i_capture, 0] + radius * np.cos(theta)
        y_ring = ship[i_capture, 1] + radius * np.sin(theta)

        burn_ring.set_data(x_ring, y_ring)
        burn_ring.set_alpha(0.8 * pulse)
    else:
        burn_ring.set_data([], [])
        burn_ring.set_alpha(0.0)

    return []

anim = FuncAnimation(
    fig,
    update,
    frames=len(indices),
    interval=45,
    blit=False
)

output_path = figures_dir / "mars_following_sun_frame_dark.gif"
anim.save(output_path, writer=PillowWriter(fps=20))

plt.close(fig)

print("Saved:")
print(output_path)
print(f"Capture burn at day {t[i_capture]:.2f}")
print(f"Closest approach before capture = {distance_mars_km[i_close]:.2f} km at day {t[i_close]:.2f}")