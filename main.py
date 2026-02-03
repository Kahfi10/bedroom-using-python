import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# --- KONFIGURASI KAMERA ---
cam_x, cam_y, cam_z = 0, 1.6, 4.0
yaw, pitch = -90.0, 0.0

# --- VARIABEL TEKSTUR GLOBAL ---
textures = {}

# --- FUNGSI LOAD TEKSTUR ---
def load_texture(filename):
    try:
        surf = pygame.image.load(filename)
    except:
        print(f"File {filename} hilang! Pakai dummy.")
        surf = pygame.Surface((64, 64)); surf.fill((255, 0, 255))
    
    surf = surf.convert_alpha()
    data = pygame.image.tostring(surf, "RGBA", 1)
    tid = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tid)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surf.get_width(), surf.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    glGenerateMipmap(GL_TEXTURE_2D)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    return tid

# --- PRIMITIF KUBUS ---
def draw_box(repeat_x=1, repeat_y=1):
    glBegin(GL_QUADS)
    # Depan
    glNormal3f(0,0,1); glTexCoord2f(0,0); glVertex3f(-1,-1,1); glTexCoord2f(repeat_x,0); glVertex3f(1,-1,1); glTexCoord2f(repeat_x,repeat_y); glVertex3f(1,1,1); glTexCoord2f(0,repeat_y); glVertex3f(-1,1,1)
    # Belakang
    glNormal3f(0,0,-1); glTexCoord2f(repeat_x,0); glVertex3f(-1,-1,-1); glTexCoord2f(repeat_x,repeat_y); glVertex3f(-1,1,-1); glTexCoord2f(0,repeat_y); glVertex3f(1,1,-1); glTexCoord2f(0,0); glVertex3f(1,-1,-1)
    # Kanan
    glNormal3f(1,0,0); glTexCoord2f(repeat_x,0); glVertex3f(1,-1,-1); glTexCoord2f(repeat_x,repeat_y); glVertex3f(1,1,-1); glTexCoord2f(0,repeat_y); glVertex3f(1,1,1); glTexCoord2f(0,0); glVertex3f(1,-1,1)
    # Kiri
    glNormal3f(-1,0,0); glTexCoord2f(0,0); glVertex3f(-1,-1,-1); glTexCoord2f(repeat_x,0); glVertex3f(-1,-1,1); glTexCoord2f(repeat_x,repeat_y); glVertex3f(-1,1,1); glTexCoord2f(0,repeat_y); glVertex3f(-1,1,-1)
    # Atas
    glNormal3f(0,1,0); glTexCoord2f(0,repeat_y); glVertex3f(-1,1,-1); glTexCoord2f(0,0); glVertex3f(-1,1,1); glTexCoord2f(repeat_x,0); glVertex3f(1,1,1); glTexCoord2f(repeat_x,repeat_y); glVertex3f(1,1,-1)
    # Bawah
    glNormal3f(0,-1,0); glTexCoord2f(repeat_x,repeat_y); glVertex3f(-1,-1,-1); glTexCoord2f(0,repeat_y); glVertex3f(1,-1,-1); glTexCoord2f(0,0); glVertex3f(1,-1,1); glTexCoord2f(repeat_x,0); glVertex3f(-1,-1,1)
    glEnd()

# --- OBJEK FURNITUR DETAIL ---

def draw_desk():
    # 1. MEJA UTAMA (Kayu Gelap)
    glBindTexture(GL_TEXTURE_2D, textures['kayu_gelap'])
    # Daun Meja (Surface ada di Y = 0.8)
    glPushMatrix(); glTranslatef(0, 0.75, 0); glScalef(2.5, 0.05, 0.8); draw_box(); glPopMatrix()
    
    # 2. KAKI MEJA (Besi)
    glBindTexture(GL_TEXTURE_2D, textures['besi'])
    glPushMatrix(); glTranslatef(-2.3, 0.375, 0); glScalef(0.05, 0.375, 0.7); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(2.3, 0.375, 0); glScalef(0.05, 0.375, 0.7); draw_box(); glPopMatrix()
    
    # 3. LACI / PC CASE (Di bawah kanan)
    glBindTexture(GL_TEXTURE_2D, textures['kayu_gelap'])
    glPushMatrix(); glTranslatef(1.5, 0.35, 0); glScalef(0.4, 0.35, 0.7); draw_box(); glPopMatrix()

    # --- SETUP KOMPUTER (Di atas meja) ---
    
    # 4. STAND MONITOR (Leher)
    glBindTexture(GL_TEXTURE_2D, textures['besi'])
    # Posisi Y=0.85 (0.8 meja + 0.05 setengah tinggi stand)
    glPushMatrix(); glTranslatef(0, 0.85, -0.4); glScalef(0.1, 0.05, 0.1); draw_box(); glPopMatrix()
    
    # 5. LAYAR MONITOR (Bezel)
    glBindTexture(GL_TEXTURE_2D, textures['monitor_bezel'])
    # Posisi Y=1.15 (0.8 meja + 0.1 stand + 0.25 setengah layar)
    glPushMatrix(); glTranslatef(0, 1.15, -0.4); glScalef(0.8, 0.25, 0.02); draw_box(); glPopMatrix()
    
    # 6. LAYAR MENYALA
    glBindTexture(GL_TEXTURE_2D, textures['monitor_screen'])
    glPushMatrix(); glTranslatef(0, 1.15, -0.37); glScalef(0.75, 0.22, 0.01); draw_box(); glPopMatrix()
    
    # 7. KEYBOARD (Hitam di depan monitor)
    glBindTexture(GL_TEXTURE_2D, textures['keyboard'])
    glPushMatrix(); glTranslatef(0, 0.81, 0.2); glScalef(0.6, 0.01, 0.15); draw_box(); glPopMatrix()
    
    # 8. MOUSEPAD + MOUSE (Kanan keyboard)
    glBindTexture(GL_TEXTURE_2D, textures['mousepad'])
    glPushMatrix(); glTranslatef(0.8, 0.81, 0.2); glScalef(0.15, 0.005, 0.18); draw_box(); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['mouse'])
    glPushMatrix(); glTranslatef(0.8, 0.83, 0.2); glScalef(0.05, 0.02, 0.08); draw_box(); glPopMatrix()
    
    # Reset warna putih untuk tekstur selanjutnya
    glColor3f(1, 1, 1)

def draw_bed():
    # Rangka (Kayu Terang)
    glBindTexture(GL_TEXTURE_2D, textures['kayu_terang'])
    glPushMatrix(); glTranslatef(0, 0.2, 0); glScalef(1.8, 0.2, 2.5); draw_box(); glPopMatrix()
    # Headboard
    glPushMatrix(); glTranslatef(0, 0.7, -2.4); glScalef(1.8, 0.5, 0.1); draw_box(); glPopMatrix()
    # Kasur
    glBindTexture(GL_TEXTURE_2D, textures['kain_kasur'])
    glPushMatrix(); glTranslatef(0, 0.5, 0); glScalef(1.7, 0.15, 2.4); draw_box(); glPopMatrix()
    # Bantal
    glPushMatrix(); glTranslatef(0, 0.75, -1.8); glScalef(1.2, 0.15, 0.4); draw_box(); glPopMatrix()

def draw_sofa():
    glBindTexture(GL_TEXTURE_2D, textures['kain_sofa'])
    glPushMatrix(); glTranslatef(0, 0.25, 0); glScalef(2.2, 0.25, 0.8); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(0, 0.75, -0.6); glScalef(2.2, 0.5, 0.2); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(-2.0, 0.5, 0); glScalef(0.2, 0.5, 0.8); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(2.0, 0.5, 0); glScalef(0.2, 0.5, 0.8); draw_box(); glPopMatrix()

def draw_chair():
    # Dudukan (Kulit)
    glBindTexture(GL_TEXTURE_2D, textures['kursi_leather'])
    glPushMatrix(); glTranslatef(0, 0.5, 0); glScalef(0.5, 0.05, 0.5); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(0, 0.9, -0.4); glScalef(0.5, 0.5, 0.05); draw_box(); glPopMatrix()
    # Kaki (Besi)
    glBindTexture(GL_TEXTURE_2D, textures['besi'])
    glPushMatrix(); glTranslatef(0, 0.25, 0); glScalef(0.05, 0.25, 0.05); draw_box(); glPopMatrix()
    glPushMatrix(); glTranslatef(0, 0.05, 0); glScalef(0.4, 0.05, 0.4); draw_box(); glPopMatrix()

def draw_wardrobe():
    glBindTexture(GL_TEXTURE_2D, textures['kayu_gelap'])
    glPushMatrix(); glTranslatef(0, 2.0, 0); glScalef(1.5, 2.0, 0.8); draw_box(); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['besi'])
    glPushMatrix(); glTranslatef(0, 2.0, 0.81); glScalef(0.02, 1.9, 0.01); draw_box(); glPopMatrix()

def draw_lamp():
    glBindTexture(GL_TEXTURE_2D, textures['besi'])
    glPushMatrix(); glTranslatef(0, 1.5, 0); glScalef(0.05, 1.5, 0.05); draw_box(); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['kain_kasur'])
    glPushMatrix(); glTranslatef(0, 2.8, 0); glScalef(0.4, 0.3, 0.4); draw_box(); glPopMatrix()

def draw_painting():
    glBindTexture(GL_TEXTURE_2D, textures['kayu_gelap'])
    glPushMatrix(); glScalef(1.0, 0.8, 0.05); draw_box(); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['lukisan'])
    glPushMatrix(); glTranslatef(0,0,0.06); glScalef(0.9, 0.7, 0.01); draw_box(); glPopMatrix()

def draw_room():
    glBindTexture(GL_TEXTURE_2D, textures['lantai'])
    glPushMatrix(); glTranslatef(0, -0.1, 0); glScalef(6, 0.1, 6); draw_box(4,4); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['dinding'])
    glPushMatrix(); glTranslatef(0, 4, -6); glScalef(6, 4, 0.1); draw_box(2,2); glPopMatrix()
    glPushMatrix(); glTranslatef(-6, 4, 0); glScalef(0.1, 4, 6); draw_box(2,2); glPopMatrix()
    glPushMatrix(); glTranslatef(6, 4, 0); glScalef(0.1, 4, 6); draw_box(2,2); glPopMatrix()

# --- SETUP SYSTEM ---
def main():
    global cam_x, cam_y, cam_z, yaw, pitch, textures
    pygame.init()
    display = (1000, 700)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Simulasi Kamar - Multi Tekstur Detail")

    # LOAD SEMUA TEXTURE
    glEnable(GL_TEXTURE_2D)
    textures['lantai'] = load_texture("tex_lantai.jpg")
    textures['dinding'] = load_texture("tex_dinding.jpg")
    textures['kayu_gelap'] = load_texture("tex_kayu_gelap.jpg")
    textures['kayu_terang'] = load_texture("tex_kayu_terang.jpg")
    textures['kain_sofa'] = load_texture("tex_kain_sofa.jpg")
    textures['kain_kasur'] = load_texture("tex_kain_kasur.jpg")
    textures['kursi_leather'] = load_texture("tex_kursi_leather.jpg") # Load tekstur baru
    textures['monitor_bezel'] = load_texture("tex_monitor_bezel.jpg")
    textures['monitor_screen'] = load_texture("tex_monitor_screen.jpg")
    textures['keyboard'] = load_texture("tex_keyboard.jpg")
    textures['mousepad'] = load_texture("tex_mousepad.jpg")
    textures['mouse'] = load_texture("tex_mouse.jpg")
    textures['besi'] = load_texture("tex_besi.jpg")
    textures['lukisan'] = load_texture("tex_lukisan.jpg")

    glViewport(0,0,display[0],display[1])
    glMatrixMode(GL_PROJECTION); glLoadIdentity(); gluPerspective(50, (display[0]/display[1]), 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW); glEnable(GL_DEPTH_TEST); glShadeModel(GL_SMOOTH)

    # Lighting
    glEnable(GL_LIGHTING); glEnable(GL_LIGHT0); glEnable(GL_COLOR_MATERIAL)
    glLightfv(GL_LIGHT0, GL_POSITION, [0, 5, 2, 1])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1, 0.95, 0.9, 1])
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)

    pygame.event.set_grab(True); pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()
    running = True

    while running:
        dt = clock.tick(60)/1000
        for e in pygame.event.get():
            if e.type == QUIT or (e.type == KEYDOWN and e.key == K_ESCAPE): running = False
        
        mdx, mdy = pygame.mouse.get_rel()
        yaw += mdx*0.15; pitch = max(-89, min(89, pitch - mdy*0.15))
        
        keys = pygame.key.get_pressed()
        rad_yaw = math.radians(yaw)
        fx = math.cos(rad_yaw); fz = math.sin(rad_yaw)
        rx = math.cos(math.radians(yaw+90)); rz = math.sin(math.radians(yaw+90))
        speed = 5 * dt
        if keys[K_w]: cam_x+=fx*speed; cam_z+=fz*speed
        if keys[K_s]: cam_x-=fx*speed; cam_z-=fz*speed
        if keys[K_a]: cam_x-=rx*speed; cam_z-=rz*speed
        if keys[K_d]: cam_x+=rx*speed; cam_z+=rz*speed

        glClearColor(0.1, 0.1, 0.15, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        front_x = math.cos(rad_yaw) * math.cos(math.radians(pitch))
        front_y = math.sin(math.radians(pitch))
        front_z = math.sin(rad_yaw) * math.cos(math.radians(pitch))
        gluLookAt(cam_x, cam_y, cam_z, cam_x+front_x, cam_y+front_y, cam_z+front_z, 0,1,0)

        draw_room()

        glPushMatrix(); glTranslatef(0,0,-4); draw_bed(); glPopMatrix()
        glPushMatrix(); glTranslatef(0,3,-5.9); draw_painting(); glPopMatrix()
        glPushMatrix(); glTranslatef(-4,0,0); glRotatef(90,0,1,0); draw_desk(); glPopMatrix()
        glPushMatrix(); glTranslatef(-3,0,0); glRotatef(-90,0,1,0); draw_chair(); glPopMatrix()
        glPushMatrix(); glTranslatef(4,0,1); glRotatef(-90,0,1,0); draw_sofa(); glPopMatrix()
        glPushMatrix(); glTranslatef(5,0,5); draw_lamp(); glPopMatrix()
        glPushMatrix(); glTranslatef(4.5,0,-4.5); glRotatef(-45,0,1,0); draw_wardrobe(); glPopMatrix()

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()