#ifndef RESOLUTION_H
#define RESOLUTION_H

#include <Eigen/Dense>
#include "Parameters.h"
#include "VF.h"

Eigen::MatrixXd integrate_ode(Parameters & params);

#endif
