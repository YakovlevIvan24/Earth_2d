import subprocess
import os
import shutil
import glob
import math
from plot_utils import *
import matplotlib.pyplot as plt
import json
from ricker import create_ricker




def create_rect(h):
    

    with open("params.json", "r", encoding='utf-8') as f:
        params = json.load(f)
        params['h_R'] = h


    with open("params.json", 'w') as f:
        json.dump(params,f,indent=4)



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

    t_rect_hierarchy = t_rect / 2
    n_steps_rect_hierarchy = math.ceil(T / t_rect_hierarchy)

    
    params['t_rect'] = t_rect
    params['n_steps_rect'] = n_steps_rect + 1

    params['t_rect_hierarchy'] = t_rect_hierarchy
    params['n_steps_rect_hierarchy'] = n_steps_rect_hierarchy + 1


    params['t_specfem'] = t_specfem
    params['n_steps_specfem'] = n_steps_specfem + 1

    with open('params.json', 'w') as f:
        json.dump(params, f, indent=4)

        





def run_project():

    h_arr = [10000]

    for h in h_arr:

        create_rect(h)
        set_params(h)
        create_ricker()


        run_rect(h)
         
        # run_dir = f'data/topo/{h}'
        # os.makedirs(run_dir, exist_ok=True)
        # shutil.copy('params.json', f'{run_dir}/params.json')
        plot_data(h)


    plot_err([10000,6000,5000,4000])
    plot_time([ 10000,6000,5000,4000])



run_project()
