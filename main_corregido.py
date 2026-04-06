import csv
import numpy as np
import opreaciones_corregido as op
import animador as gr

def datos_imu(nombre_archivo="tello_imu_example.csv"):
    with open(nombre_archivo, "r", newline="") as archivo_csv:
        lector_csv = csv.reader(archivo_csv)
        next(lector_csv)  # Salta encabezados
        
        tiempo = []
        p = []  # roll rate
        q = []  # pitch rate
        r = []  # yaw rate
        a_x = []  # accel body x
        a_y = []  # accel body y
        a_z = []  # accel body z
        
        for fila in lector_csv:
            tiempo.append(float(fila[0]))
            p.append(float(fila[1]))
            q.append(float(fila[2]))
            r.append(float(fila[3]))
            a_x.append(float(fila[4]))
            a_y.append(float(fila[5]))
            a_z.append(float(fila[6]))
    
    return (np.array(tiempo), 
            np.column_stack((p, q, r)), 
            np.column_stack((a_x, a_y, a_z)))

# ====================== EJECUCIÓN ======================
t, angular_rates, acceleration_body = datos_imu()

# Entrada de condiciones iniciales
phi0   = float(input("Valor inicial de roll [deg] >> "))
theta0 = float(input("Valor inicial de pitch [deg] >> "))
psi0   = float(input("Valor inicial de yaw [deg] >> "))

pn0 = float(input("Posición inicial Norte (X) [m] >> "))
pe0 = float(input("Posición inicial Este (Y) [m] >> "))
h0  = float(input("Altura inicial (Z) [m] >> "))   # altura positiva hacia arriba

# Cálculo de ángulos de Euler
euler_ang_rad = op.con_ang_rates_to_euler(angular_rates, t, phi0, theta0, psi0)

# Matriz DCM (body to NED)
DCM_list = op.DCM_list(euler_ang_rad)
quaternion = op.quaternion(DCM_list)
# Cálculo de posiciones y velocidades
vec_pos = op.positions(pn0, pe0, h0, acceleration_body, t, DCM_list, euler_ang_rad, angular_rates)

# Guardar y visualizar
op.guardar_csv(vec_pos, "flight_data.csv")

gr.grafica()
