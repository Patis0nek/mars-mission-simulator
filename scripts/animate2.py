import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path

base_dir = Path(__file__).resolve().parents[1]
results_dir = base_dir / "results"
figures_dir = base_dir / "figures"

figures_dir.mkdir(parents=True, exist_ok=True)

mars_radius_km = 3389.5

trajectory = np.loadtxt(results_dir / "trajectory.txt")
telemetry = np.loadtxt(results_dir / "telemetry.txt")

t = trajectory[:, 0]

mars = trajectory[:, 3:5]
ship = trajectory[:, 5:7]

distance_mars_km = telemetry[:, 2]
speed_mars_relative_kms = telemetry[:, 5]
mass_kg = telemetry[:, 6]
captured_flag = telemetry[:, 7]

ship_rel_km = (ship - mars) / 1000.0
rel_x_km = ship_rel_km[:, 0]
rel_y_km = ship_rel_km[:, 1]

capture_candidates = np.where((captured_flag[1:] > 0.5) & (captured_flag[:-1] < 0.5))[0]

if len(capture_candidates) > 0:
    i_capture = capture_candidates[0] + 1
else:
    captured_indices = np.where(captured_flag > 0.5)[0]
    i_capture = captured_indices[0] if len(captured_indices) > 0 else None

if i_capture is None:
    raise RuntimeError("No capture event found in telemetry.txt")

i_close = np.argmin(distance_mars_km[:i_capture + 1])

before = 60
after = 1200

k0 = max(0, i_capture - before)
k1 = min(len(t), i_capture + after)

frame_stride = 2
trail = 260

indices = np.arange(k0, k1, frame_stride)

bg = "#05070d"
panel = "#080b12"
grid = "#263241"
text = "#e6edf3"
muted = "#9da7b3"

mars_color = "#ff6b35"
ship_color = "#f8f9fa"
trail_color = "#80ffdb"
orbit_color = "#4dabf7"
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

segment_radius = np.max(np.sqrt(rel_x_km[k0:k1]**2 + rel_y_km[k0:k1]**2))
plot_radius = max(segment_radius * 1.10, 160000.0)

fig, ax = plt.subplots(figsize=(8.5, 8.5))

ax.set_xlim(-plot_radius, plot_radius)
ax.set_ylim(-plot_radius, plot_radius)
ax.set_aspect("equal")

ax.set_xlabel("x relative to Mars [km]")
ax.set_ylabel("y relative to Mars [km]")
ax.set_title("Mars Orbit After Capture - Mars-Centered Frame", fontsize=15, pad=14)

ax.grid(color=grid, linewidth=0.7, alpha=0.55)

mars_glow_3 = plt.Circle((0.0, 0.0), mars_radius_km * 8.0, color=mars_color, alpha=0.035, zorder=1)
mars_glow_2 = plt.Circle((0.0, 0.0), mars_radius_km * 4.5, color=mars_color, alpha=0.07, zorder=2)
mars_glow_1 = plt.Circle((0.0, 0.0), mars_radius_km * 2.2, color=mars_color, alpha=0.12, zorder=3)
mars_body = plt.Circle((0.0, 0.0), mars_radius_km, color=mars_color, alpha=0.95, zorder=5)

ax.add_patch(mars_glow_3)
ax.add_patch(mars_glow_2)
ax.add_patch(mars_glow_1)
ax.add_patch(mars_body)

ax.scatter([0.0], [0.0], s=30, color="#1a1a1a", zorder=6)

approach_path, = ax.plot(
    rel_x_km[k0:i_capture + 1],
    rel_y_km[k0:i_capture + 1],
    color="#53687e",
    linewidth=1.2,
    alpha=0.45,
    label="Approach path",
    zorder=4
)

orbit_reference, = ax.plot(
    rel_x_km[i_capture:k1],
    rel_y_km[i_capture:k1],
    color=orbit_color,
    linewidth=1.0,
    alpha=0.28,
    label="Post-capture orbit",
    zorder=4
)

ship_trail, = ax.plot([], [], color=trail_color, linewidth=2.6, alpha=0.95, zorder=8)
ship_point, = ax.plot([], [], marker="o", markersize=6, color=ship_color, linestyle="None", zorder=10)

ax.scatter(
    [rel_x_km[i_close]],
    [rel_y_km[i_close]],
    s=75,
    color=close_color,
    edgecolors="none",
    label="Closest approach",
    zorder=9
)

ax.scatter(
    [rel_x_km[i_capture]],
    [rel_y_km[i_capture]],
    s=95,
    color=burn_color,
    edgecolors="none",
    label="Capture burn",
    zorder=9
)

burn_ring, = ax.plot([], [], color=burn_color, linewidth=2.0, alpha=0.0, zorder=7)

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

mass_text = ax.text(
    0.03,
    0.78,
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

def init():
    ship_point.set_data([], [])
    ship_trail.set_data([], [])
    burn_ring.set_data([], [])

    time_text.set_text("")
    dist_text.set_text("")
    speed_text.set_text("")
    mass_text.set_text("")
    phase_text.set_text("")

    return ship_point, ship_trail, burn_ring, time_text, dist_text, speed_text, mass_text, phase_text

def update(frame_id):
    i = indices[frame_id]
    j0 = max(k0, i - trail)

    ship_point.set_data([rel_x_km[i]], [rel_y_km[i]])
    ship_trail.set_data(rel_x_km[j0:i + 1], rel_y_km[j0:i + 1])

    if i < i_capture - 5:
        phase = "Approach to Mars"
        phase_color = text
    elif abs(i - i_capture) <= 5:
        phase = "CAPTURE BURN"
        phase_color = burn_color
    else:
        phase = "Mars-centered orbit after capture"
        phase_color = trail_color

    phase_text.set_text(phase)
    phase_text.set_color(phase_color)

    time_text.set_text(f"Day = {t[i]:.2f}")
    dist_text.set_text(f"Distance to Mars = {distance_mars_km[i]:,.0f} km")
    speed_text.set_text(f"Relative speed = {speed_mars_relative_kms[i]:.2f} km/s")
    mass_text.set_text(f"Mass = {mass_kg[i]:,.0f} kg")

    if abs(i - i_capture) <= 22:
        theta = np.linspace(0.0, 2.0 * np.pi, 220)
        pulse = 1.0 - abs(i - i_capture) / 22.0
        radius = 9000.0 + (1.0 - pulse) * 45000.0

        x_ring = rel_x_km[i_capture] + radius * np.cos(theta)
        y_ring = rel_y_km[i_capture] + radius * np.sin(theta)

        burn_ring.set_data(x_ring, y_ring)
        burn_ring.set_alpha(0.8 * pulse)
    else:
        burn_ring.set_data([], [])
        burn_ring.set_alpha(0.0)

    return ship_point, ship_trail, burn_ring, time_text, dist_text, speed_text, mass_text, phase_text

anim = FuncAnimation(
    fig,
    update,
    frames=len(indices),
    init_func=init,
    interval=45,
    blit=True
)

output_path = figures_dir / "mars_orbit_after_capture_dark.gif"
anim.save(output_path, writer=PillowWriter(fps=20))

plt.close(fig)

print("Saved:")
print(output_path)
print(f"Capture burn at day {t[i_capture]:.2f}")
print(f"Closest approach before capture = {distance_mars_km[i_close]:.2f} km at day {t[i_close]:.2f}")