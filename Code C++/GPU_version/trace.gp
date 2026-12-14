# Utilisation : gnuplot -e "cas='ressaut'" trace.gp
if (!exists("cas")) cas = "ressaut"
set grid
set xlabel "x (m)"
set ylabel "hauteur (m)"
plot "results/".cas."_initial.dat" u 1:4 w l lw 2 t "surface h+z, début", \
     "results/".cas."_final.dat"   u 1:4 w l lw 2 t "surface h+z, fin", \
     "results/".cas."_final.dat"   u 1:2 w filledcurves y1=0 t "fond z"
pause -1 "Appuyer sur Entrée pour fermer"
