import numpy as np
import json

def create_ricker():
    with open('params.json', 'r') as f:
        params = json.load(f)


    N = params['n_steps']
    dt = params['t']
    t_max = params['T']
    f0 = params['f0']
    delay = params['delay']

    t = np.linspace(0, t_max, N+1)

    ricker = (1 - 2*(np.pi*f0*(t - delay))**2) * np.exp(-(np.pi*f0*(t - delay))**2)
    np.savetxt("ricker.txt", np.column_stack((t, ricker)), fmt="%.6f")

    print("Файл ricker.txt создан в формате: t value")