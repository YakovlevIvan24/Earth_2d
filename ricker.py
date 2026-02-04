import numpy as np

# параметры импульса
f0 = 0.96          # несущая частота, Гц
delay = 2        # задержка, с
N = 10000
dt = 0.002         # шаг по времени, с (1 мс)
t_max = N*dt        # общая длительность сигнала, с
delay += dt/2
# временной вектор - используем linspace для точности без ошибок округления!
t = np.linspace(0, t_max, N+1)

# импульс Рикера
ricker = (1 - 2*(np.pi*f0*(t - delay))**2) * np.exp(-(np.pi*f0*(t - delay))**2)

# сохраняем без заголовка, формат: t value
np.savetxt("ricker.txt", np.column_stack((t, ricker)), fmt="%.6f")

print("Файл ricker.txt создан в формате: t value")