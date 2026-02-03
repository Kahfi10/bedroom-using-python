import math
import sys
import pygame
from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *
from OpenGL.GLU import *


# =========================
# Vector utils (tanpa numpy)
# =========================
def v_add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def v_sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def v_mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)

def v_dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]

def v_cross(a, b):
    return (
        a[1]*b[2] - a[2]*b[1],
        a[2]*b[0] - a[0]*b[2],
        a[0]*b[1] - a[1]*b[0],
    )

def v_len(a): return math.sqrt(v_dot(a, a))

def v_norm(a):
    L = v_len(a)
    if L < 1e-9:
        return (0.0, 0.0, 0.0)
    return (a[0]/L, a[1]/L, a[2]/L)


def camera_orbit_position(target, yaw_deg, pitch_deg, dist):
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    # vector dari target ke camera
    ox = dist * math.cos(pitch) * math.sin(yaw)
    oy = dist * math.sin(pitch)
    oz = dist * math.cos(pitch) * math.cos(yaw)
    return (target[0] + ox, target[1] + oy, target[2] + oz)


def camera_basis(cam_pos, target, world_up=(0.0, 1.0, 0.0)):
    # view dir dari camera ke target
    fwd = v_norm(v_sub(target, cam_pos))             # forward
    right = v_norm(v_cross(fwd, world_up))           # right
    up = v_norm(v_cross(right, fwd))                 # up (ortho)
    return fwd, right, up


# =========================
# Primitive: Kubus unit + normal (untuk lighting)
# =========================
def draw_unit_cube():
    glBegin(GL_QUADS)

    # +Z
    glNormal3f(0, 0, 1)
    glVertex3f(-0.5, -0.5,  0.5)
    glVertex3f( 0.5, -0.5,  0.5)
    glVertex3f( 0.5,  0.5,  0.5)
    glVertex3f(-0.5,  0.5,  0.5)

    # -Z
    glNormal3f(0, 0, -1)
    glVertex3f( 0.5, -0.5, -0.5)
    glVertex3f(-0.5, -0.5, -0.5)
    glVertex3f(-0.5,  0.5, -0.5)
    glVertex3f( 0.5,  0.5, -0.5)

    # +X
    glNormal3f(1, 0, 0)
    glVertex3f( 0.5, -0.5,  0.5)
    glVertex3f( 0.5, -0.5, -0.5)
    glVertex3f( 0.5,  0.5, -0.5)
    glVertex3f( 0.5,  0.5,  0.5)

    # -X
    glNormal3f(-1, 0, 0)
    glVertex3f(-0.5, -0.5, -0.5)
    glVertex3f(-0.5, -0.5,  0.5)
    glVertex3f(-0.5,  0.5,  0.5)
    glVertex3f(-0.5,  0.5, -0.5)

    # +Y
    glNormal3f(0, 1, 0)
    glVertex3f(-0.5,  0.5,  0.5)
    glVertex3f( 0.5,  0.5,  0.5)
    glVertex3f( 0.5,  0.5, -0.5)
    glVertex3f(-0.5,  0.5, -0.5)

    # -Y
    glNormal3f(0, -1, 0)
    glVertex3f(-0.5, -0.5, -0.5)
    glVertex3f( 0.5, -0.5, -0.5)
    glVertex3f( 0.5, -0.5,  0.5)
    glVertex3f(-0.5, -0.5,  0.5)

    glEnd()


def draw_box(pos, size, color, rot_y_deg=0.0, rot_pivot=None, alpha=None):
    glPushMatrix()

    if alpha is None:
        glColor3f(*color)
    else:
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_CULL_FACE)
        glColor4f(color[0], color[1], color[2], alpha)

    if rot_pivot is not None:
        px, py, pz = rot_pivot
        glTranslatef(px, py, pz)
        glRotatef(rot_y_deg, 0, 1, 0)
        glTranslatef(-px, -py, -pz)

    glTranslatef(*pos)
    glScalef(*size)
    draw_unit_cube()

    if alpha is not None:
        glEnable(GL_CULL_FACE)
        glDisable(GL_BLEND)

    glPopMatrix()


# =========================
# Lighting & OpenGL setup
# =========================
def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (GLfloat * 4)(0.16, 0.16, 0.16, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT,  (GLfloat * 4)(0.25, 0.25, 0.25, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE,  (GLfloat * 4)(0.92, 0.92, 0.92, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (GLfloat * 4)(0.55, 0.55, 0.55, 1.0))

    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (GLfloat * 4)(0.25, 0.25, 0.25, 1.0))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 28.0)

    glEnable(GL_NORMALIZE)


def set_light_position():
    glLightfv(GL_LIGHT0, GL_POSITION, (GLfloat * 4)(0.0, 3.05, 0.0, 1.0))


def setup_opengl(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60.0, w / float(h), 0.1, 120.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)
    glShadeModel(GL_SMOOTH)

    setup_lighting()


# =========================
# Dinding samping dengan bukaan jendela + frame + kaca
# =========================
def draw_side_wall_with_windows(x_wall_center, room_h, room_d, th, wall_color, windows, inward=True):
    wins = sorted(windows, key=lambda w: -w["z"])
    z_front = room_d / 2.0
    z_back = -room_d / 2.0

    def wall_full_height(zA, zB):
        seg_len = zA - zB
        if seg_len > 0.01:
            draw_box(
                pos=(x_wall_center, room_h / 2.0, (zA + zB) / 2.0),
                size=(th, room_h, seg_len),
                color=wall_color
            )

    current = z_front
    for w in wins:
        z0 = w["z"] + w["w"] / 2.0
        z1 = w["z"] - w["w"] / 2.0
        wall_full_height(current, z0)
        current = z1
    wall_full_height(current, z_back)

    for w in wins:
        zc, ww, hh, y0 = w["z"], w["w"], w["h"], w["y0"]
        below_h = y0
        above_h = room_h - (y0 + hh)

        draw_box(pos=(x_wall_center, below_h / 2.0, zc), size=(th, below_h, ww), color=wall_color)
        draw_box(pos=(x_wall_center, (y0 + hh) + above_h / 2.0, zc), size=(th, above_h, ww), color=wall_color)

        inset = (th / 2.0 + 0.03) if inward else 0.0
        glass_x = x_wall_center - inset if x_wall_center > 0 else x_wall_center + inset

        frame_col = (0.20, 0.20, 0.20)
        f = 0.08

        draw_box(pos=(glass_x, y0 + hh / 2.0, zc - ww / 2.0), size=(0.03, hh, f), color=frame_col)
        draw_box(pos=(glass_x, y0 + hh / 2.0, zc + ww / 2.0), size=(0.03, hh, f), color=frame_col)
        draw_box(pos=(glass_x, y0,          zc), size=(0.03, f, ww), color=frame_col)
        draw_box(pos=(glass_x, y0 + hh,     zc), size=(0.03, f, ww), color=frame_col)

        draw_box(
            pos=(glass_x, y0 + hh / 2.0, zc),
            size=(0.02, hh - f * 1.2, ww - f * 1.2),
            color=(0.60, 0.82, 0.95),
            alpha=0.32
        )


# =========================
# Furnitur: set meja-kursi siswa
# =========================
def draw_student_set(x, z, facing_deg=0.0):
    desk_w, desk_d, desk_h = 1.20, 0.60, 0.75
    top_th = 0.06
    leg_th = 0.06

    chair_w, chair_d = 0.45, 0.45
    seat_h, seat_th = 0.45, 0.06
    back_h, back_th = 0.55, 0.05

    glPushMatrix()
    glTranslatef(x, 0.0, z)
    glRotatef(facing_deg, 0, 1, 0)

    draw_box(pos=(0.0, desk_h, 0.0), size=(desk_w, top_th, desk_d), color=(0.60, 0.44, 0.26))
    for dx in (-desk_w/2 + 0.10, desk_w/2 - 0.10):
        for dz in (-desk_d/2 + 0.10, desk_d/2 - 0.10):
            draw_box(pos=(dx, desk_h/2, dz), size=(leg_th, desk_h, leg_th), color=(0.35, 0.25, 0.18))

    chair_offset = -(desk_d/2 + 0.42)
    draw_box(pos=(0.0, seat_h, chair_offset), size=(chair_w, seat_th, chair_d), color=(0.12, 0.12, 0.12))
    draw_box(pos=(0.0, seat_h + back_h/2, chair_offset - chair_d/2 + back_th/2),
             size=(chair_w, back_h, back_th), color=(0.12, 0.12, 0.12))
    for dx in (-chair_w/2 + 0.08, chair_w/2 - 0.08):
        for dz in (chair_offset - chair_d/2 + 0.08, chair_offset + chair_d/2 - 0.08):
            draw_box(pos=(dx, seat_h/2, dz), size=(0.05, seat_h, 0.05), color=(0.08, 0.08, 0.08))

    glPopMatrix()


def draw_teacher_desk(x, z):
    # --- MEJA GURU ---
    draw_box(pos=(x, 0.92, z), size=(2.20, 0.08, 0.90), color=(0.58, 0.40, 0.22)) # Top
    for dx in (-1.0, 1.0):
        for dz in (-0.38, 0.38):
            draw_box(pos=(x + dx, 0.46, z + dz), size=(0.10, 0.92, 0.10), color=(0.35, 0.25, 0.18)) # Kaki

    # --- KURSI GURU ---
    chair_z_pos = z - 0.85
    seat_h = 0.48
    seat_w = 0.52
    seat_d = 0.50

    draw_box(pos=(x, seat_h, chair_z_pos), size=(seat_w, 0.06, seat_d), color=(0.15, 0.15, 0.15))
    
    back_th = 0.06
    draw_box(pos=(x, seat_h + 0.30, chair_z_pos - seat_d/2 + back_th/2), 
             size=(seat_w, 0.60, back_th), color=(0.15, 0.15, 0.15))

    for cx in (-seat_w/2 + 0.05, seat_w/2 - 0.05):
        for cz in (-seat_d/2 + 0.05, seat_d/2 - 0.05):
            draw_box(pos=(x + cx, seat_h/2, chair_z_pos + cz), 
                     size=(0.05, seat_h, 0.05), color=(0.10, 0.10, 0.10))


def draw_bookshelf(x, z):
    draw_box(pos=(x, 1.20, z), size=(1.40, 2.40, 0.35), color=(0.45, 0.28, 0.14))
    for y in (0.55, 1.05, 1.55, 2.05):
        draw_box(pos=(x, y, z), size=(1.36, 0.04, 0.33), color=(0.35, 0.22, 0.10))


# =========================
# Scene: Ruang Kelas Rapi + Jendela
# =========================
def draw_scene_classroom(door_angle_deg):
    room_w = 14.0
    room_d = 10.0
    room_h = 3.2
    th = 0.20

    front_z = -room_d/2
    back_z = room_d/2

    wall_front_color = (0.82, 0.81, 0.79)
    wall_side_color = (0.80, 0.82, 0.85)

    # floor & ceiling
    draw_box(pos=(0.0, -th/2, 0.0), size=(room_w, th, room_d), color=(0.62, 0.56, 0.46))
    draw_box(pos=(0.0, room_h + th/2, 0.0), size=(room_w, th, room_d), color=(0.93, 0.93, 0.93))

    # Front wall + papan tulis
    draw_box(pos=(0.0, room_h/2, front_z - th/2), size=(room_w, room_h, th), color=wall_front_color)
    board_w, board_h = 6.8, 1.45
    draw_box(pos=(0.0, 1.65, front_z - th/2 + 0.08), size=(board_w, board_h, 0.06), color=(0.08, 0.28, 0.12))
    draw_box(pos=(0.0, 1.65, front_z - th/2 + 0.11), size=(board_w+0.20, board_h+0.15, 0.03), color=(0.15, 0.15, 0.15))

    # Back wall (pintu)
    wall_z = back_z + th/2
    door_w, door_h = 1.25, 2.20
    door_x = -5.2

    left_edge = -room_w/2
    right_edge = room_w/2
    door_left = door_x - door_w/2
    door_right = door_x + door_w/2

    seg_w_left = door_left - left_edge
    if seg_w_left > 0.01:
        draw_box(pos=((left_edge+door_left)/2, room_h/2, wall_z), size=(seg_w_left, room_h, th), color=wall_front_color)

    seg_w_right = right_edge - door_right
    if seg_w_right > 0.01:
        draw_box(pos=((door_right+right_edge)/2, room_h/2, wall_z), size=(seg_w_right, room_h, th), color=wall_front_color)

    top_h = room_h - door_h
    draw_box(pos=(door_x, door_h + top_h/2, wall_z), size=(door_w, top_h, th), color=wall_front_color)

    hinge_x = door_left
    hinge_y = door_h/2
    hinge_z = wall_z - th/2
    door_center = (hinge_x + door_w/2, hinge_y, hinge_z)
    draw_box(pos=door_center, size=(door_w, door_h, 0.06), color=(0.55, 0.30, 0.15),
             rot_y_deg=door_angle_deg, rot_pivot=(hinge_x, hinge_y, hinge_z))

    # Side walls with windows (holes)
    rx = room_w/2 + th/2
    lx = -room_w/2 - th/2

    windows_side = [
        {"z": -2.2, "w": 2.4, "h": 1.2, "y0": 1.25},
        {"z":  2.2, "w": 2.4, "h": 1.2, "y0": 1.25},
    ]
    draw_side_wall_with_windows(rx, room_h, room_d, th, wall_side_color, windows_side, inward=True)
    draw_side_wall_with_windows(lx, room_h, room_d, th, wall_side_color, windows_side, inward=True)

    # Furnitur
    draw_teacher_desk(x=0.0, z=front_z + 1.25)
    
    # --- LEMARI DI DINDING BELAKANG (POJOK KANAN) ---
    # Ruang belakang z = 5.0. Lemari tebal 0.35. Z = 4.8.
    # Dinding kanan x = 7.0. Lemari lebar 1.4. X = 6.25.
    draw_bookshelf(x=6.25, z=4.8)

    rows = 5
    cols = 4
    start_z = front_z + 3.0
    row_gap = 1.35
    col_x = [-4.0, -1.9, 1.9, 4.0]

    for r in range(rows):
        z = start_z + r * row_gap
        for c in range(cols):
            x = col_x[c]
            draw_student_set(x, z, facing_deg=180.0)

    # Karpet area guru
    draw_box(pos=(0.0, 0.02, front_z + 2.05), size=(5.5, 0.02, 1.0), color=(0.20, 0.20, 0.25))


# =========================
# Main (kamera: orbit + pan + move bebas)
# =========================
def main():
    pygame.init()
    w, h = 1200, 720
    pygame.display.set_mode((w, h), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Ruang Kelas 3D - Zoom + Pan + Gerak Bebas")

    setup_opengl(w, h)

    # State kamera
    yaw, pitch, dist = 35.0, -15.0, 20.0
    target = (0.0, 1.2, 0.0)

    # Mouse state
    rotating = False       # klik kiri drag
    panning = False        # klik kanan drag
    last_mouse = (0, 0)

    # Pintu anim
    door_angle = 0.0
    door_target = 0.0

    clock = pygame.time.Clock()
    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        # ===== Input keyboard (gerak bebas) =====
        keys = pygame.key.get_pressed()
        fast = 2.2 if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else 1.0

        # Hitung basis kamera dari posisi orbit saat ini
        cam_pos = camera_orbit_position(target, yaw, pitch, dist)
        fwd, right, up = camera_basis(cam_pos, target)

        # gerak di bidang lantai (XZ) agar rapi
        fwd_xz = v_norm((fwd[0], 0.0, fwd[2]))
        right_xz = v_norm((right[0], 0.0, right[2]))

        move_speed = 6.0 * fast
        if keys[pygame.K_w]:
            target = v_add(target, v_mul(fwd_xz, move_speed * dt))
        if keys[pygame.K_s]:
            target = v_add(target, v_mul(fwd_xz, -move_speed * dt))
        if keys[pygame.K_a]:
            target = v_add(target, v_mul(right_xz, -move_speed * dt))
        if keys[pygame.K_d]:
            target = v_add(target, v_mul(right_xz, move_speed * dt))
        if keys[pygame.K_r]:
            target = v_add(target, (0.0, move_speed * dt, 0.0))
        if keys[pygame.K_f]:
            target = v_add(target, (0.0, -move_speed * dt, 0.0))

        # ===== Event handling =====
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # kiri: rotate/orbit
                    rotating = True
                    last_mouse = event.pos
                elif event.button == 3:  # kanan: pan
                    panning = True
                    last_mouse = event.pos
                elif event.button == 4:  # scroll up zoom in
                    dist = max(6.0, dist * 0.90)
                elif event.button == 5:  # scroll down zoom out
                    dist = min(80.0, dist * 1.10)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    rotating = False
                elif event.button == 3:
                    panning = False

            elif event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                lx, ly = last_mouse
                dx, dy = mx - lx, my - ly

                if rotating:
                    yaw += dx * 0.35
                    pitch += dy * 0.35
                    pitch = max(-80.0, min(20.0, pitch))
                    last_mouse = (mx, my)

                if panning:
                    # pan menggeser target sepanjang sumbu right & up kamera
                    pan_speed = (dist * 0.0025) * (2.0 if fast > 1.5 else 1.0)
                    target = v_add(target, v_mul(right, -dx * pan_speed))
                    target = v_add(target, v_mul(up,    dy * pan_speed))
                    last_mouse = (mx, my)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # buka/tutup pintu
                if event.key == pygame.K_o:
                    door_target = 85.0 if door_target < 1.0 else 0.0
                # zoom via keyboard
                if event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    dist = max(6.0, dist * 0.90)
                if event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    dist = min(80.0, dist * 1.10)

        # anim pintu
        speed = 130.0
        if abs(door_angle - door_target) > 0.2:
            step = speed * dt
            if door_angle < door_target:
                door_angle = min(door_target, door_angle + step)
            else:
                door_angle = max(door_target, door_angle - step)

        # ===== Render =====
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        cam_pos = camera_orbit_position(target, yaw, pitch, dist)
        glLoadIdentity()
        gluLookAt(cam_pos[0], cam_pos[1], cam_pos[2],
                  target[0], target[1], target[2],
                  0, 1, 0)           

        set_light_position()
        draw_scene_classroom(door_angle)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()