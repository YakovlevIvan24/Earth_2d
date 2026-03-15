
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import rasterio

# file_info = 'megr90n000cb.lbl'
file_data = 'megr90n000eb.img'

data_shape = (2880,5760)
offset = 3396000

sector_deg = 0.25
sector_rad = sector_deg / 180 * np.pi

# центр сектора — например, theta = 0
theta_center = 0


data = np.fromfile(file_data, dtype='>i2').reshape(data_shape).astype(float)
data += offset
print(data)
dtheta = 0.25 / 180 * np.pi
r = np.concatenate([data[:,0], data[::-1,5760//2]])
theta = np.linspace(-np.pi/2, 3*np.pi/2, len(r))
def create_layer(r, theta):

    x = r * np.cos(theta)
    y = r * np.sin(theta)
    points = np.column_stack([x, y])
    step = 10000
    # deriv = np.zeros_like(heights)
    n = x.shape[0]
    new_points = np.zeros_like(points)
    for i in range(1,n-1):
        left_l = points[i] - points[i-1]
        right_l = points[i+1] - points[i] 
        left_n = np.array([-left_l[1], left_l[0]])
        right_n = np.array([-right_l[1], right_l[0]])
        left_n /= np.linalg.norm(left_n) if np.linalg.norm(left_n) else 1
        right_n /= np.linalg.norm(right_n) if np.linalg.norm(right_n) else 1

        # deriv[i] = (heights[i+1] - heights[i-1]) / (2*dtheta)

        norm = left_n + right_n
        norm /= np.linalg.norm(norm) if np.linalg.norm(norm) else 1

        rad = points[i] / np.linalg.norm(points[i])
        if np.dot(norm, rad) > 0:
            norm = -norm

        new_points[i] = points[i] + step * norm

    new_points[0] = new_points[1]
    new_points[-1] = new_points[-2]

    r = np.sqrt(new_points[:,0] ** 2 + new_points[:,1]**2)
    # deriv[0] = deriv[1]
    # deriv[-1] = deriv[-2]

    # deriv = -np.abs(deriv)

    # norms = -np.array(deriv) / np.sqrt(heights**2 + deriv**2)
    # step = 0.1
    # new_heights = np.copy(heights)
    # new_heights -= step * norms
    return r

fig = plt.figure()
ax = fig.add_subplot(1,1,1, projection='polar')

def plot_height(h, t,it):

    c1 = ax.plot(t, h, label=str(it))
    # c2 = ax.plot(theta, new_heights)
    # plt.show()

x_arr,y_arr = [], []

# theta = np.linspace(0,2*np.pi, 10)
# r = np.full_like(theta, 1)


for i in range(5):
    r = create_layer(r, theta)
    plot_height(r,theta,i)
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    x_arr.append(x)
    y_arr.append(y)


plt.legend()
plt.show()

z_arr = np.zeros_like(x_arr)
print(np.array(x_arr).shape)
np.array(x_arr).flatten().astype('f').tofile('grids/x_arr.bin')
np.array(y_arr).flatten().astype('f').tofile('grids/y_arr.bin')
np.array(z_arr).flatten().astype('f').tofile('grids/z_arr.bin')
