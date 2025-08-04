# -*- coding: utf-8 -*-
"""
Script for automatic mass determination, parallelising the work on noon-interactive find_orb installed in different WSL ubuntu repo
"""


import multiprocessing
import queue
import MD_library

def task_in_wsl(wsl_name,  folder_linux,subfolder, file_queue):
    while not file_queue.empty():
        try:
            file = file_queue.get(block=False)
            
            
            
            MD_library.CA_detection(file, wsl_name, folder_linux,subfolder)
            
        except queue.Empty:
            pass

if __name__ == "__main__":
 
    num_instances = [0,1,2]  # Number of WSL instances

    # Create a queue to hold the files
    file_queue = multiprocessing.Queue()
    
    # FUNCTION OF PUT FILE IN THE 
    MD_library.queing_files(file_queue)


    # Create a pool of worker processes
    processes = []

    for a,i in enumerate(num_instances):
        wsl_name = "" if i == 0 else ("-d Ubuntu-22.04 " if i == 1 else "-d Ubuntu-20.04 ")
        folder_linux="//wsl.localhost\\Ubuntu\\home\\name\\.find_orb" if i==0 else ("//wsl.localhost\\Ubuntu-22.04\\home\\name2\\.find_orb" if i==1 else 
                                                                                       "//wsl.localhost\\Ubuntu-20.04\\home\\name3\\.find_orb")
        subfolder = "name" if i==0 else ("name2" if i==1 else "name3")
        process = multiprocessing.Process(target=task_in_wsl, args=(wsl_name, folder_linux,subfolder, file_queue))
        process.start()
        processes.append(process)

    # Wait for all processes to finish
    for process in processes:
        process.join()
