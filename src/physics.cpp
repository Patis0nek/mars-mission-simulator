#include "physics.h"
#include "constants.h"
#include "integrator.h"
#include <cmath>
#include <fstream>

using namespace std;

Vector2 gravity(Vector2 r, Body b)
{
    Vector2 dr = b.r - r;
    double d = norm(dr);

    return dr * (G * b.mass / pow(d, 3.0));
}

Body earth_position(double t)
{
    Body earth;

    double angle = earth_omega * t;

    earth.mass = mearth;
    earth.r = Vector2(rearth_orbit * cos(angle), rearth_orbit * sin(angle));
    earth.v = Vector2(-rearth_orbit * earth_omega * sin(angle), rearth_orbit * earth_omega * cos(angle));

    return earth;
}

Body mars_position(double t, double phase)
{
    Body mars;

    double angle = phase + mars_omega * t;

    mars.mass = mmars;
    mars.r = Vector2(rmars_orbit * cos(angle), rmars_orbit * sin(angle));
    mars.v = Vector2(-rmars_orbit * mars_omega * sin(angle), rmars_orbit * mars_omega * cos(angle));

    return mars;
}

Vector2 acceleration(Vector2 r, double t, double mars_phase)
{
    Body sun;
    sun.mass = msun;
    sun.r = Vector2(0.0, 0.0);
    sun.v = Vector2(0.0, 0.0);

    Body earth = earth_position(t);
    Body mars = mars_position(t, mars_phase);

    return gravity(r, sun) + gravity(r, earth) + gravity(r, mars);
}

MissionResult simulate_mission(MissionParameters p, bool save_trajectory)
{
    ofstream file;
    ofstream telemetry;

    if (save_trajectory) {
        file.open("results/trajectory.txt");
        telemetry.open("results/telemetry.txt");
    }

    double dt = 120.0;
    double mission_time = 430.0 * day;

    double transfer_a = 0.5 * (rearth_orbit + rmars_orbit);

    Body earth = earth_position(0.0);
    Body mars = mars_position(0.0, p.mars_phase);

    double parking_altitude = 300000.0;
    double parking_radius = rearth + parking_altitude;

    double earth_mu = G * mearth;
    double mars_mu = G * mmars;

    double earth_speed = sqrt(G * msun / rearth_orbit);
    double transfer_speed_at_earth = sqrt(G * msun * (2.0 / rearth_orbit - 1.0 / transfer_a));

    double v_inf_earth = transfer_speed_at_earth - earth_speed;

    double parking_speed = sqrt(earth_mu / parking_radius);
    double escape_speed = sqrt(2.0 * earth_mu / parking_radius);

    double launch_dv_estimate = sqrt(v_inf_earth * v_inf_earth + escape_speed * escape_speed) - parking_speed;
    launch_dv_estimate *= p.launch_dv_factor;

    Vector2 radial = unit(earth.r);
    Vector2 tangential = unit(earth.v);

    Spacecraft s;
    s.r = earth.r + radial * parking_radius;
    s.v = earth.v + tangential * parking_speed;
    s.mass = 30000.0;
    s.dry_mass = 6000.0;
    s.fuel_used = 0.0;
    s.exhaust_velocity = 4500.0;

    double initial_mass = s.mass;
    double initial_available_delta_v = available_delta_v(s);

    double launch_dv = burn(s, tangential, launch_dv_estimate);

    double closest_mars = 1.0e100;
    double closest_mars_time = 0.0;
    double mars_relative_speed_at_closest = 0.0;
    double max_sun_distance = 0.0;

    double previous_mars_distance = 1.0e100;

    double capture_dv_estimate = 0.0;
    double capture_dv = 0.0;
    double capture_time = 0.0;
    double capture_distance = 0.0;

    bool captured = false;

    int step = 0;
    int save_every = 30;

    for (double t = 0.0; t <= mission_time; t += dt) {
        earth = earth_position(t);
        mars = mars_position(t, p.mars_phase);

        double mars_distance = norm(s.r - mars.r);
        double sun_distance = norm(s.r);

        if (t > 60.0 * day && mars_distance < closest_mars) {
            closest_mars = mars_distance;
            closest_mars_time = t;
            mars_relative_speed_at_closest = norm(s.v - mars.v);
        }

        if (sun_distance > max_sun_distance) {
            max_sun_distance = sun_distance;
        }

        if (!captured && t > 150.0 * day && mars_distance < 1000000.0 * 1000.0 && mars_distance > previous_mars_distance) {
            Vector2 r_rel = s.r - mars.r;
            Vector2 v_rel = s.v - mars.v;

            double r_mars = norm(r_rel);
            double circular_speed = sqrt(mars_mu / r_mars);

            double h = r_rel.x * v_rel.y - r_rel.y * v_rel.x;

            Vector2 tangential_mars;

            if (h >= 0.0) {
                tangential_mars = Vector2(-r_rel.y, r_rel.x);
            } else {
                tangential_mars = Vector2(r_rel.y, -r_rel.x);
            }

            tangential_mars = unit(tangential_mars);

            Vector2 desired_v = mars.v + tangential_mars * circular_speed;
            Vector2 dv_vector = desired_v - s.v;

            capture_dv_estimate = norm(dv_vector);
            capture_dv = burn(s, dv_vector, capture_dv_estimate);

            capture_time = t;
            capture_distance = r_mars;

            if (capture_dv > 0.99 * capture_dv_estimate) {
                captured = true;
            }
        }

        previous_mars_distance = mars_distance;

        if (save_trajectory && step % save_every == 0) {
            double distance_earth_km = norm(s.r - earth.r) / 1000.0;
            double distance_mars_km = norm(s.r - mars.r) / 1000.0;
            double distance_sun_au = norm(s.r) / rearth_orbit;

            double speed_heliocentric_kms = norm(s.v) / 1000.0;
            double speed_mars_relative_kms = norm(s.v - mars.v) / 1000.0;

            file << t / day << " " << earth.r.x << " " << earth.r.y << " " << mars.r.x << " " << mars.r.y << " " << s.r.x << " " << s.r.y << " " << s.mass << endl;

            telemetry << t / day << " " << distance_earth_km << " " << distance_mars_km << " " << distance_sun_au << " " << speed_heliocentric_kms << " " << speed_mars_relative_kms << " " << s.mass
                      << " " << (captured ? 1 : 0) << endl;
        }

        rk4_step(s, t, dt, p.mars_phase);

        step++;
    }

    MissionResult result;

    result.closest_mars = closest_mars;
    result.closest_mars_time = closest_mars_time;
    result.mars_relative_speed = mars_relative_speed_at_closest;
    result.max_sun_distance = max_sun_distance;

    result.launch_dv_estimate = launch_dv_estimate;
    result.launch_dv_applied = launch_dv;

    result.capture_dv_estimate = capture_dv_estimate;
    result.capture_dv_applied = capture_dv;
    result.capture_time = capture_time;
    result.capture_distance = capture_distance;

    result.initial_mass = initial_mass;
    result.final_mass = s.mass;
    result.fuel_used = s.fuel_used;
    result.initial_available_delta_v = initial_available_delta_v;

    result.captured = captured;

    return result;
}