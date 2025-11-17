# mass-determination

Code in windows-python that allows to perform automatic asteroid mass determination with the deflection method using non-interactive Find\_orb ([https://github.com/Bill-Gray/find\_orb](https://github.com/Bill-Gray/find_orb))



The script automatic\_MD.py relies on the libraries MD\_library.py and MD\_auxiliary.py to call the non-interactive fo properly installed on wsl to perform the residual analysis and the mass determination (MD).



The structure of the script is at a script in windows-python calls a software installed on linux-wsl. More wsl instances allow for he parallelization of the process.



The structure of the folders and auxiliary files on wsl is important.



In wsl, the folder structure of .find\_orb is to contain the necessary files to make the non-interactive fo function (also the output files will be saved and accessed from here). The environ files are saved in the "environ" folder. Also, other than mu.txt and mu1.txt necessary for the perturbations in find\_orb,  mu\_original.txt and mu1\_original.txt are also necessary.





&nbsp;   





