import os
import numpy as np
from params import g, step, file_name_output
import matplotlib.pyplot as plt
from PIL import Image


def lambda1(U):
    h = U[0] 
    q = U[1]
    if h == 0 : return 0
    return q/h - np.sqrt(g*h)


def lambda2(U):
    h = U[0] 
    q = U[1]
    if h == 0 : return 0
    return q/h + np.sqrt(g*h)


def eval_f(U):
    h = U[0] 
    q = U[1]
    if h == 0 : return 0
    return np.array([ [q],[q**2/h + g*h**2/2] ])


def create_image(list_c_x, z_eval, U, y_max, time, frame_idx, filenames):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(list_c_x, 0, z_eval, color='saddlebrown', alpha=0.6)
    ax.plot(list_c_x, U[0, :], color='blue', linewidth=2)
    ax.plot(list_c_x, z_eval, color='black', linewidth=1)
    ax.plot(list_c_x, U[0, :]+z_eval, "-r")
    
    ax.set_ylim(0, y_max*1.2)
    
    ax.set_xlabel("Position x (m)")
    ax.set_ylabel("Hauteur (m)")
    ax.set_title(f"Écoulement 1D - Saint-Venant (t = {time:.3f}s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    filename = f"temp_frame_{frame_idx:04d}.png"
    plt.savefig(filename, dpi=100)
    plt.close(fig)
    filenames.append(filename)
    
    return filenames


def calc_hr(Z_G, Z_D, U_G, U_D):
    Z_inter = max(Z_G, Z_D)
    
    h_G = max( 0, U_G[0] + Z_G - Z_inter)
    h_D = max( 0, U_D[0] + Z_D - Z_inter )
    
    return np.array( [h_G,U_G[1]] ), np.array( [h_D,U_D[1]] )
    


def schema_Vf(U, Un1, t_max, a, dx, n_x, list_c_x, list_cond, list_Neu, list_Dir, z):
    
    time = 0.0

    # Tableau des valeurs des 2 flux calculés pour chaque maille
    tab_F = np.empty((4,n_x)) 

    k = 0
    frame_idx = 0
    filenames = []
    
    # Évaluation de la bathymétrie pour le tracé (si z est une fonction ou un tableau)
    z_eval = z(list_c_x) if callable(z) else z
    z_bg = z(list_c_x[0] - dx)
    z_bd = z(list_c_x[-1] + dx)
    
    y_max = np.max(U[0,:])
    
    if list_cond[0] == 0 : y_max = np.max([ y_max, list_Dir[0,0] ])
    
    if list_cond[1] == 0 : y_max = np.max([ y_max, list_Dir[0,1] ])
    
    
    filenames = create_image(list_c_x, z_eval, U, y_max, time, frame_idx, filenames)
    frame_idx += 1
    
    
    
    while(time <= t_max):
        
        print("Temps actuel :", time)
        
        list_c = []            
        
        for i in range(1, n_x-1):  # Boucle sur chaque maille intérieure
        
            # Interface i-1/2
            U_G, U_D = calc_hr(z_eval[i-1], z_eval[i], U[:,i-1], U[:,i])
            
            c1 = np.max([ np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                         np.abs(lambda2(U_G)), np.abs(lambda2(U_D)) ])    
        
            F1 = (eval_f(U_G) + eval_f(U_D))/2 - c1 * (U_D[:,None] - U_G[:,None])/2
        
        
            # Interface i+1/2
                   
            U_G, U_D = calc_hr(z_eval[i], z_eval[i+1], U[:,i], U[:,i+1])
            
            c2 = np.max([ np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                         np.abs(lambda2(U_G)), np.abs(lambda2(U_D)) ])    
        
            F2 = (eval_f(U_G) + eval_f(U_D))/2 - c2 * (U_D[:,None] - U_G[:,None])/2


            list_c.append( np.max([c1, c2]) )
            
            tab_F[0:2,i] = F1.flatten()
            tab_F[2:4,i] = F2.flatten()


        ########### --- Maille bord gauche ---   
        
        # Interface i-1/2
        
        if list_cond[0] == 0:
            U_ghost = 2*list_Dir[:,0] - U[:,0]
        else:
            U_ghost = U[:,0] - dx*list_Neu[:,0]
        

        U_G, U_D = calc_hr(z_bg, z_eval[0], U_ghost, U[:,0])
        
        c1 = np.max([ np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                     np.abs(lambda2(U_G)), np.abs(lambda2(U_D)) ])    
    
        F1 = (eval_f(U_G) + eval_f(U_D))/2 - c1 * (U_D[:,None] - U_G[:,None])/2
        

        # Interface i+1/2
        
        U_G, U_D = calc_hr(z_eval[0], z_eval[1], U[:,0], U[:,1])
        
        c2 = np.max([ np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                     np.abs(lambda2(U_G)), np.abs(lambda2(U_D)) ])    
    
        F2 = (eval_f(U_G) + eval_f(U_D))/2 - c2 * (U_D[:,None] - U_G[:,None])/2
            

        list_c.append( np.max([c1, c2]) )

        tab_F[0:2,0] = F1.flatten()
        tab_F[2:4,0] = F2.flatten()
            
            
        ########### --- Maille bord droit ---           
        
        # Interface i-1/2
               
        U_G, U_D = calc_hr(z_eval[n_x - 2], z_eval[n_x - 1], U[:,n_x - 2], U[:,n_x - 1])
        
        c1 = np.max([np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                     np.abs(lambda2(U_G)), np.abs(lambda2(U_D))])    
        F1 = (eval_f(U_G) + eval_f(U_D))/2 - c1 * (U_D[:,None] - U_G[:,None])/2
    
    
        # Interface i+1/2
    
        if list_cond[1] == 0:
            U_ghost = 2*list_Dir[:,1] - U[:,n_x - 1]
        else:
            U_ghost = U[:,n_x - 1] + dx*list_Neu[:,1]
            
        U_G, U_D = calc_hr(z_eval[n_x - 1], z_eval[n_x - 1], U[:,n_x - 1], U_ghost)
        c2 = np.max([np.abs(lambda1(U_G)), np.abs(lambda1(U_D)),
                     np.abs(lambda2(U_G)), np.abs(lambda2(U_D))])           
        
        F2 = (eval_f(U_G) + eval_f(U_D))/2 - c2 * (U_D[:,None] - U_G[:,None])/2
        
        
        list_c.append( np.max([c1, c2]) )

        tab_F[0:2, n_x - 1] = F1.flatten()
        tab_F[2:4, n_x - 1] = F2.flatten()
            
            
        # --- Obtention de dt ---
            
        dt = 0.5 * dx / np.max(list_c)


        # --- Calcul du terme source ---
        
        S = np.empty((2,n_x))
        
        for i in range(n_x):
            
            S[0, i] = 0
            
            #---
            
            if i != 0 : Z_G1 = z_eval[i-1] 
            else : Z_G1 = z_bg
            Z_D1 = z_eval[i]
            
            Z_G2 = z_eval[i]
            if i != n_x - 1 : Z_D2 = z_eval[i+1] 
            else : Z_D2 = z_bd
            
            Z_inter1 = max(Z_G1, Z_D1)
            Z_inter2 = max(Z_G2, Z_D2)
            
            h_i = U[0,i]
            z_i = z_eval[i]
            
            S[1, i] = g/(2*dx)  * ( max( 0, h_i + z_i - Z_inter2 )**2 - \
                               max( 0, h_i + z_i - Z_inter1 )**2 )
            
                
        # --- Màj de la solution ---         

        for i in range(n_x):
           
            Un1[:,i] = U[:,i] - dt/dx * ( tab_F[2:4,i] - tab_F[0:2,i] ) + dt * S[:,i]
        
        U = Un1.copy()

        time += dt
        
        k += 1
        
        if k % step == 0:
            filenames = create_image(list_c_x, z_eval, U, y_max, time, frame_idx, filenames)
            frame_idx += 1
        
    filenames = create_image(list_c_x, z_eval, U, y_max, time, frame_idx, filenames)
    frame_idx += 1




        
    print("Assemblage du GIF avec Pillow...")

    # Ouverture de toutes les images sauvegardées
    images = [Image.open(filename) for filename in filenames]
    
    # Sauvegarde sous forme de GIF animé
    images[0].save(
        file_name_output,
        save_all=True,
        append_images=images[1:],
        duration=100,  # Durée de chaque image en millisecondes (100 ms = 0.1 s)
        loop=0         # 0 = boucle infinie
    )
    
    # Nettoyage des images temporaires sur le disque
    for filename in filenames:
        os.remove(filename)
        
    print("GIF généré avec succès : " + file_name_output)
            
    
    return U
