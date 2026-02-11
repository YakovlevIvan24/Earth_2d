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
    create_circular_quad_mesh_simple(h_specfem)

    with open("params.json", "r", encoding='utf-8') as f:
        params = json.load(f)

    with open("specfem/DATA/Par_file_template", "r") as pf:
        template = pf.read()
    n_steps = str(params["n_steps_specfem"])
    par_file = template.format(
       n_steps = n_steps,
       t       = str(params["t_specfem"])
    )
    with open("specfem/DATA/Par_file", "w") as f:
        f.write(par_file)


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


def plot_data(h):

    base_dir = f'data/{h}/'
    rect_A_receivers = sorted(glob.glob(base_dir + 'rect/A_vx.txt'))
    # rect_B_receivers = glob.glob(base_dir + 'rect/point_savers/B*.txt')

    # Теперь в data/rect/лежат A_vx.txt и проч.
    for file in rect_A_receivers:    
        proccess_rect(file, 'vx')
        # proccess_rect(file, 'vy')

    #todo
    rect_A_receivers_vx = glob.glob(base_dir + 'rect/A_vx.txt')
    rect_A_receivers_vz = glob.glob(base_dir + 'rect/A_vz.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vx.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/A_vz.txt')


    specfem_A_receivers_vx = glob.glob(base_dir + 'specfem/specfem_A_vx.txt')
    specfem_A_receivers_vz = glob.glob(base_dir + 'specfem/specfem_A_vz.txt')
    specfem_B_receivers_vx = glob.glob(base_dir + 'specfem/specfem_B_vx.txt')
    specfem_B_receivers_vz = glob.glob(base_dir + 'specfem/specfem_B_vz.txt')

    # Process specfem files - columns are already properly named by plot.sh
    for file in specfem_A_receivers_vx + specfem_A_receivers_vz:
        proccess_specfem(file, None)

    # for file in specfem_B_receivers_vx + specfem_B_receivers_vz:
    #     proccess_specfem(file, None)

    plot_seismogram(h,'A', 'vx')
    # plot_seismogram(h,'A', 'vy')



def plot_time(h_arr:List):

    base_rect_file = 'rect_time.txt'
    base_specfem_file = 'specfem_time.txt'
    h_arr = h_arr[:-1]

    specfem_time = []
    rect_time = []

    for h in h_arr:

        base_dir = f'data/{h}/'

        df_rect = read_time_file(base_dir + base_rect_file)
        df_specfem = read_time_file(base_dir + base_specfem_file)
        specfem_time.append(df_specfem.loc[df_specfem['metric'] == 'real', 'total_seconds'].values[0])
        rect_time.append(df_rect.loc[df_rect['metric'] == 'real', 'total_seconds'])

        print(df_rect)
        print(df_specfem)
    
    plt.plot(h_arr,rect_time, 'b', label='rect')
    plt.plot(h_arr,specfem_time,'r', label='specfem')
    plt.legend()
    plt.xticks(h_arr)
    plt.grid(True)
    plt.xlabel('h, m')
    plt.ylabel('real time, s')
    plt.title('График зависимости времени расчета от шага сетки')
    plt.savefig('png/time.png')
    


def plot_err(h_arr:List,receiver_set, v_component,  fortran_file):



    df_rect = pd.DataFrame()
    df_specfem = pd.DataFrame()
    df_err = pd.DataFrame()

    rect_errors = []
    specfem_errors = []
    h_values_plot = []

    for h in h_arr:
        base_dir = f'data/{h}/'

        rect_file = base_dir + f'rect/rect_{receiver_set}_{v_component}.txt'
        specfem_file = base_dir + f'specfem/specfem_{receiver_set}1_{v_component}.txt'
        rho = 1500
        c = 3000
        
        magic_specfem = 41064586571.27474
        magic_fortran = c**2 * rho / h**2 * np.pi

        scale = 1e3

        rect_scale = scale*magic_fortran
        specfem_scale = scale * magic_specfem
        fortran_scale = scale

        df_rect = pd.read_csv(rect_file, sep="\s+")
        receivers = df_rect.columns[1:]

        df_specfem = pd.read_csv(specfem_file, sep='\s+')
        rect_data = df_rect[receiver_set + '1'].values
        specfem_data = df_specfem[receiver_set + '1'].values

        fortran_data = None
        rect_err = np.abs(rect_scale * rect_data - fortran_scale * fortran_data)
        specfem_err = np.abs(specfem_scale * specfem_data - fortran_scale * fortran_data)
        

        rect_errors.append(np.sum(rect_err))
        specfem_errors.append(np.sum(specfem_err))
        h_values_plot.append(h)
    

    df_err = pd.DataFrame({
        'h': h_values_plot,
        'rect_err': rect_errors,
        'specfem_err': specfem_errors
    })
    


    plt.plot(df_err['h'].values, df_err['rect_err'].values,'b', label='rect')
    plt.plot(df_err['h'].values, df_err['specfem_err'].values,'r', label='specfem')
    plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    plt.xlabel('h, m')
    plt.ylabel('L1 norm')
    plt.title(f'Зависимость ошибки от шага сетки \n {receiver_set}_{v_component}')
    plt.legend()
    plt.grid(True)
    plt.savefig('png/err.png')
    
    
    
    # plt.show()
    
    return df_err


def set_params(h):

    with open('params.json', "r", encoding='utf-8') as f:
        params = json.load(f)


    import math
    cfl = params['cfl']
    c = params['c_p']
    T = params["T"]
    params
    n_gll_x = 5
    t_specfem = round(cfl / c * h / (n_gll_x - 1)**2, 7)
    n_steps_specfem = int(T / t_specfem)

    t_rect = round(cfl / c * h, 7)
    n_steps_rect = int(T / t_rect)
    
    params['t_rect'] = t_rect
    params['n_steps_rect'] = n_steps_rect

    params['t_specfem'] = t_specfem
    params['n_steps_specfem'] = n_steps_specfem

    with open('params.json', 'w') as f:
        json.dump(params, f, indent=4)

    shutil.copy('params.json', f'data/{h}')
    





def run_project():

    h_arr = [100,200,300,350,400]

    for h in h_arr:
        
        # folder = f'data/{h}'
        # if os.path.exists(folder):
        #     shutil.rmtree(folder)
        # os.mkdir(f'data/{h}')
        # set_params(h)
        # create_ricker()

        # create_rect(h)
        # run_rect(h)

        # create_specfem(h)
        # run_specfem(h)
        pass
        # plot_data(h)
        
    plot_err(h_arr,'A','vx', 'fortran/Ux_file_an')
    plot_time(h_arr)


run_project()