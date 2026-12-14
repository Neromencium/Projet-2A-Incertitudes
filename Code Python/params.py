import numpy as np


g = 9.81

t_max = 0.1
a, b = 0, 1

n_x = 101
dx = (b-a)/(n_x - 1)

list_x = [a + dx*i for i in range(n_x)]
list_c_x = np.array([a + (i + 0.5) * dx for i in range(n_x)])

list_cond = [1, 1]

list_Dir = np.array([ [10,0],
                      [0,0] ])
list_Neu = np.array([ [0,0],
                      [0,0] ])

step = 10
file_name_output = "saint_venant.gif"

test_choisi = 2

