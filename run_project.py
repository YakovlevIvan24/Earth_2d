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
    # for file in specfem_A_receivers_vx + specfem_A_receivers_vz:
    #     proccess_specfem(file, None)

    # for file in specfem_B_receivers_vx + specfem_B_receivers_vz:
    #     proccess_specfem(file, None)

    # plot_seismogram(h,'A', 'vx')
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
    

def interpolate(time:pd.Series, df_ref:pd.DataFrame):
    
    j=0
    result = pd.DataFrame()
    result['#T'] = time
    result["A5"] =  0.0
    for i in range(len(time)):
        t = time.iloc[i]
        while j < len(df_ref['#T']) - 1 and df_ref.iloc[j,0] < t:
            j+=1
        if j == len(df_ref['#T']) - 1:
            result.iloc[i,1] = df_ref.iloc[-1,1]
            continue
        if j == 0:
            result.iloc[i,1] = df_ref.iloc[0,1]
            continue
        else:
            next_t, prev_t = df_ref.iloc[j,0], df_ref.iloc[j-1,0]
            next_v, prev_v = df_ref.iloc[j,1], df_ref.iloc[j-1,1]
        
        if not np.isclose(next_t, prev_t, atol=1e-8):
            result.iloc[i,1] = prev_v + (t - prev_t) * (next_v - prev_v) / (next_t - prev_t)



    return result

def plot_err(h_arr_rect:List,h_arr_specfem:List,receiver_set, v_component):

    df_rect = pd.DataFrame()
    df_specfem = pd.DataFrame()
    df_err = pd.DataFrame()

    


    rect_errors = []
    specfem_errors = []
    h_values_plot_rect = []
    h_values_plot_specfem = []
    magic_specfem = 41064586571.27474

    specfem_scale = magic_specfem
    for h in h_arr_rect:

        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        rect_dt = params['t_rect']

        rect_file = base_dir + f'rect/rect_{receiver_set}_{v_component}.txt'


        

        df_ref = pd.read_csv(f'specfem/reference_{receiver_set}_{v_component}.txt', sep="\s+")[['#T', 'A5']]
        df_rect = pd.read_csv(rect_file, sep="\s+")[['#T', 'A5']]        

        # q1 = df_rect['#T'].quantile(0.25)
        # q2 = df_rect['#T'].quantile(0.75)
        # df_rect = df_rect[(df_rect['#T'] > q1) & (df_rect['#T'] < q2)]

        df_ref_to_rect = interpolate(df_rect['#T'], df_ref)
        rect_err = np.linalg.norm(rect_dt * (df_rect['A5'].values - df_ref_to_rect['A5'].values))
        # rect_err = np.sqrt(rect_dt * np.sum((df_rect['A5'].values - df_ref_to_rect['A5'].values)**2))


        rect_errors.append(rect_err)
        h_values_plot_rect.append(h)

    for h in h_arr_specfem:
        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        specfem_dt = params['t_specfem']
        specfem_file = base_dir + f'specfem/specfem_{receiver_set}_{v_component}.txt'

        df_ref = pd.read_csv(f'specfem/reference_{receiver_set}_{v_component}.txt', sep="\s+")[['#T', 'A5']]
        df_specfem = pd.read_csv(specfem_file, sep='\s+')[['#T', 'A5']]

        # q1 = df_specfem['#T'].quantile(0.25)
        # q2 = df_specfem['#T'].quantile(0.75)
        # df_specfem = df_specfem[(df_specfem['#T'] > q1) & (df_specfem['#T'] < q2)]

        
        df_ref_to_specfem = interpolate(df_specfem['#T'], df_ref)
        specfem_err = np.linalg.norm(specfem_dt * (df_specfem['A5'].values - df_ref_to_specfem['A5'].values))
        # specfem_err = np.sqrt(specfem_dt * np.sum((df_specfem['A5'].values - df_ref_to_specfem['A5'].values)**2))

        specfem_errors.append(specfem_err)
        h_values_plot_specfem.append(h)
    
    df_err_rect = pd.DataFrame({
        'h_rect': h_values_plot_rect,
        'rect_err': rect_errors,
    })

    df_err_specfem = pd.DataFrame({
        'h_specfem': h_values_plot_specfem,
        'specfem_err': specfem_errors
    })
    


    plt.plot(df_err_rect['h_rect'].values, df_err_rect['rect_err'].values,'b', label='rect')
    plt.plot(df_err_specfem['h_specfem'].values, df_err_specfem['specfem_err'].values,'r', label='specfem')
    plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    plt.xlabel('h, m')
    plt.ylabel('L2 norm')
    # plt.xscale('log')
    # plt.yscale('log')
    plt.title(f'Зависимость ошибки от шага сетки \n {receiver_set}_{v_component}')
    plt.legend()
    plt.grid(True)
    plt.savefig('png/err.png')
    
    
    
    plt.show()
    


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
    





def run_project():

    h_arr = [600]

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

        # plot_data(h)
        pass

    h_arr_rect = [10,25,50,100,200,300,350,400]
    h_arr_specfem = [200,300,350,400,500,600,1000,2000]
    plot_err(h_arr_rect, h_arr_specfem,'A','vx')
    # plot_time(h_arr)


run_project()