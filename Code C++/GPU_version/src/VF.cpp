#include "VF.h"

#include <limits>
#include <vector>

Schema_VF::Schema_VF() = default;
Schema_VF::~Schema_VF() = default;

void Schema_VF::init(const int N)
{
    U_n.resize(2, N);
    U_n.setZero();
}

double Schema_Rosanov::CFL_i(const int i)
{
    const double g = 9.81;

    if (i <= 0 || i >= U_n.cols() - 1)  // Ne traite pas les mailles fantômes
        return 0.0;

    double h_g = U_n(0, i);    
    double h_d = U_n(0, i + 1);

    if (h_g <= 0.0 || h_d <= 0.0)       // Pour ne pas diivser par zéros dans le calcul de la vitesse
        return 0.0;                     // Veut dire que les mailles adjacentes à une maille sèche ne sont pas traiter

    double q_g = U_n(1, i);
    double q_d = U_n(1, i + 1);

    double u_g = q_g / h_g;
    double u_d = q_d / h_d;

    double c_g = std::sqrt(g * h_g);
    double c_d = std::sqrt(g * h_d);

    return std::max({
        std::abs(u_g - c_g), std::abs(u_g + c_g),
        std::abs(u_d - c_d), std::abs(u_d + c_d)
    });
}

// La maille a une hauteur h et un fond z ; son voisin a un fond plus haut ou plus bas.
// Au bord, le fond "commun" est z_etoile = max des deux fonds. L'eau qui dépasse ce fond est
// h + z - z_etoile (jamais négative).
double h_reconstruite(double h, double z, double z_etoile)
{
    return std::max(0.0, h + z - z_etoile);  //Renvoit 0.0 si h_i + z_i < z*
}

Eigen::Vector2d Schema_Rosanov::flux_num(const int i, const Parameters & params)
{
    if (i < 0 || i >= U_n.cols() - 1)   // Pour que l'indice soit compatible avec U_n et différent de nx+1
        return Eigen::Vector2d::Zero(); //En effet F_nx+3/2 demanderai U_n(nx+2) qui n'existe pas, 
                                        //Sa valeur n'étant pas utilisée, on renvoit 0.0
    const double g = 9.81;

    if (U_n(0, i) <= 0.0 || U_n(0, i + 1) <= 0.0)   //Attention, on dit là que le flux est nulle dès qu'une maille adjacente
        return Eigen::Vector2d::Zero();             // est sèche, cela empêche donc l'eau d'avancer sur une maille sèche 

    // Vitesses dans la maille de gauche (i) et de droite (i+1)
    const double u_g = U_n(1, i) / U_n(0, i);
    const double u_d = U_n(1, i + 1) / U_n(0, i + 1);

    const double z_etoile = std::max(params.z(i), params.z(i + 1)); // maximum des fonds des mailles adjacentes
    const double h_g = h_reconstruite(U_n(0, i),     params.z(i),     z_etoile); //Hauteur d'eau pris depuis le maximum des 
    const double h_d = h_reconstruite(U_n(0, i + 1), params.z(i + 1), z_etoile); // topologies des mailles adjacentes

    Eigen::Vector2d U_g(h_g, h_g * u_g);
    Eigen::Vector2d U_d(h_d, h_d * u_d);

    double c_g = std::abs(u_g) + std::sqrt(g * h_g);
    double c_d = std::abs(u_d) + std::sqrt(g * h_d);
    double c_i = std::max(c_g, c_d);

    Eigen::Vector2d F_i =
        (fonction_flux(U_g) + fonction_flux(U_d)) * 0.5
        - 0.5 * c_i * (U_d - U_g);

    return F_i;
}

Eigen::Vector2d fonction_flux(Eigen::Vector2d U)
{
    const double g = 9.81;
    if (U(0) <= 0.0)                     
        return Eigen::Vector2d::Zero();  //Pour une maille sèche, comme la hauteur d'eau est nulle, le flux est nul

    double f_q = U(1) * U(1) / U(0) + g * U(0) * U(0) / 2.0;
    return Eigen::Vector2d(U(1), f_q);
}


Eigen::Vector2d Schema_Rosanov::topo(const int i, const Parameters & params ) //Renvoit S_i_n : le sol pour la maille i à l'instant n
{
    const double g = 9.81;

    // Terme source "équilibré" (well-balanced).
    // On ne dérive plus z : on regarde la hauteur de la maille i vue depuis
    // son bord droit (interface i+1/2) et depuis son bord gauche (interface i-1/2).
    const double z_droite = std::max(params.z(i), params.z(i + 1));
    const double z_gauche = std::max(params.z(i - 1), params.z(i));

    const double h_bord_droit  = h_reconstruite(U_n(0, i), params.z(i), z_droite);
    const double h_bord_gauche = h_reconstruite(U_n(0, i), params.z(i), z_gauche);

    Eigen::Vector2d S_i_n;
    S_i_n << 0.0, 0.5 * g * (h_bord_droit * h_bord_droit - h_bord_gauche * h_bord_gauche);

    return S_i_n;
}

void Schema_Rosanov::sol_num(const Parameters & params)
{
    Eigen::MatrixXd U_old = U_n;

    const int N = U_n.cols();
    std::vector<Eigen::Vector2d> fluxes(N);
    for (int i = 0; i < N; ++i)
        fluxes[i] = flux_num(i, params);

    for (int i = 1; i <= params.nx; ++i) {
        U_n.col(i) = U_old.col(i)
                    - (params.dt / params.dx) * (fluxes[i] - fluxes[i - 1])
                    + (params.dt / params.dx) * topo(i, params);
    }

    CL(U_n, params);
}

void Schema_Rosanov::update_dt(Parameters & params)
{
    double c = 0.0;

    for (int i = 1; i <= params.nx; ++i)
        c = std::max(c, CFL_i(i));

    if (c <= 0.0)
        c = std::numeric_limits<double>::epsilon();  //epsilon = 10^{-16}, dans ce cas, dt > t_final (dt prendra une très grande valeur) 
                                                     // et donc config_ini = config_final
    params.update_dt_iterations(params.cfl * params.dx / c);
}

Schema_VF * create_VF_scheme(const Parameters & params) {
    Schema_Rosanov * schema = new Schema_Rosanov();
    schema->init(params.nx + 2);

    for (int i = 0; i <= params.nx + 1; ++i) {
        schema->U_n(0, i) = params.h_0(i);
        schema->U_n(1, i) = params.h_0(i) * params.u_0(i);
    }

    CL(schema->U_n, params);
    return schema;
}