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



def proccess_rect(h, component = 'vx', name=''):

    in_file_name = f"data/topo/{h}/rect/gnuplot/{name}_{component}*.txt"
    
    data = []
    params_file = f'data/topo/{h}/params.json'
    if not os.path.exists(params_file):
        params_file = 'params.json'
    with open(params_file) as f:
        params = json.load(f)

    # Only the refined hierarchy run uses the hierarchy time step.
    # All non-refined configurations use the regular RECT time step.
    timestep_param = {
        'A': 't_rect_hierarchy',
        'A_no_patch': 't_rect',
        'A_no_tr': 't_rect',
    }
    try:
        dt = params[timestep_param[name]]
    except KeyError as error:
        raise ValueError(f'Unknown RECT configuration: {name!r}') from error
    files = glob.glob(in_file_name)
    for fpath in sorted(files):

        fname = os.path.basename(fpath).replace(".txt", "")
        t = int(fname[-6:])

        with open(fpath) as f:
            vals = [t*dt] + [line.strip() for line in f]

        data.append(vals)


    receiver = os.path.basename(in_file_name).replace('.txt', '')
    df_read = pd.DataFrame(data)
    columns_len = df_read.shape[1]
    columns_names = ['#T']
    dir = pathlib.Path(in_file_name).parent.parent
    if receiver.startswith('A'):
        file_to_write = str(dir) + f'/rect_{name}_{component}.txt'
        columns_names += [f'A{i}' for i in reversed(range(1,columns_len))]
    else:
        file_to_write = str(dir) + f'/rect_{name}_{component}.txt'
        columns_names += [f'B{i}' for i in reversed(range(1,columns_len))]

    df_read.columns = columns_names
    print(file_to_write)
    df_read.to_csv(file_to_write, sep=' ', index=False, float_format="%.6e")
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


def plot_seismogram(h,recevier_set, v_component):

    rect_file = f'data/topo/{h}/rect/rect_{recevier_set}_{v_component}.txt'
    rect_no_patch_file = f'data/topo/{h}/rect/rect_{recevier_set}_no_patch_{v_component}.txt'
    rect_no_tr_file = f'data/topo/{h}/rect/rect_{recevier_set}_no_tr_{v_component}.txt'
    df_rect = pd.read_csv(rect_file, sep="\s+")
    receivers = sorted(df_rect.columns[1:], key=lambda x: int(x[1:]))
    df_no_patch = pd.read_csv(rect_no_patch_file, sep='\s+')
    df_no_tr = pd.read_csv(rect_no_tr_file, sep='\s+')

    ids = defaultdict(int, {name: i+1 for (i, name) in enumerate(receivers)})
    amplitudes = np.concatenate([
        frame[receivers].to_numpy().ravel()
        for frame in (df_rect, df_no_patch, df_no_tr)
    ])
    amplitude = np.quantile(np.abs(amplitudes), 0.995)
    scale = 0.4 / amplitude if amplitude > 0 else 1.0

    fig, ax = plt.subplots(figsize=(15, 8))
    styles = ((df_rect, 'red', 1.5, 'patch'),
              (df_no_patch, 'blue', 1.0, 'no patch'),
              (df_no_tr, 'green', 1.0, 'no time ref'))
    for frame, color, width, label in styles:
        ax.plot([], [], color=color, linewidth=width, label=label)
        time = frame['#T'].to_numpy()
        for name in receivers:
            ax.plot(time, scale * frame[name].to_numpy() + ids[name],
                    linewidth=width, color=color)

    ax.set_xlabel('Time, s')
    ax.set_ylabel('Receiver id')
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)
    ax.set_yticks(list(ids.values()), receivers)
    png_dir = 'png/topo/'
    unique_filename = get_unique_filename(png_dir, f'{h}/' + recevier_set + '_' + v_component + '.png')
    full_path = os.path.join(png_dir, unique_filename)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    fig.tight_layout()
    fig.savefig(full_path)
    print(f"Image saved to: {full_path}")
    plt.close(fig)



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


def plot_err(h_arr_rect: List, receiver_set='A', v_component='vx',
             receiver=None, reference_h=3000):
    """Plot each topo variant against its own fine-grid reference solution."""

    def magic(h):
        rho = 1500
        c = 3000
        return c**2 * rho / h**2 * np.pi
         


    variants = {
        'rect': ('', 'bo-'),
        'rect_no_patch': ('_no_patch', 's-'),
        'rect_no_tr': ('_no_tr', '^-'),
    }

    references = {}
    for name, (suffix, _) in variants.items():
        reference_file = (
            f'data/topo/{reference_h}/rect/'
            f'rect_{receiver_set}{suffix}_{v_component}.txt'
        )
        reference = pd.read_csv(reference_file, sep=r'\s+')
        available = list(reference.columns[1:])
        if receiver is None:
            receiver = available[0]
        if receiver not in available:
            raise ValueError(
                f'{receiver} is not in {reference_file}; available: {available}'
            )
        references[name] = (
            reference['#T'].to_numpy(),
            reference[receiver].to_numpy() * magic(reference_h),
        )

    errors = {name: [] for name in variants}
    relative_errors = {name: [] for name in variants}
    for h in h_arr_rect:
        for name, (suffix, _) in variants.items():
            filename = (
                f'data/topo/{h}/rect/rect_{receiver_set}{suffix}_{v_component}.txt'
            )

            data = pd.read_csv(filename, sep=r'\s+', usecols=['#T', receiver]) 
            time = data['#T'].to_numpy()
            values = data[receiver].to_numpy() * magic(h)
            reference_time, reference_values = references[name]
            inside = (time >= reference_time[0]) & (time <= reference_time[-1])
            time = time[inside]
            values = values[inside]
            expected = np.interp(time, reference_time, reference_values)
            dt = np.mean(np.diff(time))
            error = np.sqrt(dt) * np.linalg.norm(values - expected)
            reference_norm = np.sqrt(dt) * np.linalg.norm(expected)
            errors[name].append(error)
            relative_errors[name].append(
                error / reference_norm if reference_norm > 0 else np.nan
            )

    os.makedirs('png/topo', exist_ok=True)
    fig, (ax, ax_diff) = plt.subplots(
        2, 1,
        figsize=(8, 8),
        sharex=True,
        gridspec_kw={'height_ratios': [2, 1]}
    )

    # Absolute error
    for name, (_, style) in variants.items():
        ax.plot(
            h_arr_rect,
            errors[name],
            style,
            label=name,
            linewidth=2,
            markersize=7
        )

    ax.set_ylabel('L2 error')
    ax.set_yscale('log')
    ax.grid(True, which='both', alpha=0.3)
    ax.legend()

    # Relative L2 error; every variant uses its own h=reference_h solution.
    for name, (_, style) in variants.items():
        ax_diff.plot(
            h_arr_rect,
            100 * np.asarray(relative_errors[name]),
            style,
            linewidth=2,
            markersize=7,
            label=name,
        )

    ax_diff.set_xlabel('h, m')
    ax_diff.set_ylabel('Relative L2 error, %')
    ax_diff.grid(True, alpha=0.3)
    ax_diff.legend()

    fig.tight_layout()
    fig.savefig('png/topo/err.png', dpi=200)
    return relative_errors


def plot_time(h_arr_rect: List):
    """Plot measured execution time for all three topo rect variants."""
    variants = {
        'rect': ('rect_time.txt', 'bo-'),
        'rect_no_patch': ('rect_no_patch_time.txt', 's-'),
        'rect_no_tr': ('rect_no_tr_time.txt', '^-'),
    }
    times = {name: [] for name in variants}
    for h in h_arr_rect:
        for name, (time_file, _) in variants.items():
            with open(f'data/topo/{h}/{time_file}') as f:
                match = re.search(r'real\s+(?:(\d+)m)?([\d.]+)s', f.read())
            if not match:
                raise ValueError(f'cannot parse {name} runtime for h={h}')
            times[name].append(
                60 * int(match.group(1) or 0) + float(match.group(2))
            )

    os.makedirs('png/topo', exist_ok=True)
    fig, ax = plt.subplots()
    for name, (_, style) in variants.items():
        ax.plot(h_arr_rect, times[name], style, label=name, linewidth=2)
    ax.set(xlabel='h, m', ylabel='real time, s', yscale='log')
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    fig.savefig('png/topo/time.png')
    plt.close(fig)
    return times


def plot_data(h):

    base_dir = f'data/topo/{h}/'
    # rect_A_receivers = sorted(glob.glob(base_dir + 'rect/A_vx.txt'))

    # Собрать данные с ресиверов
    proccess_rect(h, 'vx', 'A')
    proccess_rect(h, 'vx', 'A_no_patch')
    proccess_rect(h, 'vx', 'A_no_tr')
    # proccess_rect(file, 'vy')

    rect_A_receivers_vx = glob.glob(base_dir + 'rect/A_vx.txt')
    rect_A_receivers_vz = glob.glob(base_dir + 'rect/A_vz.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/B_vx.txt')
    rect_B_receivers_vx = glob.glob(base_dir + 'rect/A_vz.txt')

    plot_seismogram(h,'A', 'vx')
    # plot_seismogram(h,'A', 'vy')
