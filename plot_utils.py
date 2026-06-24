import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict
import numpy as np
import glob
import os
from typing import Optional,List
import pathlib
import re
import json

def proccess_specfem(file:str, columns_names:Optional[List]):
    
    data = pd.read_csv(file, sep='\s+',header=None)
    if columns_names:
        data.columns = columns_names
    value = file[-6:-4] # todo Переписать

    if value == 'vz':
        value = 'vy'

    dir_name = str(pathlib.Path(file).parent)

    for column in data.columns[1:]:
        df = data[['#T', column]]
        file_to_write = dir_name + '/specfem' + '_' + column + '_' + value + '.txt'
        df.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")




def proccess_rect(file_to_read, col=None):
    receiver = os.path.basename(file_to_read).replace('.txt', '')
    df_read = pd.read_csv(file_to_read, sep='\s+')
    dir = pathlib.Path(file_to_read).parent.parent
    if receiver.startswith('A'):
        file_to_write = str(dir) + f'/rect_A_{col}.txt'
    else:
        file_to_write = str(dir) + f'/rect_B_{col}.txt'


    if not os.path.exists(file_to_write):
        df_write = pd.DataFrame()
        df_write['#T'] = df_read['#T']
        
    else:
        df_write = pd.read_csv(file_to_write, sep='\s+')

    df_write[receiver] = df_read[col]
    df_write.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
    # print(df_read)


def get_unique_filename(directory, filename):
    """Создает уникальное имя файла, добавляя (1), (2) и т.д. при необходимости"""
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    
    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{base} ({counter}){ext}"
        counter += 1
    
    return new_filename


def plot_seismogram(h,recevier_set, v_component, fortran_file=None):

    rect_file = f'data/{h}/rect/rect_{recevier_set}_{v_component}.txt'
    specfem_file = f'data/100/specfem/specfem_{recevier_set}1_{v_component}.txt'
    
    rho = 1500
    c = 3000
    
    magic_specfem = 41064586571.27474
    magic_fortran = c**2 * rho / h**2 * np.pi

    scale = 1e3

    rect_scale = scale*magic_fortran
    specfem_scale = scale * magic_specfem
    fortran_scale = scale
    err_gap = 0.1


    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = df_rect.columns[1:]

    df_specfem = pd.read_csv(specfem_file, sep='\s+')

    df_fortran = None
    if fortran_file:
        df_fortran = load_fortran_data(fortran_file,recevier_set)

    
    err = (rect_scale * df_rect - scale * df_fortran).abs() # todo починить
    

    plt.rcParams.update({
        'font.size': 30,        # базовый размер
        'axes.labelsize': 30,   # подписи осей
        'xtick.labelsize': 30,  # деления по X
        'ytick.labelsize': 30,  # деления по Y
        'legend.fontsize': 30,  # легенда
        'figure.titlesize': 30
    })

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    plt.figure(figsize=(15, 8), dpi=300)
    plt.tight_layout()
    plt.plot([], [], color='red', linewidth=1, label='rect')
    plt.plot([], [], color='blue', linewidth=1, label='specfem')
    plt.plot([], [], color='green', linewidth=1, label='analytical')
    # plt.plot([], [], color='black', linewidth=1, label='err')
    
    for i, name in enumerate(df_rect.columns[1:]):
        plt.plot(df_rect.iloc[:,0].to_numpy(), rect_scale * df_rect[name].to_numpy() + ids[name], linewidth=1, color='red')
        plt.plot(df_specfem.iloc[:,0].to_numpy(), specfem_scale * df_specfem[name].to_numpy() + ids[name], linewidth=1, color='blue')
        
        plt.plot(df_fortran.iloc[:,0].to_numpy(), fortran_scale * df_fortran[recevier_set].to_numpy() + ids[name], linewidth=1, color='green') 
        # plt.plot(df_rect.iloc[:,0].to_numpy(), -err_gap + err[name].to_numpy() + ids[name], linewidth=1, color='black')
        # plt.title(recevier_set + '_' + v_component + f', h = {h}')
    
    plt.xlabel('Time, s')
    plt.ylabel('Amplitude')
    plt.legend(loc='upper right')
    plt.xlim(2,8)
    png_dir = 'png/'
    os.makedirs(png_dir, exist_ok=True)
    
    unique_filename = get_unique_filename(png_dir, f'{h}/' + recevier_set + '_' + v_component + '.png')
    full_path = os.path.join(png_dir, unique_filename)
    
    plt.savefig(full_path)
    print(f"Image saved to: {full_path}")
    
    plt.close()



def read_time_file(filename):

    with open(filename, 'r') as f:
        lines = f.readlines()
    
    time_data = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            

        parts = re.split(r'\s+', line)
        if len(parts) >= 2:
            metric = parts[0]
            time_str = parts[1]
            

            match = re.match(r'(\d+)m(\d+\.?\d*)s', time_str)
            if match:
                minutes = float(match.group(1))
                seconds = float(match.group(2))
                total_seconds = minutes * 60 + seconds
                
                time_data.append({
                    'metric': metric,
                    'time_string': time_str,
                    'minutes': minutes,
                    'seconds': seconds,
                    'total_seconds': total_seconds
                })
    
    df = pd.DataFrame(time_data)
    return df

def interpolate(time:pd.Series, df_ref:pd.DataFrame):
    
    j=0
    result = pd.DataFrame()
    result['#T'] = time
    result["A1"] =  0.0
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


def plot_err(h_arr_rect:List,h_arr_specfem:List,receiver_set, v_component, fortran_file):

    df_rect = pd.DataFrame()
    df_specfem = pd.DataFrame()
    df_err = pd.DataFrame()
    base_rect_file = 'rect_time.txt'
    base_specfem_file = 'specfem_time.txt'

    plt.rcParams.update({
        'font.size': 30,        # базовый размер
        'axes.labelsize': 30,   # подписи осей
        'xtick.labelsize': 30,  # деления по X
        'ytick.labelsize': 30,  # деления по Y
        'legend.fontsize': 30,  # легенда
        'figure.titlesize': 30
    })


    rect_time = []
    specfem_time = []
    rect_errors = []
    specfem_errors = []
    h_values_plot_rect = []
    h_values_plot_specfem = []
    magic_specfem = 41064586571.27474
    
    
    df_fortran = load_fortran_data(fortran_file,receiver_set)

    df_fortran.columns = ['#T', 'A1']

    specfem_scale = magic_specfem
    for h in h_arr_rect:

        rho = 1500
        c = 3000
        
        magic_specfem = 41064586571.27474
        magic_fortran = c**2 * rho / h**2 * np.pi

        scale = 1e3

        rect_scale = scale*magic_fortran
        specfem_scale = scale * magic_specfem
        fortran_scale = scale


        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        rect_dt = params['t_rect']

        rect_file = base_dir + f'rect/rect_{receiver_set}_{v_component}.txt'


        

        df_ref = df_fortran * fortran_scale
        df_rect = pd.read_csv(rect_file, sep="\s+")[['#T', 'A1']] * rect_scale  

        # q1 = df_rect['#T'].quantile(0.25)
        # q2 = df_rect['#T'].quantile(0.75)
        # df_rect = df_rect[(df_rect['#T'] > q1) & (df_rect['#T'] < q2)]

        df_ref_to_rect = interpolate(df_rect['#T'], df_ref)
        rect_err = np.linalg.norm(rect_dt * (df_rect['A1'].values - df_ref_to_rect['A1'].values))
        # rect_err = np.sqrt(rect_dt * np.sum((df_rect['A1'].values - df_ref_to_rect['A1'].values)**2))


        df_rect = read_time_file(base_dir + base_rect_file)
        rect_time.append(df_rect.loc[df_rect['metric'] == 'real', 'total_seconds'])
        rect_errors.append(rect_err)
        h_values_plot_rect.append(h)

    for h in h_arr_specfem:


        rho = 1500
        c = 3000
        
        magic_specfem = 41064586571.27474
        magic_fortran = c**2 * rho / h**2 * np.pi

        scale = 1e3

        rect_scale = scale*magic_fortran
        specfem_scale = scale * magic_specfem
        fortran_scale = scale


        base_dir = f'data/{h}/'
        with open(base_dir + 'params.json') as f:
            params = json.load(f)
        
        specfem_dt = params['t_specfem']
        specfem_file = base_dir + f'specfem/specfem_{receiver_set}1_{v_component}.txt'

        df_ref = df_fortran * fortran_scale
        df_specfem = pd.read_csv(specfem_file, sep='\s+')[['#T', 'A1']] * specfem_scale

        # q1 = df_specfem['#T'].quantile(0.25)
        # q2 = df_specfem['#T'].quantile(0.75)
        # df_specfem = df_specfem[(df_specfem['#T'] > q1) & (df_specfem['#T'] < q2)]

        
        df_ref_to_specfem = interpolate(df_specfem['#T'], df_ref)
        specfem_err = np.linalg.norm(specfem_dt * (df_specfem['A1'].values - df_ref_to_specfem['A1'].values))
        # specfem_err = np.sqrt(specfem_dt * np.sum((df_specfem['A1'].values - df_ref_to_specfem['A1'].values)**2))
        
        df_specfem = read_time_file(base_dir + base_specfem_file)
        specfem_time.append(df_specfem.loc[df_specfem['metric'] == 'real', 'total_seconds'].values[0])
        
        specfem_errors.append(specfem_err)
        h_values_plot_specfem.append(h)
    
    df_err_rect = pd.DataFrame({
        'h_rect': h_values_plot_rect,
        'rect_err': rect_errors,
        'rect_time':rect_time
    })

    df_err_specfem = pd.DataFrame({
        'h_specfem': h_values_plot_specfem,
        'specfem_err': specfem_errors,
        'specfem_time':specfem_time
    })
    

    

    plt.figure(dpi=300)
    
    current_yticks = list(plt.yticks()[0])
    new_yticks = sorted(set(current_yticks + list(df_err_specfem['specfem_err'].values)))
    
    # plt.yticks(new_yticks)
    plt.plot(df_err_rect['h_rect'].values, df_err_rect['rect_err'].values,'b', label='rect')
    plt.plot(df_err_specfem['h_specfem'].values, df_err_specfem['specfem_err'].values,'r', label='specfem')
    plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    plt.xlabel('h, m')
    plt.ylabel('L2 norm')
    # plt.xticks(list(df_err_rect['h_rect']) + list(df_err_specfem['h_specfem']))
    # plt.xscale('log')
    # plt.yscale('log')
    # plt.title(f'Зависимость ошибки от шага сетки \n {receiver_set}_{v_component}')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()     # добавить
    plt.savefig('png/err.png')
    

    plt.show()
    plt.close()


    plt.plot(df_err_rect['rect_time'].values, df_err_rect['rect_err'].values,'b', label='rect')
    plt.plot(df_err_specfem['specfem_time'].values, df_err_specfem['specfem_err'].values,'r', label='specfem')
    plt.ticklabel_format(axis='y', style='sci', scilimits=(0,0))
    plt.xlabel('time, c')
    plt.ylabel('L2 norm')
    # plt.xticks(list(df_err_rect['h_rect']) + list(df_err_specfem['h_specfem']))
    # plt.xscale('log')
    # plt.yscale('log')
    # plt.title(f'Зависимость ошибки от времени Расчета \n {receiver_set}_{v_component}')
    # plt.yscale('log')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()     # добавить
    plt.savefig('png/err(t).png')
    plt.close()



def plot_time(h_arr_rect:List, h_arr_specfem:List):

    base_rect_file = 'rect_time.txt'
    base_specfem_file = 'specfem_time.txt'

    specfem_time = []
    rect_time = []

    plt.rcParams.update({
        'font.size': 30,        # базовый размер
        'axes.labelsize': 30,   # подписи осей
        'xtick.labelsize': 30,  # деления по X
        'ytick.labelsize': 30,  # деления по Y
        'legend.fontsize': 30,  # легенда
        'figure.titlesize': 30
    })

    for h in h_arr_rect:

        base_dir = f'data/{h}/'

        df_rect = read_time_file(base_dir + base_rect_file)
        rect_time.append(df_rect.loc[df_rect['metric'] == 'real', 'total_seconds'])




    for h in h_arr_specfem:

        base_dir = f'data/{h}/'

        df_specfem = read_time_file(base_dir + base_specfem_file)
        specfem_time.append(df_specfem.loc[df_specfem['metric'] == 'real', 'total_seconds'].values[0])

    plt.figure(dpi=300)
    plt.plot(h_arr_rect,rect_time, 'b', label='rect')
    plt.plot(h_arr_specfem,specfem_time,'r', label='specfem')
    plt.legend()
    # plt.xticks(h_arr_)
    plt.grid(True)
    plt.yscale('log')
    plt.xlabel('h, m')
    plt.ylabel('real time, s')
    plt.tight_layout()     # добавить
    # plt.title('График зависимости времени расчета от шага сетки')
    plt.savefig('png/time.png')
    

def load_fortran_data(fortran_file,receiver) -> pd.DataFrame:

    dt = 0.005
    d = np.loadtxt(fortran_file)
    t = d[:, 0]
    
    d_a = d[:, 1]
    d_b = d[:, 2]
    

    g_a = np.copy(d_a)
    g_a[1:-1] = -d_a[0:-2] + d_a[2:]
    g_a *= 1.0 / 2 / dt
    
    g_b = np.copy(d_b)
    g_b[1:-1] = -d_b[0:-2] + d_b[2:]
    g_b *= 1.0 / 2 / dt

    # Todo переписать это
    if receiver == 'A':
        return pd.DataFrame({'#T': t, 'A': -g_a})
    if receiver == 'B':
        return pd.DataFrame({'#T': t, 'B': -g_b})


def plot_data(h):

    base_dir = f'data/{h}/'
    rect_A_receivers = glob.glob(base_dir + 'rect/point_savers/A*.txt')
    rect_B_receivers = glob.glob(base_dir + 'rect/point_savers/B*.txt')

    # Теперь в data/rect/лежат A_vx.txt и проч.
    for file in rect_A_receivers + rect_B_receivers:    
        proccess_rect(file, 'vx')
        proccess_rect(file, 'vy')

    #todo
    rect_A_receivers_vx = glob.glob(base_dir + 'rect/A_vx.txt')
    rect_A_receivers_vz = glob.glob(base_dir + 'rect/A_vz.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vx.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vz.txt')


    specfem_A_receivers_vx = glob.glob(base_dir + 'specfem/specfem_A_vx.txt')
    specfem_A_receivers_vz = glob.glob(base_dir + 'specfem/specfem_A_vz.txt')
    specfem_B_receivers_vx = glob.glob(base_dir + 'specfem/specfem_B_vx.txt')
    specfem_B_receivers_vz = glob.glob(base_dir + 'specfem/specfem_B_vz.txt')

    for file in specfem_A_receivers_vx + specfem_A_receivers_vz:
        proccess_specfem(file, ['#T', 'A1'])

    for file in specfem_B_receivers_vx + specfem_B_receivers_vz:
        proccess_specfem(file, ['#T', 'B1'])





    plot_seismogram(h,'B', 'vx', fortran_file='fortran/Ux_file_an')
    plot_seismogram(h,'B', 'vy', fortran_file='fortran/Uz_file_an')
    plot_seismogram(h,'A', 'vx',fortran_file='fortran/Ux_file_an')
    plot_seismogram(h,'A', 'vy', fortran_file='fortran/Uz_file_an')
