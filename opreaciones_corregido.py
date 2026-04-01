import numpy as np
import csv
import math
def con_ang_rates_to_euler(rates, time, phi0_deg, theta0_deg, psi0_deg):
    """Integra tasas angulares (p,q,r) → ángulos de Euler (phi, theta, psi) en radianes"""
    euler = []
    phi   = np.radians(phi0_deg)
    theta = np.radians(theta0_deg)
    psi   = np.radians(psi0_deg)
    
    for i in range(len(rates) - 1):
        # Matriz de transformación (Euler rates ← body rates)
        tan_theta = np.tan(theta)
        sec_theta = 1.0 / np.cos(theta)
        
        H = np.array([
            [1, np.sin(phi) * tan_theta, np.cos(phi) * tan_theta],
            [0, np.cos(phi),            -np.sin(phi)],
            [0, np.sin(phi) * sec_theta, np.cos(phi) * sec_theta]
        ])
        
        pqr = rates[i].reshape(3, 1)
        euler_dot = H @ pqr
        euler_dot = euler_dot.flatten()
        
        dt = time[i + 1] - time[i]
        
        # Actualizar ángulos (método de Euler)
        phi   += euler_dot[0] * dt
        theta += euler_dot[1] * dt
        psi   += euler_dot[2] * dt
        
        euler.append([phi, theta, psi])
    
    return np.array(euler)


def DCM_list(euler_ang_rad):
    """Genera lista de DCM (C_n^b) : NED ← Body para cada instante"""
    DCMs = []
    for ang in euler_ang_rad:
        phi, theta, psi = ang
        
        # Matrices de rotación individuales
        Rz = np.array([[ np.cos(psi), np.sin(psi), 0],
                       [-np.sin(psi), np.cos(psi), 0],
                       [0,            0,           1]])
        
        Ry = np.array([[ np.cos(theta), 0, -np.sin(theta)],
                       [0,              1,  0],
                       [np.sin(theta),  0,  np.cos(theta)]])
        
        Rx = np.array([[1, 0,           0],
                       [0, np.cos(phi), np.sin(phi)],
                       [0, -np.sin(phi), np.cos(phi)]])
        
        # DCM body to NED (C_n^b) = Rz * Ry * Rx   (convención 3-2-1)
        C_nb = Rz @ Ry @ Rx
        DCMs.append(C_nb)
    
    return np.array(DCMs)

def quaternion(DCMs):
    theta_quater = []
    correc_for_quater = []
    for i in range(len(DCMs)):
        C_nb = DCMs[i]
        qs = math.sqrt(1/4 * (1 + C_nb[0][0] + C_nb[1][1] + C_nb[2][2]))
        qx = math.sqrt(1/4 * (1 + C_nb[0][0] - C_nb[1][1] - C_nb[2][2]))
        qy = math.sqrt(1/4 * (1 - C_nb[0][0] + C_nb[1][1] - C_nb[2][2]))
        qz = math.sqrt(1/4 * (1 - C_nb[0][0] - C_nb[1][1] + C_nb[2][2]))
        if qs>qx and qs>qy and qs>qz:
            q_s = qs
            q_x = (C_nb[1][2] - C_nb[2][1]) / (4 * qs)
            q_y = (C_nb[2][0] - C_nb[0][2]) / (4 * qs)
            q_z = (C_nb[0][1] - C_nb[1][0]) / (4 * qs)
        elif qx>qs and qx>qy and qx>qz:
            q_s = (C_nb[1][2] - C_nb[2][1]) / (4 * qx)
            q_x = qx
            q_y = (C_nb[0][1] - C_nb[1][0]) / (4 * qx)
            q_z = (C_nb[2][0] - C_nb[0][2]) / (4 * qx)
        elif qy>qs and qy>qx and qy>qz:
            q_s = (C_nb[2][0] - C_nb[0][2]) / (4 * qy)
            q_x = (C_nb[0][1] - C_nb[1][0]) / (4 * qy)
            q_y = qy
            q_z = (C_nb[1][2] - C_nb[2][1]) / (4 * qy)
        else:
            q_s = (C_nb[0][1] - C_nb[1][0]) / (4 * qz)
            q_x = (C_nb[2][0] - C_nb[0][2]) / (4 * qz)
            q_y = (C_nb[1][2] - C_nb[2][1]) / (4 * qz)
            q_z = qz
        theta = 2 * math.acos(q_s)
        theta_quater.append(theta)
        ct = 1/(math.sin(theta/2))
        vx = q_x * ct
        vy = q_y * ct
        vz = q_z *ct
        correc_for_quater.append([vx, vy, vz])
    return (correc_for_quater)
.....
def positions(pn0, pe0, h0, accel_body, t, DCM_list, ang_euler, ang_rates):
    """Integra aceleración → velocidad → posición en NED"""
    pos = []
    vn = ve = vd = 0.0          # velocidades NED (North, East, Down)
    pn = pn0
    pe = pe0
    h  = h0                     # altura positiva hacia arriba
    
    g = 9.81
    
    for i in range(len(DCM_list) - 1):
        # Aceleración específica en body frame
        
        a_b = accel_body[i].reshape(3, 1)
        
        # Transformar a NED: a_n = C_n^b * a_b
        C_nb = DCM_list[i]
        a_n = C_nb @ a_b
        a_n = a_n.flatten()
        roll = np.degrees(ang_euler[i,0])
        pitch = np.degrees(ang_euler[i,1])
        yaw = np.degrees(ang_euler[i,2])
        # Restar gravedad en NED (Down positivo)
        a_n[2] += g          # si vd positivo hacia abajo
        
        # Integración velocidad (Euler)
        dt = t[i + 1] - t[i]
        vn += a_n[0] * dt
        ve += a_n[1] * dt
        vd += a_n[2] * dt
        
        # Integración posición
        pn += vn * dt
        pe += ve * dt
        h  -= vd * dt        # altura = - down
        
        pos.append([t[i], yaw, pitch, roll, pn, pe, h, accel_body[i,0], accel_body[i,1], accel_body[i,2], ang_rates[i,0], ang_rates[i,1], ang_rates[i,2]])
    
    return np.array(pos)


def guardar_csv(pos, nombre_archivo="posiciones.csv"):
    with open(nombre_archivo, mode='w', newline='') as archivo:
        writer = csv.writer(archivo)
        writer.writerow(["time","yaw","pitch","roll","x","y","z","ax","ay","az","p","q","r"])
        for fila in pos:
            writer.writerow(fila)
    print(f"Archivo guardado como: {nombre_archivo}")