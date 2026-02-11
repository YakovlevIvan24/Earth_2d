import numpy as np
import json
import math

def create_ricker():
    with open('params.json', 'r') as f:
        params = json.load(f)


    N_rect = params['n_steps_rect']
    N_specfem = params['n_steps_specfem']
    dt_specfem = params['t_specfem']
    dt_rect = params['t_specfem']
    t_max = params['T']
    f0 = params['f0']
    delay = params['delay']

    # Generate N+1 points to include both t=0 and t=T
    t_rect = np.linspace(0, t_max, N_rect + 1, endpoint=True)
    t_specfem = np.linspace(0, t_max, N_specfem + 1, endpoint=True)

    ricker_specfem = (1 - 2*(np.pi*f0*(t_specfem - delay))**2) * np.exp(-(np.pi*f0*(t_specfem - delay))**2)
    ricker_rect = (1 - 2*(np.pi*f0*(t_rect - delay))**2) * np.exp(-(np.pi*f0*(t_rect - delay))**2)
    np.savetxt("ricker_specfem.txt", np.column_stack((t_specfem, ricker_specfem)), fmt="%.6f")
    np.savetxt("ricker_rect.txt", np.column_stack((t_rect, ricker_rect)), fmt="%.6f")

    print("Файл ricker.txt создан в формате: t value")