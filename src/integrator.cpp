#include "integrator.h"
#include "physics.h"

State derivative(State s, double t, double mars_phase)
{
    State ds;

    ds.r = s.v;
    ds.v = acceleration(s.r, t, mars_phase);

    return ds;
}

State add_state(State s, State k, double a)
{
    State result;

    result.r = s.r + k.r * a;
    result.v = s.v + k.v * a;

    return result;
}

void rk4_step(Spacecraft& s, double t, double dt, double mars_phase)
{
    State y;
    y.r = s.r;
    y.v = s.v;

    State k1 = derivative(y, t, mars_phase);
    State k2 = derivative(add_state(y, k1, dt / 2.0), t + dt / 2.0, mars_phase);
    State k3 = derivative(add_state(y, k2, dt / 2.0), t + dt / 2.0, mars_phase);
    State k4 = derivative(add_state(y, k3, dt), t + dt, mars_phase);

    s.r = s.r + (k1.r + k2.r * 2.0 + k3.r * 2.0 + k4.r) * (dt / 6.0);
    s.v = s.v + (k1.v + k2.v * 2.0 + k3.v * 2.0 + k4.v) * (dt / 6.0);
}