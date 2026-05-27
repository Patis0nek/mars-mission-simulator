#pragma once
#include <cmath>

const double pi = 3.141592653589793;
const double G = 6.67430e-11;

const double msun = 1.9885e30;
const double mearth = 5.9722e24;
const double mmars = 6.4171e23;

const double rearth_orbit = 1.495978707e11;
const double rmars_orbit = 2.2794382e11;

const double rearth = 6371000.0;
const double rmars = 3389500.0;

const double earth_period = 365.25 * 24.0 * 3600.0;
const double mars_period = 686.98 * 24.0 * 3600.0;

const double earth_omega = 2.0 * pi / earth_period;
const double mars_omega = 2.0 * pi / mars_period;

const double day = 24.0 * 3600.0;