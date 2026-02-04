import numpy as np

dt = 0.10e-3
d = np.loadtxt('Uz_file_an')

t = d[:, 0]
u = d[:, 1]

g = np.zeros_like(u)
g[1:-1] = -u[:-2] + u[2:]
g *= 1.0 / (2 * dt)

# третий столбец — нули
z = np.zeros_like(g)

out = np.column_stack((t, g, z))

np.savetxt(
    "Uz_derivative_file.txt",
    out,
    fmt="%12.5E  %12.5E  %12.5E"
)
