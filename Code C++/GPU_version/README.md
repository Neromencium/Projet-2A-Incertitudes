Prérequis : Eigen 3.4 et toml11 dans ~/libraries/

Compilation (dans ce dossier) :
  cmake .
  make

Cas tests :
  ./build/tp3_ode_Debug tests/lac_repos.toml
  ./build/tp3_ode_Debug tests/ressaut.toml
  ./build/tp3_ode_Debug tests/rupture_barrage.toml

Tracé (gnuplot) :
  gnuplot -e "cas='ressaut'" trace.gp
