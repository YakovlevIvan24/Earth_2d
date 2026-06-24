import subprocess
import os
import shutil
import glob
import math
from plot_utils import *
import matplotlib.pyplot as plt
from specfem.create_mesh import create_circular_quad_mesh_simple
import json
from ricker import create_ricker

def create_specfem(h):
    
    n_gll_x = 5
    # dt <= cfl / c_p  * h_eff
    # h_eff = h / (n_gll_x - 1)**2
    
    # h_specfem = h * (n_gll_x - 1)**1
    h_specfem = h
    L = 40000
    n_elements = int(L/h)
    with open("params.json", "r", encoding='utf-8') as f:
        params = json.load(f)

    with open("specfem/DATA/Par_file_template", "r") as pf:
        template = pf.read()
    n_steps = str(params["n_steps_specfem"])
    par_file = template.format(
       n_steps = n_steps,
       t       = str(params["t_specfem"]),
       n_elements                         = f"{n_elements}",
    )
    with open("specfem/DATA/Par_file", "w") as f:
        f.write(par_file)


    with open("specfem/DATA/interfaces_template.dat") as f:
        template = f.read()
    new_conf = template.format(
        n_elements                         = f"{n_elements}",
    )
    with open("specfem/DATA/interfaces.dat", 'w') as f:
        f.write(new_conf)


def create_rect(h):
    

    with open("params.json", "r", encoding='utf-8') as f:
        params = json.load(f)
        params['h_R'] = h


    with open("params.json", 'w') as f:
        json.dump(params,f,indent=4)


    top = 20000
    origin = -20000 
    L = top - origin
    n = int(L / h + 1)

    source_x_pos = 0
    source_z_pos = 15000
       
    source_x = (source_x_pos - origin) // h
    source_y = (source_z_pos - origin) // h

    template = ""
    with open("rect/earth_template.conf") as f:
        template = f.read()

    new_conf = template.format(
        dt                        = params['t_rect'],
        rect_steps                = params['n_steps_rect'],
        h                         = f"{h}",
        n                         = f"{n}",
        source_x                  = f"{source_x}",
        source_y                  = f"{source_y}"
        
    )
    print(f'rect number of points = {n}')
    print(f's_x = {source_x}')
    print(f's_y = {source_y}')
    with open("rect/earth.conf", 'w') as f:
        f.write(new_conf)



def run_rect(h):

    try:
        subprocess.run(
            ["bash", "rect/run.sh", f"{h}"],
            check=True
        )
    except subprocess.CalledProcessError as e:
        print("Exit code:", e.returncode)



def run_specfem(h):

    try:
        subprocess.run(
        ["bash", "specfem/run.sh", f"{h}"],
        check=True
        )
    except subprocess.CalledProcessError as e:
        print('Exit code:', e.returncode)



def set_params(h):
    '''
    Функция задает params.json для текущего расчета
    Код написан так как он написан, потому что это дает возможность лучше смотреть на ошибку для решений на h, h/2, h/4,
    хотя моменты времени все равно немного не совпадают
    
    :param h:  Размер сетки
    '''

    with open('params.json', "r", encoding='utf-8') as f:
        params = json.load(f)


    import math
    cfl = params['cfl']
    c = params['c_p']
    T = params["T"]
    params
    n_gll_x = 5
    t_specfem = cfl / c * h / (n_gll_x - 1)**2
    n_steps_specfem = math.ceil(T / t_specfem)
    t_specfem = T / n_steps_specfem

    t_rect = cfl / c * h
    n_steps_rect = math.ceil(T / t_rect)
    t_rect = T / n_steps_rect
    
    params['t_rect'] = t_rect
    params['n_steps_rect'] = n_steps_rect + 1

    params['t_specfem'] = t_specfem
    params['n_steps_specfem'] = n_steps_specfem + 1

    with open('params.json', 'w') as f:
        json.dump(params, f, indent=4)

    shutil.copy('params.json', f'data/{h}')
    




# 300,350,600
def run_project():

    h_arr = [10]

    for h in h_arr:
        
        set_params(h)
        create_ricker()

        # create_rect(h)
        # run_rect(h)
        
        # create_specfem(h)
        # run_specfem(h)

        # plot_data(h)
        
    h_arr = [150,200,300,350,400,500,600]

    for h in h_arr:
        
        set_params(h)
        create_ricker()

        # create_rect(h)
        # run_rect(h)
        
        # create_specfem(h)
        # run_specfem(h)

        # plot_data(h)

    h_arr_rect = [10,25,50,100,200]
    h_arr_specfem = [150,200,300,350,400,500,600]
    plot_err(h_arr_rect, h_arr_specfem,'A','vx', 'fortran/Ux_file_an')
    plot_time(h_arr_rect, h_arr_specfem)

run_project()