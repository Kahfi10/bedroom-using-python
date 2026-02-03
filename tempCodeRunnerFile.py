def draw_room():
    glBindTexture(GL_TEXTURE_2D, textures['lantai'])
    glPushMatrix(); glTranslatef(0, -0.1, 0); glScalef(6, 0.1, 6); draw_box(4,4); glPopMatrix()
    glBindTexture(GL_TEXTURE_2D, textures['dinding'])
    glPushMatrix(); glTranslatef(0, 4, -6); glScalef(6, 4, 0.1); draw_box(2,2); glPopMatrix()
    glPushMatrix(); glTranslatef(-6, 4, 0); glScalef(0.1, 4, 6); draw_box(2,2); glPopMatrix()
    glPushMatrix(); glTranslatef(6, 4, 0); glScalef(0.1, 4, 6); draw_box(2,2); glPopMatrix()