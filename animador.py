import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec
def grafica():
    # =========================
    # LEER CSV
    # =========================
    CSV_FILE = "flight_data.csv"   # ← Coloca aquí el nombre de tu CSV (en la misma carpeta)

    df = pd.read_csv(CSV_FILE)

    # Columnas esperadas: time, yaw, pitch, roll, x, y, z, ax, ay, az, p, q, r
    t_data    = df["time"].values
    yaw_data  = df["yaw"].values
    pitch_data= df["pitch"].values
    roll_data = df["roll"].values
    x_data    = df["x"].values
    y_data    = df["y"].values
    z_data    = df["z"].values
    ax_data   = df["ax"].values
    ay_data   = df["ay"].values
    az_data   = df["az"].values
    p_data    = df["p"].values
    q_data    = df["q"].values
    r_data    = df["r"].values

    N = len(t_data)

    # =========================
    # MATRICES DE ROTACIÓN
    # =========================
    def get_rotation_matrix(yaw_deg, pitch_deg, roll_deg):
        yaw   = -np.radians(yaw_deg)
        pitch = -np.radians(pitch_deg)
        roll  =  np.radians(roll_deg)

        Rz = np.array([
            [np.cos(yaw), -np.sin(yaw), 0],
            [np.sin(yaw),  np.cos(yaw), 0],
            [0,            0,           1]
        ])
        Ry = np.array([
            [ np.cos(pitch), 0, np.sin(pitch)],
            [0,              1, 0            ],
            [-np.sin(pitch), 0, np.cos(pitch)]
        ])
        Rx = np.array([
            [1, 0,             0            ],
            [0, np.cos(roll), -np.sin(roll) ],
            [0, np.sin(roll),  np.cos(roll) ]
        ])
        return Rz @ Ry @ Rx

    # =========================
    # FIGURA
    # =========================
    fig = plt.figure(figsize=(28, 10))
    fig.patch.set_facecolor('#0d0d0d')
    gs = GridSpec(3, 11, figure=fig, hspace=0.55, wspace=0.45)

    col_dark = '#0d0d0d'
    col_grid = '#1e1e1e'
    col_text = '#cccccc'

    def estilo_ax(ax, titulo, color_linea):
        ax.set_facecolor(col_dark)
        ax.tick_params(colors=col_text, labelsize=7)
        for sp in ax.spines.values():
            sp.set_edgecolor('#333333')
        ax.set_title(titulo, color=color_linea, fontsize=8, pad=3)
        ax.grid(True, color=col_grid, linewidth=0.5)
        ax.set_xlim(t_data[0], t_data[-1])

    # ── Gráficas de actitud ──────────────────────────────────────────────
    ax_yaw   = fig.add_subplot(gs[0, 0:2])
    ax_pitch = fig.add_subplot(gs[1, 0:2])
    ax_roll  = fig.add_subplot(gs[2, 0:2])

    for ax, titulo, col, data in zip(
            [ax_yaw, ax_pitch, ax_roll],
            ["Yaw (°)", "Pitch (°)", "Roll (°)"],
            ['#00d4ff', '#ff6b35', '#7fff6b'],
            [yaw_data, pitch_data, roll_data]):
        estilo_ax(ax, titulo, col)
        ax.set_ylim(data.min() - 5, data.max() + 5)
        ax.plot(t_data, data, color=col, linewidth=0.8, alpha=0.3)  # fondo completo

    # ── Gráficas de posición ─────────────────────────────────────────────
    ax_x = fig.add_subplot(gs[0, 2:4])
    ax_y = fig.add_subplot(gs[1, 2:4])
    ax_z = fig.add_subplot(gs[2, 2:4])

    for ax, titulo, col, data in zip(
            [ax_x, ax_y, ax_z],
            ["X (m)", "Y (m)", "Z (m)"],
            ['#ff3cac', '#ffe53b', '#3c78ff'],
            [x_data, y_data, z_data]):
        estilo_ax(ax, titulo, col)
        ax.set_ylim(data.min() - 5, data.max() + 5)
        ax.plot(t_data, data, color=col, linewidth=0.8, alpha=0.3)

    # ── Gráficas de aceleración angular ──────────────────────────────────
    ax_axg = fig.add_subplot(gs[0, 4:6])
    ax_ayg = fig.add_subplot(gs[1, 4:6])
    ax_azg = fig.add_subplot(gs[2, 4:6])

    for ax, titulo, col, data in zip(
            [ax_axg, ax_ayg, ax_azg],
            ["Ax (rad/s²)", "Ay (rad/s²)", "Az (rad/s²)"],
            ['#ff9f43', '#ee5a24', '#fd79a8'],
            [ax_data, ay_data, az_data]):
        estilo_ax(ax, titulo, col)
        ax.set_ylim(data.min() - 0.02, data.max() + 0.02)
        ax.plot(t_data, data, color=col, linewidth=0.8, alpha=0.3)

    # ── Gráficas de velocidad angular ────────────────────────────────────
    ax_p = fig.add_subplot(gs[0, 6:8])
    ax_q = fig.add_subplot(gs[1, 6:8])
    ax_r = fig.add_subplot(gs[2, 6:8])

    for ax, titulo, col, data in zip(
            [ax_p, ax_q, ax_r],
            ["p (rad/s)", "q (rad/s)", "r (rad/s)"],
            ['#a29bfe', '#6c5ce7', '#74b9ff'],
            [p_data, q_data, r_data]):
        estilo_ax(ax, titulo, col)
        ax.set_ylim(data.min() - 0.02, data.max() + 0.02)
        ax.plot(t_data, data, color=col, linewidth=0.8, alpha=0.3)

    # ── Líneas animadas (trazado en tiempo real) ──────────────────────────
    line_yaw,   = ax_yaw.plot([], [],   color='#00d4ff', linewidth=1.5)
    line_pitch, = ax_pitch.plot([], [], color='#ff6b35', linewidth=1.5)
    line_roll,  = ax_roll.plot([], [],  color='#7fff6b', linewidth=1.5)
    line_x,     = ax_x.plot([], [],     color='#ff3cac', linewidth=1.5)
    line_y,     = ax_y.plot([], [],     color='#ffe53b', linewidth=1.5)
    line_z,     = ax_z.plot([], [],     color='#3c78ff', linewidth=1.5)
    line_axg,   = ax_axg.plot([], [],   color='#ff9f43', linewidth=1.5)
    line_ayg,   = ax_ayg.plot([], [],   color='#ee5a24', linewidth=1.5)
    line_azg,   = ax_azg.plot([], [],   color='#fd79a8', linewidth=1.5)
    line_p,     = ax_p.plot([], [],     color='#a29bfe', linewidth=1.5)
    line_q,     = ax_q.plot([], [],     color='#6c5ce7', linewidth=1.5)
    line_r,     = ax_r.plot([], [],     color='#74b9ff', linewidth=1.5)

    # Marcadores de posición actual
    dot_yaw,   = ax_yaw.plot([],   [], 'o', color='#00d4ff', ms=5)
    dot_pitch, = ax_pitch.plot([], [], 'o', color='#ff6b35', ms=5)
    dot_roll,  = ax_roll.plot([],  [], 'o', color='#7fff6b', ms=5)
    dot_x,     = ax_x.plot([],    [], 'o', color='#ff3cac', ms=5)
    dot_y,     = ax_y.plot([],    [], 'o', color='#ffe53b', ms=5)
    dot_z,     = ax_z.plot([],    [], 'o', color='#3c78ff', ms=5)
    dot_axg,   = ax_axg.plot([],  [], 'o', color='#ff9f43', ms=5)
    dot_ayg,   = ax_ayg.plot([],  [], 'o', color='#ee5a24', ms=5)
    dot_azg,   = ax_azg.plot([],  [], 'o', color='#fd79a8', ms=5)
    dot_p,     = ax_p.plot([],    [], 'o', color='#a29bfe', ms=5)
    dot_q,     = ax_q.plot([],    [], 'o', color='#6c5ce7', ms=5)
    dot_r,     = ax_r.plot([],    [], 'o', color='#74b9ff', ms=5)

    # =========================
    # VISTA 3D
    # =========================
    ax3d = fig.add_subplot(gs[:, 8:], projection='3d')
    ax3d.set_facecolor(col_dark)
    ax3d.xaxis.pane.fill = False
    ax3d.yaxis.pane.fill = False
    ax3d.zaxis.pane.fill = False
    ax3d.xaxis.pane.set_edgecolor('#222222')
    ax3d.yaxis.pane.set_edgecolor('#222222')
    ax3d.zaxis.pane.set_edgecolor('#222222')

    grosor = 2.5
    L = 12
    gris_ejes = '#2a2a2a'

    # ── Ejes NED fijos ───────────────────────────────────────────────────
    ax3d.quiver(0, 0, 0, L, 0, 0, color='#555555', linewidth=1.5)
    ax3d.text(L+1, 0, 0, 'N+', color='#888888', fontsize=8)
    ax3d.quiver(0, 0, 0, 0, -L, 0, color='#555555', linewidth=1.5)
    ax3d.text(0, -L-1, 0, 'E+', color='#888888', fontsize=8)
    ax3d.quiver(0, 0, 0, 0, 0, -L, color='#555555', linewidth=1.5)
    ax3d.text(0, 0, -L-2, 'D+', color='#888888', fontsize=8)

    # Rango dinámico basado en los datos
    margen = 20
    lim = max(abs(x_data).max(), abs(y_data).max(), abs(z_data).max()) + margen
    ax3d.set_xlim(-lim, lim)
    ax3d.set_ylim(-lim, lim)
    ax3d.set_zlim(-lim, lim)
    ax3d.set_box_aspect([1, 1, 1])
    ax3d.set_xticks([]); ax3d.set_yticks([]); ax3d.set_zticks([])

    # Título y tiempo
    titulo_3d = ax3d.set_title("t = 0.00 s", color='#ffffff', fontsize=11, pad=8)

    # Trayectoria (línea histórica)
    tray_line, = ax3d.plot([], [], [], color='#ffffff', linewidth=0.8,
                            alpha=0.4, linestyle='--')

    # =========================
    # AVIÓN
    # =========================
    avion_lineas_def = [
        ([2, -2], [0, 0], [0, 0]),    # fuselaje
        ([0,  0], [0,  3], [0, 0]),   # ala derecha
        ([0,  0], [0, -3], [0, 0]),   # ala izquierda
        ([-2, -2], [0,  1.5], [0, 0]), # estabilizador derecho
        ([-2, -2], [0, -1.5], [0, 0]), # estabilizador izquierdo
        ([-2, -2], [0, 0], [0,  2])    # timón
    ]

    avion_colores = ['#00d4ff', '#00d4ff', '#00d4ff',
                    '#ffffff', '#ffffff', '#ff6b35']

    def dibujar_avion(ax, R, offset):
        lines = []
        for (x, y, z), col in zip(avion_lineas_def, avion_colores):
            pts = np.vstack((x, y, z))
            rot = R @ pts
            rot[0] += offset[0]
            rot[1] += offset[1]
            rot[2] += offset[2]
            l, = ax.plot(rot[0], rot[1], rot[2], color=col, linewidth=grosor)
            lines.append(l)
        return lines

    R0 = get_rotation_matrix(yaw_data[0], pitch_data[0], roll_data[0])
    lineas_avion = dibujar_avion(ax3d, R0, (x_data[0], y_data[0], z_data[0]))

    # Ejes locales del avión
    quivers_local = []
    def crear_quivers(ox, oy, oz):
        ql = []
        dirs = [(L,0,0),(-L,0,0),(0,L,0),(0,-L,0),(0,0,L),(0,0,-L)]
        for d in dirs:
            ql.append(ax3d.quiver(ox, oy, oz, d[0], d[1], d[2],
                                color=gris_ejes, linewidth=1))
        return ql

    quivers_local = crear_quivers(x_data[0], y_data[0], z_data[0])

    # Historial de trayectoria
    hist_x, hist_y, hist_z = [], [], []

    # =========================
    # ANIMACIÓN
    # =========================
    INTERVAL_MS = 0   # ms entre frames (ajusta para velocidad)

    def init():
        for line in [line_yaw, line_pitch, line_roll,
                    line_x, line_y, line_z,
                    line_axg, line_ayg, line_azg,
                    line_p, line_q, line_r]:
            line.set_data([], [])
        tray_line.set_data([], [])
        tray_line.set_3d_properties([])
        return []

    def update(frame):
        idx = frame % N

        # — Gráficas 2D —
        t_slice = t_data[:idx+1]
        for line, dot, data in zip(
                [line_yaw, line_pitch, line_roll,
                line_x, line_y, line_z,
                line_axg, line_ayg, line_azg,
                line_p, line_q, line_r],
                [dot_yaw, dot_pitch, dot_roll,
                dot_x, dot_y, dot_z,
                dot_axg, dot_ayg, dot_azg,
                dot_p, dot_q, dot_r],
                [yaw_data, pitch_data, roll_data,
                x_data, y_data, z_data,
                ax_data, ay_data, az_data,
                p_data, q_data, r_data]):
            line.set_data(t_slice, data[:idx+1])
            dot.set_data([t_data[idx]], [data[idx]])

        # — Avión 3D —
        yaw_i   = yaw_data[idx]
        pitch_i = pitch_data[idx]
        roll_i  = roll_data[idx]
        xi, yi, zi = x_data[idx], -y_data[idx], -z_data[idx]

        R = get_rotation_matrix(yaw_i, pitch_i, roll_i)

        for i, (x, y, z) in enumerate(avion_lineas_def):
            pts = np.vstack((x, y, z))
            rot = R @ pts
            rot[0] += xi; rot[1] += yi; rot[2] += zi
            lineas_avion[i].set_data(rot[0], rot[1])
            lineas_avion[i].set_3d_properties(rot[2])

        # Ejes locales
        for q in quivers_local:
            q.remove()
        quivers_local.clear()
        for q in crear_quivers(xi, yi, zi):
            quivers_local.append(q)

        # Trayectoria histórica
        hist_x.append(xi); hist_y.append(yi); hist_z.append(zi)
        tray_line.set_data(hist_x, hist_y)
        tray_line.set_3d_properties(hist_z)

        # Título con tiempo
        titulo_3d.set_text(f"t = {t_data[idx]:.2f} s  |  "
                        f"Yaw={yaw_i:.1f}°  Pitch={pitch_i:.1f}°  Roll={roll_i:.1f}°")

        fig.canvas.draw_idle()
        return []

    ani = animation.FuncAnimation(
        fig, update,
        frames=N,
        init_func=init,
        interval=INTERVAL_MS,
        blit=False,
        repeat=True
    )

    plt.tight_layout()
    plt.show()