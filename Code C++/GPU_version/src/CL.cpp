#include "CL.h"

// Les colonnes 0 et nx+1 de U sont les mailles fantômes.
void CL(Eigen::MatrixXd & U, const Parameters & params) {
    const int nx = params.nx;

    if (params.test == "lac_repos") {
        // Deux murs : même hauteur, débit opposé
        U(0, 0) = U(0, 1);
        U(1, 0) = -U(1, 1);
        U(0, nx + 1) = U(0, nx);
        U(1, nx + 1) = -U(1, nx);
    } else if (params.test == "ressaut") {
        // Entrée (gauche) : on impose h et q de l'écoulement amont
        U(0, 0) = params.h_0(0);
        U(1, 0) = params.h_0(0) * params.u_0(0);
        // Sortie (droite) : on impose seulement la hauteur aval, q est recopié
        U(0, nx + 1) = params.h_0(nx + 1);
        U(1, nx + 1) = U(1, nx);
    } else {
        // Sortie libre des deux côtés : on recopie la maille voisine
        U(0, 0) = U(0, 1);
        U(1, 0) = U(1, 1);
        U(0, nx + 1) = U(0, nx);
        U(1, nx + 1) = U(1, nx);
    }
}
