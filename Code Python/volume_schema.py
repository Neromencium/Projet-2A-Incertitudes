import os
import numpy as np
from params import g, step, file_name_output
import matplotlib.pyplot as plt
from PIL import Image


def lambda1(U):
    h = U[0] 
    q = U[1]
    return q/h - np.sqrt(g*h)


def lambda2(U):
    h = U[0] 
    q = U[1]
    return q/h + np.sqrt(g*h)


def eval_f(U):
    h = U[0] 
    q = U[1]
    return np.array([ [q],[q**2/h + g*h**2/2] ])


def schema_Vf(U, Un1, t_max, a, dx, n_x, list_c_x, list_cond, list_Neu, list_Dir, z):
    
    time = 0.0

    # Tableau des valeurs des 2 flux calculés pour chaque maille
    tab_F = np.empty((4,n_x)) 

    k = 0
    frame_idx = 0
    filenames = []
    
    # Évaluation de la bathymétrie pour le tracé (si z est une fonction ou un tableau)
    z_eval = z(list_c_x) if callable(z) else z
    
    y_max = np.max(U[0,:])
    
    if list_cond[0] == 0 : y_max = np.max([ y_max, list_Dir[0,0] ])
    
    if list_cond[1] == 0 : y_max = np.max([ y_max, list_Dir[0,1] ])
    
    
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(list_c_x, 0, z_eval, color='saddlebrown', alpha=0.6)
    ax.plot(list_c_x, U[0, :], color='blue', linewidth=2)
    ax.plot(list_c_x, z_eval, color='black', linewidth=1)
    
    ax.set_ylim(0, y_max*1.2)
    
    ax.set_xlabel("Position x (m)")
    ax.set_ylabel("Hauteur (m)")
    ax.set_title(f"Écoulement 1D - Saint-Venant (t = {time:.3f}s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    filename = f"temp_frame_{frame_idx:04d}.png"
    plt.savefig(filename, dpi=100)
    plt.close(fig)
    filenames.append(filename)
    frame_idx += 1
    
    
    
    while(time <= t_max):
        
        print("Temps actuel :", time)
        
        list_c = []
        
        for i in range(1, n_x-1):  # Boucle sur chaque maille intérieure
            f_Ui = eval_f(U[:,i])  
    
            f_Ui_p1 = eval_f(U[:,i+1])  
            
            f_Ui_m1 = eval_f(U[:,i-1])    
    
            c1 = np.max([ np.abs(lambda1(U[:,i-1])), np.abs(lambda1(U[:,i])),
                         np.abs(lambda2(U[:,i-1])), np.abs(lambda2(U[:,i])) ])      
            
            F1 = (f_Ui_m1 + f_Ui)/2 - c1 * (U[:,i][:,None] - U[:,i-1][:,None])/2
            
            c2 = np.max([ np.abs(lambda1(U[:,i+1])), np.abs(lambda1(U[:,i])),
                         np.abs(lambda2(U[:,i+1])), np.abs(lambda2(U[:,i])) ])   
            
            F2 = (f_Ui + f_Ui_p1)/2 - c2 * (U[:,i+1][:,None] - U[:,i][:,None])/2

            list_c.append( np.max([c1, c2]) )
            
            tab_F[0:2,i] = F1.flatten()
            tab_F[2:4,i] = F2.flatten()


        # --- Maille bord gauche ---
        
        
        f_Ui = eval_f(U[:,0])    

        f_Ui_p1 = eval_f(U[:,1])
    
        if list_cond[0] == 0:
                            
            U_dir = 2*list_Dir[:,0] - U[:,0]
            f_Ui_m1 = eval_f(U_dir)

            c1 = np.max([ np.abs(lambda1(U_dir)), np.abs(lambda1(U[:,0])),
                         np.abs(lambda2(U_dir)), np.abs(lambda2(U[:,0])) ])              
            F1 = (f_Ui_m1 + f_Ui)/2 - c1 * (U[:,0][:,None] - U_dir[:,None])/2
            
        else :
             
            U_neu = U[:,0] - dx*list_Neu[:,0]
            f_Ui_m1 = eval_f(U_neu)
            
            c1 = np.max([ np.abs(lambda1(U_neu)), np.abs(lambda1(U[:,0])),
                         np.abs(lambda2(U_neu)), np.abs(lambda2(U[:,0])) ])              
            F1 = (f_Ui_m1 + f_Ui)/2 - c1 * (U[:,0][:,None] - U_neu[:,None])/2
        

        c2 = np.max([ np.abs(lambda1(U[:,1])), np.abs(lambda1(U[:,0])),
                     np.abs(lambda2(U[:,1])), np.abs(lambda2(U[:,0])) ])   
        F2 = (f_Ui + f_Ui_p1)/2 - c2 * (U[:,1][:,None] - U[:,0][:,None])/2

        list_c.append( np.min([c1, c2]) )

        tab_F[0:2,0] = F1.flatten()
        tab_F[2:4,0] = F2.flatten()
            
            
        # --- Maille bord droit ---
            
        
        f_Ui = eval_f(U[:,n_x - 1])    

        f_Ui_m1 = eval_f(U[:,n_x - 2])
        
        c1 = np.max([ np.abs(lambda1(U[:,n_x - 1])), np.abs(lambda1(U[:,n_x - 2])),
                     np.abs(lambda2(U[:,n_x - 1])), np.abs(lambda2(U[:,n_x - 2])) ])             
        F1 = (f_Ui_m1 + f_Ui)/2 - c1 * (U[:,n_x - 1][:,None] - U[:,n_x - 2][:,None])/2
    
        if list_cond[1] == 0:
                            
            U_dir = 2*list_Dir[:,1] - U[:,n_x - 1]
            f_Ui_p1 = eval_f(U_dir)

            c2 = np.max([ np.abs(lambda1(U_dir)), np.abs(lambda1(U[:,n_x - 1])),
                         np.abs(lambda2(U_dir)), np.abs(lambda2(U[:,n_x - 1])) ])              
            F2 = (f_Ui_p1 + f_Ui)/2 - c2 * (U_dir[:,None] - U[:,n_x - 1][:,None])/2
            
        else :
             
            U_neu = U[:,n_x - 1] + dx*list_Neu[:,1]
            f_Ui_p1 = eval_f(U_neu)
            
            c2 = np.max([ np.abs(lambda1(U_neu)), np.abs(lambda1(U[:,n_x - 1])),
                         np.abs(lambda2(U_neu)), np.abs(lambda2(U[:,n_x - 1])) ])              
            F2 = (f_Ui_p1 + f_Ui)/2  - c2 * (U_neu[:,None] - U[:,n_x - 1][:,None])/2
        
        list_c.append( np.min([c1, c2]) )

        tab_F[0:2, n_x - 1] = F1.flatten()
        tab_F[2:4, n_x - 1] = F2.flatten()
            
            
        # --- Obtention de dt ---
            
        dt = 0.5 * dx / np.max(list_c)


        # --- Calcul du terme source ---
        
        S = np.empty((2,n_x))
        
        for i in range(n_x):
            
            S[0, i] = 0
            
            pos_x = a + (i + 0.5)*dx
            
            h_i = U[0,i]
            
            S[1, i] = g/2  * ( max( 0, h_i + z(pos_x) - max(z(pos_x), z(pos_x + dx)) )**2 - \
                               max( 0, h_i + z(pos_x) - max(z(pos_x), z(pos_x - dx)) )**2 )
            
                
        # --- Màj de la solution ---         

        for i in range(n_x):
           
            Un1[:,i] = U[:,i] - dt/dx * ( tab_F[2:4,i] - tab_F[0:2,i] ) + dt * S[:,i]
        
        U = Un1.copy()

        time += dt
        
        k += 1
        
        if k % step == 0:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.fill_between(list_c_x, 0, z_eval, color='saddlebrown', alpha=0.6)
            ax.plot(list_c_x, U[0, :], color='blue', linewidth=2)
            ax.plot(list_c_x, z_eval, color='black', linewidth=1)
            
            ax.set_ylim(0, y_max*1.2)
            
            ax.set_xlabel("Position x (m)")
            ax.set_ylabel("Hauteur (m)")
            ax.set_title(f"Écoulement 1D - Saint-Venant (t = {time:.3f}s)")
            ax.grid(True, linestyle='--', alpha=0.5)
            
            filename = f"temp_frame_{frame_idx:04d}.png"
            plt.savefig(filename, dpi=100)
            plt.close(fig)
            filenames.append(filename)
            frame_idx += 1
        
        

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(list_c_x, 0, z_eval, color='saddlebrown', alpha=0.6)
    ax.plot(list_c_x, U[0, :], color='blue', linewidth=2)
    ax.plot(list_c_x, z_eval, color='black', linewidth=1)
    
    ax.set_ylim(0, y_max*1.2)
    
    ax.set_xlabel("Position x (m)")
    ax.set_ylabel("Hauteur (m)")
    ax.set_title(f"Écoulement 1D - Saint-Venant (t = {time:.3f}s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    filename = f"temp_frame_{frame_idx:04d}.png"
    plt.savefig(filename, dpi=100)
    plt.close(fig)
    filenames.append(filename)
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
