# -*- coding: utf-8 -*-
"""
Auxiliary support functions for automatic MD --> MD_library
"""

import math
from scipy.spatial.distance import cdist
import numpy as np
import rocks
import os
import shutil
import fileinput
import threading
import msvcrt  # Import the msvcrt module for Windows


folder_output="Results/"
file_no_enc = folder_output + "no_encounter.txt"
file_one_enc = folder_output + "single_encounter.txt"
file_multi_enc = folder_output + "multi_encounters.txt"
file_CPV =  folder_output + "CPV_enc.txt"
file_outlier =  folder_output + "outliers.txt"
file_no_CA_possible = folder_output + "file_no_CA_possible.txt"






useless_asteroids = [1,2,4] #list of asteriods we want to arbitrarly exclude (if any)  because the masses are already well assessed

#Rotationa matrix
def L1(x):
    return np.matrix([[1, 0, 0] ,[0, math.cos(x) ,math.sin(x)] ,[ 0 ,-math.sin(x), math.cos(x)]])

def L2(x):
    return np.matrix([[math.cos(x), 0, -math.sin(x)] ,[0, 1, 0] ,[ math.sin(x), 0 ,math.cos(x)]])

def L3(x):
    return np.matrix([[math.cos(x), math.sin(x), 0] ,[-math.sin(x) ,math.cos(x), 0] ,[0, 0 ,1]])


def orbital_3D_positions(el):
    
    #orb els vector in the form of [a,e,i,Om,om] (el[i])
       nu = np.linspace(0,2*math.pi,3600)   
    
    
       p=el[0]*(1-el[1]**2)
       r=p/(1+el[1]*np.cos(nu))
       x=r*np.cos(nu);
       y=r*np.sin(nu);
       z = np.zeros(len(x))
       r_pqw=np.column_stack((x, y, z))
       r_IJK=((L3(el[4])*L1(el[2])*L3(el[3])).T @  r_pqw.T).T  #3 rows 3600 columns
       
       return r_IJK
    
    
def MOID(pos_perturbed,el_orb_perturbing):
    
       
    
       
       pos_perturbing = orbital_3D_positions(el_orb_perturbing)
       
       
       distances = cdist(pos_perturbed, pos_perturbing, metric='euclidean')

        
       min_distance = np.min(distances)

      
       
       return min_distance
   
def R_test(x,y,forma):
    
    # Perform quadratic interpolation
    coefficients = np.polyfit(x, y, forma)  # Fit quadratic polynomial
    quadratic_func = np.poly1d(coefficients)  # Create quadratic function
    
    if min(quadratic_func(x)) == quadratic_func(x[0]) or min(quadratic_func(x)) == quadratic_func(x[-1]) or min(quadratic_func(x)) < 0:
           return 0
    
    
    # Calculate predicted values
    y_predicted = quadratic_func(x)
    
    # Calculate sum of squares of residuals
    SS_res = np.sum((y - y_predicted)**2)
    
    # Calculate total sum of squares
    SS_total = np.sum((y - np.mean(y))**2)
    
    # Calculate R-squared
    R_squared = 1 - (SS_res / SS_total)
    
    
    #Plot in case you need a verification
    # plt.figure()
    # plt.scatter(x, y, label="Data points")
    # plt.plot(x, y_predicted, label="Quadratic curve")
    # plt.legend()
    # plt.show()
    
    return R_squared    


def check_mass_det_available(mass_ast):
            asteroid_0 = rocks.Rock(mass_ast, datacloud='masses')
       
            counter = 0
    
            for i, obs in asteroid_0.masses.iterrows():  # datacloud catalogues are pandas DataFrames
              # mean_error = (obs.err_mass_up + abs(obs.err_mass_down)) / 2
               # print(f"[{'X' if obs.preferred else ' '}] {obs.mass/m_sun} +- {mean_error/m_sun} [{obs.shortbib}, Method: {obs.method}]")
               if obs.method == "DEFLECT":
                   counter +=1
            
            return counter
    


   
        
def filter_pert_asteroids(pert_ast,filter_active):
    
    pert_ast = int(pert_ast)
    
    accept = 1
    
    if filter_active:
        if pert_ast in useless_asteroids or check_mass_det_available(pert_ast) > 4:
            accept = 0
        
   
    
    return accept

def RH(ast_number,a,folder_linux):  #compute the hill's radius given the perturbing asteroid number
    
    mass = read_mass(int(ast_number),folder_linux)
            
    RH = (mass/3)**(1/3)*a
    return  RH

########################################################## FILES MANIPULATION #############################################

        
def read_mass(asteroid_number,folder_linux):
    """
    It must be passed a int!
    """
    
    
    with open(folder_linux + '/mu1_original.txt') as file:
        
        lines = file.readlines()

    mass_value = None

# Iterate through the lines to find the specified asteroid number
    for i, line in enumerate(lines):
        if i > 7:
            parts = line.split()
            current_number = int(parts[0])
            if current_number == asteroid_number:
            
                mass_value =  parts[1]
                break
        
        
    if mass_value is not None:
                    
           return float(mass_value)
    # else:  
    #        raise ValueError(f"Mass value for asteroid {asteroid_number} not found in the file.")                   
    

def modify_mass_file_mu1(asteroid_number, new_mass,folder_linux):
    
    
    os.remove(folder_linux + '/mu1.txt')
    shutil.copyfile(folder_linux + '/mu1_original.txt', folder_linux + '/mu1.txt')
    
    
    
    with open(folder_linux + '/mu1.txt','r') as file:
    
    
        lines = file.readlines()

    # Find the line containing the desired asteroid number
    for i, line in enumerate(lines):
        if i > 7:
            parts = line.split()
            current_number = int(parts[0])
            if current_number == asteroid_number:
                # Update the mass value in the line
                old_mass = parts[1]
                parts[1] = f'{new_mass: .3e}'  # Modify the mass value
                line = line.replace(old_mass, parts[1])  # Update the line with modified mass value
                lines[i] = line  # Replace the line in the lines list
                break  # Stop searching further
    
    # Write the modified lines back to the file
    with open(folder_linux + '/mu1.txt' ,'w') as file:
        file.writelines(lines)
        
        
        
def save_file_data(minimum_x,perturber_numb,asteroid_name,mass0,i,DRMS):
    
    path_saving = f"Results/{perturber_numb}"
    directory_creation_lock = threading.Lock()
    with directory_creation_lock:
        if not os.path.exists(path_saving):
                    os.makedirs(path_saving)
                  
    file_saving_masses = os.path.join(path_saving, f"{perturber_numb}_masses.txt")           
                
                
    if os.path.exists(file_saving_masses):
                mode = "a"  # Append mode if file exists
    else:
                mode = "w"  # Write mode if file doesn't exist
            
    # Format the header and data
    header = "{:<13s}{:<30s}{:<15s}{:<15s}{:<15s}{:<15s}\n".format(
        "Perturbing", "Perturbed", "New mass", "Old mass","Iterations","$\Delta(RMS)$"
    )
    data = "{:<13d}{:<30s}{:<15.4e}{:<15.4e}{:<15d}{:<15.4f}\n".format(
        perturber_numb, asteroid_name, minimum_x, mass0, i, DRMS
    )
    
    # Write the header and data to the file
    # with open( file_saving_masses, mode) as file:
    #     fcntl.flock(file, fcntl.LOCK_EX)  # Lock the file for exclusive access
    if mode == "w":
            # file.write(header)  # Write header only if file is created for the first time
            write_to_file(file_saving_masses,header,mode)
    # file.write(data)
    write_to_file(file_saving_masses,data,'a')
    # fcntl.flock(file, fcntl.LOCK_UN)  # Release the lock when done
    
def modify_generic_environ(environ_modified,environ_original,pert_ast,folder_linux):
    
    
    
    os.remove(folder_linux + environ_modified)
    shutil.copyfile(folder_linux + environ_original, folder_linux +environ_modified )
    
    with fileinput.FileInput(folder_linux + environ_modified , inplace=True) as file:
        
        for i,line in enumerate(file):
            
            if i == 173:
                line = line[:19] + pert_ast +"\n"
            print(line, end='') 
    
    # file.close()
    
def save_encounter_data(perturbing_asteroids_per_asteroid,file_no_enc,file_one_enc,file_multi_enc,ast_name,DRMS_vec):
    
    
    if len(perturbing_asteroids_per_asteroid) == 0:
        
         
            write_to_file(file_no_enc, ast_name + "\n", mode='a')
  
                
    elif len(perturbing_asteroids_per_asteroid) == 1:
       
         write_to_file(file_one_enc, "{:<30} {:>10} {:<15.4f}\n".format(ast_name ,perturbing_asteroids_per_asteroid[0], DRMS_vec[0]), mode='a')
        
             
    else:
   
        
        data = f"{ast_name:<30} {' '.join([f'{num:>5}' for num in perturbing_asteroids_per_asteroid])}\n"
        
        # Append data to the file using the write_to_file function
        write_to_file(file_multi_enc, data, mode='a')
    
    
    
def create_file(filename):
    # Create a lock to synchronize file creation
    file_creation_lock = threading.Lock()

    with file_creation_lock:
        if not os.path.exists(filename):
            with open(filename, 'w') as f:
                f.close()
    
    
def write_to_file(filename, data, mode='a'):
    
        # Use msvcrt.locking for file locking on Windows
        try:
            file_mode = os.O_WRONLY | os.O_CREAT
            if mode == 'w':
                file_mode |= os.O_TRUNC  # Truncate the file if 'w' mode is used
            fd = os.open(filename, file_mode)
            msvcrt.locking(fd, msvcrt.LK_LOCK, os.path.getsize(filename))
            with open(fd, 'a') as f:
                f.write(data)
        finally:
            try:
                msvcrt.locking(fd, msvcrt.LK_UNLCK, os.path.getsize(filename))  # Release the lock
            except Exception:
                pass
            try:
                os.close(fd)  # Close the file descriptor
            except Exception:
                pass
   
    
def modify_rwo(Ast_fileName):
    
    Ast_fileName = Ast_fileName.replace("/mnt/c", "C:")
   
    
    file_line_number = 0
    
    
    with fileinput.FileInput(Ast_fileName , inplace=True) as file:
        
        for i,line in enumerate(file):
            
            if i > 6:
                if len(line)>190:
                    file_line_number+=1
               
                    if int(line[194])==0:
                        line=line[:194]+'1'+line[195:]
                    if int(line[196])==0:
                          line=line[:196]+'1'+line[197:]
            print(line, end='') 
    

        
    return file_line_number
            
    