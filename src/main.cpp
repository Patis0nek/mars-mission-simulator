#include "constants.h"
#include "physics.h"
#include <cmath>
#include <fstream>
#include <iostream>

using namespace std;

int main()
{
    ofstream summary("results/summary.txt");

    double transfer_a = 0.5 * (rearth_orbit + rmars_orbit);
    double transfer_time = pi * sqrt(pow(transfer_a, 3.0) / (G * msun));

    MissionParameters p;

    p.mars_phase = 1.09399;
    p.launch_dv_factor = 1.11;

    MissionResult r = simulate_mission(p, true);

    summary << "Mars Mission Simulator - Mission Summary" << endl;
    summary << endl;
    summary << "transfer type = Hohmann transfer with numerical correction" << endl;
    summary << "integration method = RK4" << endl;
    summary << "gravity sources = Sun, Earth, Mars" << endl;
    summary << endl;

    summary << "initial spacecraft mass = " << r.initial_mass << " kg" << endl;
    summary << "final spacecraft mass = " << r.final_mass << " kg" << endl;
    summary << "fuel used = " << r.fuel_used << " kg" << endl;
    summary << "initial available delta-v = " << r.initial_available_delta_v << " m/s" << endl;
    summary << endl;

    summary << "Mars phase = " << p.mars_phase << " rad" << endl;
    summary << "launch delta-v factor = " << p.launch_dv_factor << endl;
    summary << endl;

    summary << "launch delta-v estimate = " << r.launch_dv_estimate << " m/s" << endl;
    summary << "launch delta-v applied = " << r.launch_dv_applied << " m/s" << endl;
    summary << "Mars capture delta-v estimate = " << r.capture_dv_estimate << " m/s" << endl;
    summary << "Mars capture delta-v applied = " << r.capture_dv_applied << " m/s" << endl;
    summary << "total delta-v applied = " << r.launch_dv_applied + r.capture_dv_applied << " m/s" << endl;
    summary << endl;

    summary << "Hohmann transfer time = " << transfer_time / day << " days" << endl;
    summary << "closest Mars approach before capture = " << r.closest_mars / 1000.0 << " km" << endl;
    summary << "time of closest Mars approach = " << r.closest_mars_time / day << " days" << endl;
    summary << "Mars relative speed at closest approach = " << r.mars_relative_speed << " m/s" << endl;
    summary << "maximum Sun distance = " << r.max_sun_distance / 1000.0 << " km" << endl;
    summary << endl;

    summary << "capture time = " << r.capture_time / day << " days" << endl;
    summary << "capture distance from Mars center = " << r.capture_distance / 1000.0 << " km" << endl;

    if (r.captured) {
        summary << "Mars encounter status = captured into Mars orbit" << endl;
    } else {
        summary << "Mars encounter status = not captured" << endl;
    }

    return 0;
}