#include "Resolution.h"
#include <fstream>
#include <algorithm>

namespace {
// Un seul fichier par sortie, avec toutes les colonnes utiles.
// Exemple : output = "results/ressaut.dat" et suffixe = "final"  ->  "results/ressaut_final.dat"
void write_step_output(const Parameters & params, const Schema_VF * schema,
                       double time, const std::string & suffixe)
{
	std::string nom = params.output;
	const std::size_t dot = nom.find_last_of('.');
	if (dot != std::string::npos)
		nom = nom.substr(0, dot);          // on enlève l'extension ".dat"
	nom = nom + "_" + suffixe + ".dat";

	std::ofstream file(nom);
	if (!file) {
		std::cerr << "Can't open file " << nom << " for output!" << std::endl;
		exit(-3);
	}

	params.print(file);
	file << "# temps = " << time << std::endl;
	file << "# x\tz\th\th+z\tq" << std::endl;

	for (int i = 1; i <= params.nx; ++i) {
		const double h = schema->U_n(0, i);
		const double q = schema->U_n(1, i);
		file << params.x(i) << "\t" << params.z(i) << "\t" << h << "\t"
		     << h + params.z(i) << "\t" << q << std::endl;
	}
}
}

Eigen::MatrixXd integrate_ode(Parameters & params)
{
	double t = 0.0;
	Schema_VF * schema = create_VF_scheme(params);

	schema->update_dt(params);

	if (params.save_output)
		write_step_output(params, schema, t, "initial");

	while (t < params.t_final) {
		const double step_dt = std::min(params.dt, params.t_final - t);  //Dans le cas où, t + dt > t_final
		params.dt = step_dt; 											 // Ce qui est probable au dernier pas de temps						
		schema->sol_num(params);
		schema->update_dt(params);

		t += step_dt;
	}

	if (params.save_output)
		write_step_output(params, schema, t, "final");

	Eigen::MatrixXd result = schema->U_n;
	delete schema;
	return result;
}