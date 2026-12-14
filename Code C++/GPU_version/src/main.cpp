#include "Parameters.h"
#include "Resolution.h"

#include <string>
#include <Eigen/Dense>


int main(int argc, char ** argv)
{
	if (argc!=2) {
	std::cerr << "usage: " << argv[0] << " <input.toml>" << std::endl;
	exit(-1);
	}
	// Sinon : le nom du fichier est dans argv[1]

	const std::string filename = argv[1];

	/*************************
	* 1 - Lecture de test.toml
	*************************/
	Parameters params;
	params.read_from_file( filename );
	
	/*************************
	* 2 - Vérification de la compilation
	*************************/
	if (params.mode == "test") {
		std::cout << "Mode de test d'exécution (rien n'est calculé)." << std::endl;
	} else {
		params.init_scheme();
		Eigen::MatrixXd result = integrate_ode(params);
		}
		

	return 0;
}

