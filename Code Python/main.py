import os
import sys
from pathlib import Path

current_dir = Path(__file__).resolve().parent

os.chdir(current_dir)

sys.path.insert(0, str(current_dir))

import numpy as np
import matplotlib.pyplot as plt
from params import *
from volume_schema import *



U = np.empty((2, n_x))
print("n_x = ", n_x)


if test_choisi == 1:
    # --- TEST 1 : Lac au repos ---
    eta_0 = 1.0  # Cote de la surface libre plate
    
    def z(x):
        return 0.2 * np.exp(-20.0 * (x - 0.5)**2)
    
    for i in range(n_x):
        h_i = max(0.0, eta_0 - z(list_c_x[i]))
        q_i = 0.0
        U[:, i] = [h_i, q_i]

    list_cond = [0, 0]

    list_Dir = np.array([ [1,1],
                          [0,0] ])
    list_Neu = np.array([ [0,0],
                          [0,0] ])
    
    t_max = 1.0
    
    U_0 = U.copy()



elif test_choisi == 2:
    # --- TEST 2 : Rupture de barrage (fond plat) ---   
    def z(x):
        return np.zeros_like(x)   
       
    for i in range(n_x):
        if list_c_x[i] < 0.5:
            h_i = 2.0
        else:
            h_i = 1.0
        q_i = 0.0
        U[:, i] = [h_i, q_i]
        
    list_cond = [1, 1]

    list_Dir = np.array([ [10,0],
                          [0,0] ])
    list_Neu = np.array([ [0,0],
                          [0,0] ])
    
    t_max = 0.040
    
    U_0 = U.copy()


Un1 = np.empty_like(U)

U = schema_Vf(U, Un1, t_max, a, dx, n_x, list_c_x, list_cond, list_Neu, list_Dir, z)


plt.figure()
plt.plot(list_c_x, U_0[0,:], label="Hauteur d'eau intiale h_0")
plt.plot(list_c_x, U[0,:], label="Hauteur d'eau h")
plt.plot(list_c_x, z(np.array(list_c_x)), label="Topographie z")
plt.plot(list_c_x, U[0,:] + z(np.array(list_c_x)), label="Surface libre (h+z) à t_max", linestyle="--")
plt.legend(loc = "best")
plt.xlabel("x")
plt.ylabel("Hauteur (m)")
plt.grid()
plt.show()

