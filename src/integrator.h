#pragma once
#include "spacecraft.h"

struct State {
    Vector2 r;
    Vector2 v;
};

State derivative(State s, double t, double mars_phase);
State add_state(State s, State k, double a);

void rk4_step(Spacecraft& s, double t, double dt, double mars_phase);