import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import math

# --- FUNGSI BANTUAN GLOBAL ---

def get_cube_points(origin, size):
    x, y, z = origin
    # 8 Titik sudut kubus
    return np.array([
        [x, y, z],       [x+size, y, z],       [x+size, y+size, z],       [x, y+size, z],
        [x, y, z+size],  [x+size, y, z+size],  [x+size, y+size, z+size],  [x, y+size, z+size]
    ])

def plot_cube(ax, points, color, label, linestyle='-'):
    # Menghubungkan titik-titik menjadi garis
    edges = [[0,1], [1,2], [2,3], [3,0], [4,5], [5,6], [6,7], [7,4], [0,4], [1,5], [2,6], [3,7]]
    for edge in edges:
        p1, p2 = points[edge[0]], points[edge[1]]
        ax.plot3D([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color=color, linestyle=linestyle)
    
    # Label di tengah kubus
    center = np.mean(points, axis=0)
    ax.text(center[0], center[1], center[2], label, color=color, fontsize=8, weight='bold')

def rotate_points(points, axis, angle_deg):
    rad = math.radians(angle_deg)
    c, s = math.cos(rad), math.sin(rad)
    
    if axis == 'x':   matrix = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    elif axis == 'y': matrix = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    elif axis == 'z': matrix = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        
    return np.array([np.dot(matrix, p) for p in points])

# --- GENERATOR 1: TRANSLASI ---
def generate_translation():
    print("1. Membuat Diagram Translasi...")
    fig = plt.figure(figsize=(5, 5))
    ax = fig.add_subplot(111, projection='3d')
    
    # Kubus Awal
    p_awal = get_cube_points((0, 0, 0), 1)
    plot_cube(ax, p_awal, 'blue', 'Awal', '--')
    
    # Kubus Akhir (Geser)
    dx, dy, dz = 2.5, 2.0, 1.5
    p_akhir = get_cube_points((dx, dy, dz), 1)
    plot_cube(ax, p_akhir, 'red', "Hasil\nTranslasi", '-')
    
    # Panah Vektor
    c = np.mean(p_awal, axis=0)
    ax.quiver(c[0], c[1], c[2], dx, dy, dz, color='black', arrow_length_ratio=0.1)
    ax.text(c[0]+dx/2, c[1]+dy/2, c[2]+dz/2, f'Vektor T\n({dx},{dy},{dz})', color='black')

    # Setting
    ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    ax.set_xlim(-1, 4); ax.set_ylim(-1, 4); ax.set_zlim(-1, 3)
    ax.view_init(elev=20, azim=45)
    plt.savefig('diagram_translasi.png', dpi=100, bbox_inches='tight')
    plt.close()

# --- GENERATOR 2: SCALING ---
def generate_scaling():
    print("2. Membuat Diagram Scaling...")
    fig = plt.figure(figsize=(5, 5))
    ax = fig.add_subplot(111, projection='3d')
    
    # Kubus Awal
    p_awal = get_cube_points((0.5, 0.5, 0.5), 1)
    plot_cube(ax, p_awal, 'blue', 'Awal\n(1x)', '--')
    
    # Kubus Akhir (Kali 2)
    sx, sy, sz = 2.0, 2.0, 2.0
    p_akhir = p_awal * np.array([sx, sy, sz])
    plot_cube(ax, p_akhir, 'red', f'Scaling\n({sx}x)', '-')
    
    # Garis Proyeksi dari 0,0,0
    for i in range(len(p_awal)):
        ax.plot3D([0, p_akhir[i,0]], [0, p_akhir[i,1]], [0, p_akhir[i,2]], 
                  color='gray', linestyle=':', linewidth=0.5)

    # Titik Pusat
    ax.scatter([0],[0],[0], color='black', s=20)
    ax.text(0,0,-0.5, "Pusat (0,0,0)", ha='center', fontsize=8)

    # Setting
    ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    ax.set_xlim(0, 4); ax.set_ylim(0, 4); ax.set_zlim(0, 4)
    ax.view_init(elev=20, azim=45)
    plt.savefig('diagram_scaling.png', dpi=100, bbox_inches='tight')
    plt.close()

# --- GENERATOR 3: ROTASI (X, Y, Z) ---
def generate_rotations():
    axes = ['x', 'y', 'z']
    for axis in axes:
        print(f"3. Membuat Diagram Rotasi Sumbu {axis.upper()}...")
        fig = plt.figure(figsize=(5, 5))
        ax = fig.add_subplot(111, projection='3d')
        
        # Kubus Awal (Posisi beda2 tiap sumbu biar enak dilihat)
        origin = (1, 0, 0) if axis == 'y' else (0, 1, 0) if axis == 'z' else (0, 0, 1)
        p_awal = get_cube_points(origin, 1)
        plot_cube(ax, p_awal, 'blue', 'Awal', '--')
        
        # Kubus Akhir
        angle = 60
        p_rot = rotate_points(p_awal, axis, angle)
        plot_cube(ax, p_rot, 'red', f'Rotasi {axis.upper()}', '-')
        
        # Panah Melengkung (Visualisasi Sudut)
        theta = np.linspace(0, np.radians(angle), 20)
        r = 2.5
        if axis == 'x':
            x, y, z = np.zeros_like(theta), r*np.cos(theta), r*np.sin(theta)
            ax.plot([0,0], [-2,2], [0,0], 'k-', lw=1) # Poros
        elif axis == 'y':
            x, y, z = r*np.sin(theta), np.zeros_like(theta), r*np.cos(theta)
            ax.plot([0,0], [0,0], [-2,2], 'k-', lw=1) # Poros
        elif axis == 'z':
            x, y, z = r*np.cos(theta), r*np.sin(theta), np.zeros_like(theta)
            ax.plot([0,0], [0,0], [-2,2], 'k-', lw=1) # Poros

        ax.plot(x, y, z, 'k-', lw=1)
        ax.text(x[-1], y[-1], z[-1], f'{angle}°', color='black')

        # Setting
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
        ax.set_xlim(-2, 3); ax.set_ylim(-2, 3); ax.set_zlim(-2, 3)
        ax.view_init(elev=20, azim=45)
        plt.savefig(f'diagram_rotasi_{axis}.png', dpi=100, bbox_inches='tight')
        plt.close()

if __name__ == "__main__":
    generate_translation()
    generate_scaling()
    generate_rotations()
    print("\n--- SELESAI SEMUA! ---")
    print("File yang dihasilkan:")
    print("1. diagram_translasi.png")
    print("2. diagram_scaling.png")
    print("3. diagram_rotasi_x.png")
    print("4. diagram_rotasi_y.png")
    print("5. diagram_rotasi_z.png")