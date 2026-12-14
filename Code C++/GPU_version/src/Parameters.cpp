#include "Parameters.h"
#include <toml11/single_include/toml.hpp>
#include <iostream>
#include <cmath>

void Parameters::read_from_file( const std::string & filename )
{
    this->tomlfile = toml::parse(filename, toml::spec::v(1,1,0));
    
    // Récupère chaque paramètre
    this->t_final = toml::find<double>(this->tomlfile, "t_final");
    this->dx = toml::find<double>(this->tomlfile, "dx");
    this->Lx = toml::find<double>(this->tomlfile, "Lx");
    // Nombre de mailles arrondi, puis dx recalculé pour que nx * dx = Lx
    this->nx = std::lround(this->Lx / this->dx);
    this->dx = this->Lx / this->nx;
    this->output = toml::find<std::string>(this->tomlfile, "output");
    this->mode = toml::find<std::string>(this->tomlfile, "mode");
    this->test = toml::find<std::string>(this->tomlfile, "test");
    this->cfl = toml::find<double>(this->tomlfile, "cfl");
    
    this->save_output = !this->output.empty();

    // Vérification de la cohérence des paramètres
    if (this->dx < 1e-12) {
        std::cerr << "dx ne peut pas être si petit ! " << this->dx << std::endl;
        exit(-2);
    }

    if (this->t_final <= 0.0) {
        std::cerr << "t_final doit être > 0 ! " << this->t_final << std::endl;
        exit(-2);
    }

    if (this->cfl > 1.0) {std::cout << "Attention instabilité en approche : cfl > 1.0 !" << std::endl;}
}

void Parameters::print( std::ostream & output ) const
{
    output << "# ------------------------" << std::endl;
    output << "# Temps final : " << this->t_final << std::endl;
    output << "# Pas : " << this->dx << std::endl;
    output << "# Mode : " << this->mode << std::endl;
    if (this->save_output) {
        output << "# Fichier de sortie : " << this->output << std::endl;
    }
    else {
        output << "# Pas de fichier de sortie." << std::endl;
    }
    output << "# ------------------------" << std::endl;
}

void Parameters::init_scheme() {
    const int size = this->nx + 2;
    this->x.resize(size);
    this->z.resize(size);
    this->h_0.resize(size);
    this->u_0.resize(size);

    const double g = 9.81;
    const double pi = 3.141592653589793;

    for (int i = 0; i <= this->nx + 1; i++) {
        // Centre de la maille i, domaine centré sur 0 : [-Lx/2, Lx/2]
        this->x[i] = -this->Lx / 2.0 + (i - 0.5) * this->dx;
    }

    // Trois cas tests, choisis par le paramètre "test" du fichier TOML
    if (this->test == "lac_repos") {
        // Une bosse au fond, une surface plate (h + z = 0.5), de l'eau immobile
        for (int i = 0; i <= this->nx + 1; i++) {
            if (std::abs(this->x[i]) < 0.2) {
                this->z[i] = 0.1 * (1.0 + std::cos(pi * this->x[i] / 0.2));
            } else {
                this->z[i] = 0.0;
            }
            this->h_0[i] = 0.5 - this->z[i];
            this->u_0[i] = 0.0;
        }
    } else if (this->test == "ressaut") {
        // Écoulement torrentiel à gauche (Fr = 2), fluvial à droite
        // Fr doit être > 1, sinon il n'y a pas de ressaut
        const double Fr = 2.0;
        // Hauteur amont h1, hauteur aval h2, débit q (le même partout)
        const double h1 = 1.0;
        const double h2 = h1 * (std::sqrt(1.0 + 8.0 * Fr * Fr) - 1.0) / 2.0;
        const double q  = Fr * std::sqrt(g * h1 * h1 * h1);
        for (int i = 0; i <= this->nx + 1; i++) {
            this->z[i] = 0.0;
            this->h_0[i] = h1 + (h2 - h1) * (1.0 + std::tanh(this->x[i])) / 2.0;
            this->u_0[i] = q / this->h_0[i];
        }
    } else if (this->test == "rupture_barrage") {
        // Un barrage en x = 0 : 2 m d'eau à gauche, 1 m à droite, eau immobile
        for (int i = 0; i <= this->nx + 1; i++) {
            this->z[i] = 0.0;
            if (this->x[i] < 0.0) {
                this->h_0[i] = 2.0;
            } else {
                this->h_0[i] = 1.0;
            }
            this->u_0[i] = 0.0;
        }
    } else {
        std::cerr << "Fonction de test invalide : " << this->test << std::endl;
        exit(-1);
    }
}

void Parameters::update_dt_iterations(const double dt) {
    this -> dt = dt;
}