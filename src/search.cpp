#include "constants.h"
#include "physics.h"
#include <fstream>
#include <iostream>

using namespace std;

int main()
{
    ofstream file("./results/search.txt");

    double transfer_a = 0.5 * (rearth_orbit + rmars_orbit);
    double transfer_time = pi * sqrt(pow(transfer_a, 3.0) / (G * msun));
    double hohmann_phase = pi - mars_omega * transfer_time;

    double best_distance = 1.0e100;
    double best_phase = 0.0;
    double best_factor = 0.0;
    double best_time = 0.0;

    for (double phase_shift = -1.2; phase_shift <= 1.2; phase_shift += 0.02) {
        for (double factor = 0.95; factor <= 1.15; factor += 0.005) {
            MissionParameters p;
            p.mars_phase = hohmann_phase + phase_shift;
            p.launch_dv_factor = factor;

            MissionResult r = simulate_mission(p, false);

            file << p.mars_phase << " " << phase_shift << " " << factor << " " << r.closest_mars / 1000.0 << " " << r.closest_mars_time / day << " " << r.max_sun_distance / 1000.0 << endl;

            if (r.closest_mars < best_distance) {
                best_distance = r.closest_mars;
                best_phase = p.mars_phase;
                best_factor = factor;
                best_time = r.closest_mars_time;
            }
        }
    }

    cout << "best Mars phase = " << best_phase << endl;
    cout << "best launch factor = " << best_factor << endl;
    cout << "closest Mars approach = " << best_distance / 1000.0 << " km" << endl;
    cout << "time = " << best_time / day << " days" << endl;

    return 0;
}