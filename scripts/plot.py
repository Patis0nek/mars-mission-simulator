import numpy as np
import matplotlib.pyplot as plt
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
mass_from_traj = trajectory[:, 7]

time_tel = telemetry[:, 0]
distance_earth_km = telemetry[:, 1]
distance_mars_km = telemetry[:, 2]
distance_sun_au = telemetry[:, 3]
speed_heliocentric_kms = telemetry[:, 4]
speed_mars_relative_kms = telemetry[:, 5]
mass_kg = telemetry[:, 6]
captured_flag = telemetry[:, 7]

i_close = np.argmin(distance_mars_km)

captured_indices = np.where(captured_flag > 0.5)[0]
if len(captured_indices) > 0:
    i_capture = captured_indices[0]
else:
    i_capture = None

closest_km = distance_mars_km[i_close]
closest_day = time_tel[i_close]

ship_rel_km = (ship - mars) * au / 1000.0
rel_x_km = ship_rel_km[:, 0]
rel_y_km = ship_rel_km[:, 1]

# 1. Full trajectory
plt.figure(figsize=(10, 10))
plt.plot(earth[:, 0], earth[:, 1], label="Earth", linewidth=1.8)
plt.plot(mars[:, 0], mars[:, 1], label="Mars", linewidth=1.8)
plt.plot(ship[:, 0], ship[:, 1], label="Spacecraft", linewidth=2.2)

plt.scatter([0], [0], s=180, label="Sun")
plt.scatter([earth[0, 0]], [earth[0, 1]], s=40, label="Earth start")
plt.scatter([mars[0, 0]], [mars[0, 1]], s=40, label="Mars start")
plt.scatter([ship[0, 0]], [ship[0, 1]], s=40, label="Launch")
plt.scatter([ship[i_close, 0]], [ship[i_close, 1]], s=60, label="Closest approach")

if i_capture is not None:
    plt.scatter([ship[i_capture, 0]], [ship[i_capture, 1]], s=60, label="Capture burn")

plt.scatter([ship[-1, 0]], [ship[-1, 1]], s=40, label="End")

plt.xlabel("x [AU]")
plt.ylabel("y [AU]")
plt.title("Mars Mission Simulation - Full Trajectory")
plt.axis("equal")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "trajectory_full.png", dpi=220)
plt.close()

# 2. Mars encounter zoom in heliocentric coordinates
window = 500
i0 = max(0, i_close - window)
i1 = min(len(t), i_close + window)

zoom_radius = max(0.015, 20.0 * distance_mars_km[i_close] * 1000.0 / au)

plt.figure(figsize=(9, 9))
plt.plot(mars[i0:i1, 0], mars[i0:i1, 1], label="Mars", linewidth=2.0)
plt.plot(ship[i0:i1, 0], ship[i0:i1, 1], label="Spacecraft", linewidth=2.2)

plt.scatter([mars[i_close, 0]], [mars[i_close, 1]], s=80, label="Mars at closest approach")
plt.scatter([ship[i_close, 0]], [ship[i_close, 1]], s=80, label="Closest approach")

if i_capture is not None:
    plt.scatter([ship[i_capture, 0]], [ship[i_capture, 1]], s=80, label="Capture burn")

plt.xlim(mars[i_close, 0] - zoom_radius, mars[i_close, 0] + zoom_radius)
plt.ylim(mars[i_close, 1] - zoom_radius, mars[i_close, 1] + zoom_radius)

plt.xlabel("x [AU]")
plt.ylabel("y [AU]")
plt.title(f"Mars Encounter Zoom - Closest approach = {closest_km:.0f} km, day = {closest_day:.2f}")
plt.axis("equal")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "trajectory_mars_zoom.png", dpi=220)
plt.close()

# 3. Mars-centered capture/orbit zoom
before = 250
after = 1200

j0 = max(0, i_close - before)
j1 = min(len(t), i_close + after)

rel_segment_x = rel_x_km[j0:j1]
rel_segment_y = rel_y_km[j0:j1]

radius_plot = np.max(np.sqrt(rel_segment_x**2 + rel_segment_y**2))
radius_plot = max(radius_plot * 1.1, 200000.0)

fig, ax = plt.subplots(figsize=(9, 9))

ax.plot(rel_x_km[j0:i_close + 1], rel_y_km[j0:i_close + 1], linewidth=2.0, label="Approach")
ax.plot(rel_x_km[i_close:j1], rel_y_km[i_close:j1], linewidth=2.0, label="After closest approach")

ax.scatter([rel_x_km[i_close]], [rel_y_km[i_close]], s=80, label="Closest approach")

if i_capture is not None:
    ax.scatter([rel_x_km[i_capture]], [rel_y_km[i_capture]], s=80, label="Capture burn")

mars_circle = plt.Circle((0.0, 0.0), mars_radius_km, fill=False, linewidth=2.0, label="Mars")
ax.add_patch(mars_circle)
ax.scatter([0.0], [0.0], s=50)

ax.set_xlim(-radius_plot, radius_plot)
ax.set_ylim(-radius_plot, radius_plot)

ax.set_xlabel("x relative to Mars [km]")
ax.set_ylabel("y relative to Mars [km]")
ax.set_title("Mars-Centered Capture Zoom")
ax.set_aspect("equal")
ax.grid()
ax.legend()
plt.tight_layout()
plt.savefig(figures_dir / "mars_capture_zoom.png", dpi=220)
plt.close()

# 4. Distance plot
plt.figure(figsize=(10, 6))
plt.semilogy(time_tel, distance_earth_km, label="Distance to Earth")
plt.semilogy(time_tel, distance_mars_km, label="Distance to Mars")

plt.axvline(time_tel[i_close], linestyle="--", label="Closest Mars approach")

if i_capture is not None:
    plt.axvline(time_tel[i_capture], linestyle="--", label="Capture burn")

plt.xlabel("Time [days]")
plt.ylabel("Distance [km]")
plt.title("Mission Distances")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "distance_profile.png", dpi=220)
plt.close()

# 5. Velocity plot
plt.figure(figsize=(10, 6))
plt.plot(time_tel, speed_heliocentric_kms, label="Heliocentric speed")
plt.plot(time_tel, speed_mars_relative_kms, label="Speed relative to Mars")

plt.axvline(time_tel[i_close], linestyle="--", label="Closest Mars approach")

if i_capture is not None:
    plt.axvline(time_tel[i_capture], linestyle="--", label="Capture burn")

plt.xlabel("Time [days]")
plt.ylabel("Speed [km/s]")
plt.title("Velocity Profile")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "velocity_profile.png", dpi=220)
plt.close()

# 6. Mass plot
plt.figure(figsize=(10, 6))
plt.plot(time_tel, mass_kg, label="Spacecraft mass")

if i_capture is not None:
    plt.axvline(time_tel[i_capture], linestyle="--", label="Capture burn")

plt.xlabel("Time [days]")
plt.ylabel("Mass [kg]")
plt.title("Spacecraft Mass")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "mass_profile.png", dpi=220)
plt.close()

# 7. Distance from Sun
plt.figure(figsize=(10, 6))
plt.plot(time_tel, distance_sun_au, label="Distance from Sun")

plt.xlabel("Time [days]")
plt.ylabel("Distance [AU]")
plt.title("Spacecraft Distance from the Sun")
plt.grid()
plt.legend()
plt.tight_layout()
plt.savefig(figures_dir / "sun_distance_profile.png", dpi=220)
plt.close()

print("Saved:")
print(figures_dir / "trajectory_full.png")
print(figures_dir / "trajectory_mars_zoom.png")
print(figures_dir / "mars_capture_zoom.png")
print(figures_dir / "distance_profile.png")
print(figures_dir / "velocity_profile.png")
print(figures_dir / "mass_profile.png")
print(figures_dir / "sun_distance_profile.png")
print(f"Closest Mars approach = {closest_km:.2f} km at day {closest_day:.2f}")