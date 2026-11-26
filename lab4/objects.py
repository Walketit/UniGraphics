"""Отрисовка собственных геометрических примитивов и объектов музея."""

import math
from OpenGL.GL import (
    GL_EMISSION,
    GL_FRONT_AND_BACK,
    GL_QUADS,
    GL_QUAD_STRIP,
    GL_TEXTURE_2D,
    GL_TRIANGLE_FAN,
    glBegin,
    glBindTexture,
    glDisable,
    glEnable,
    glEnd,
    glMaterialfv,
    glNormal3f,
    glPopMatrix,
    glPushMatrix,
    glRotatef,
    glTexCoord2f,
    glTranslatef,
    glVertex3f,
)

from lighting import LIGHT_POS, set_material


def draw_box(w, h, d, tex_repeat_x=1.0, tex_repeat_y=1.0):
    """Рисует прямоугольный параллелепипед с центром в (0, 0, 0), нормалями и UV."""
    hw, hh, hd = w / 2.0, h / 2.0, d / 2.0
    rx, ry = tex_repeat_x, tex_repeat_y

    glBegin(GL_QUADS)
    # Передняя грань (+Z)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(-hw, -hh, hd)
    glTexCoord2f(rx, 0); glVertex3f(hw, -hh, hd)
    glTexCoord2f(rx, ry); glVertex3f(hw, hh, hd)
    glTexCoord2f(0, ry); glVertex3f(-hw, hh, hd)

    # Задняя грань (-Z)
    glNormal3f(0, 0, -1)
    glTexCoord2f(0, 0); glVertex3f(hw, -hh, -hd)
    glTexCoord2f(rx, 0); glVertex3f(-hw, -hh, -hd)
    glTexCoord2f(rx, ry); glVertex3f(-hw, hh, -hd)
    glTexCoord2f(0, ry); glVertex3f(hw, hh, -hd)

    # Левая грань (-X)
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(-hw, -hh, -hd)
    glTexCoord2f(rx, 0); glVertex3f(-hw, -hh, hd)
    glTexCoord2f(rx, ry); glVertex3f(-hw, hh, hd)
    glTexCoord2f(0, ry); glVertex3f(-hw, hh, -hd)

    # Правая грань (+X)
    glNormal3f(1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(hw, -hh, hd)
    glTexCoord2f(rx, 0); glVertex3f(hw, -hh, -hd)
    glTexCoord2f(rx, ry); glVertex3f(hw, hh, -hd)
    glTexCoord2f(0, ry); glVertex3f(hw, hh, hd)

    # Верхняя грань (+Y)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(-hw, hh, hd)
    glTexCoord2f(rx, 0); glVertex3f(hw, hh, hd)
    glTexCoord2f(rx, ry); glVertex3f(hw, hh, -hd)
    glTexCoord2f(0, ry); glVertex3f(-hw, hh, -hd)

    # Нижняя грань (-Y)
    glNormal3f(0, -1, 0)
    glTexCoord2f(0, 0); glVertex3f(-hw, -hh, -hd)
    glTexCoord2f(rx, 0); glVertex3f(hw, -hh, -hd)
    glTexCoord2f(rx, ry); glVertex3f(hw, -hh, hd)
    glTexCoord2f(0, ry); glVertex3f(-hw, -hh, hd)
    glEnd()


def draw_disk(radius, y=0.0, slices=24, normal_y=1.0):
    """Рисует горизонтальный круг на высоте y."""
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0.0, normal_y, 0.0)
    glTexCoord2f(0.5, 0.5)
    glVertex3f(0.0, y, 0.0)
    for i in range(slices + 1):
        angle = 2.0 * math.pi * i / slices
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        glTexCoord2f(0.5 + 0.5 * cos_a, 0.5 + 0.5 * sin_a)
        glVertex3f(radius * cos_a, y, radius * sin_a)
    glEnd()


def draw_cylinder(r_bottom, r_top, height, slices=24, cap_top=False, cap_bottom=False):
    """Рисует цилиндр или усечённый конус вдоль оси Y с нормалями и UV."""
    glBegin(GL_QUAD_STRIP)
    for i in range(slices + 1):
        u = i / slices
        angle = 2.0 * math.pi * u
        cos_a, sin_a = math.cos(angle), math.sin(angle)

        nx, nz = cos_a, sin_a
        ny = (r_bottom - r_top) / height
        length = math.sqrt(nx * nx + ny * ny + nz * nz)
        glNormal3f(nx / length, ny / length, nz / length)

        glTexCoord2f(u, 0.0)
        glVertex3f(r_bottom * cos_a, 0.0, r_bottom * sin_a)
        glTexCoord2f(u, 1.0)
        glVertex3f(r_top * cos_a, height, r_top * sin_a)
    glEnd()

    if cap_top and r_top > 0.0:
        draw_disk(r_top, y=height, slices=slices, normal_y=1.0)
    if cap_bottom and r_bottom > 0.0:
        draw_disk(r_bottom, y=0.0, slices=slices, normal_y=-1.0)


def draw_sphere(radius, stacks=18, slices=24):
    """Рисует сферу с центром в (0, 0, 0), нормалями и UV."""
    for i in range(stacks):
        phi1 = math.pi * (-0.5 + i / stacks)
        phi2 = math.pi * (-0.5 + (i + 1) / stacks)
        v1 = i / stacks
        v2 = (i + 1) / stacks

        glBegin(GL_QUAD_STRIP)
        for j in range(slices + 1):
            u = j / slices
            theta = 2.0 * math.pi * u
            for phi, v in ((phi1, v1), (phi2, v2)):
                nx = math.cos(phi) * math.cos(theta)
                ny = math.sin(phi)
                nz = math.cos(phi) * math.sin(theta)
                glNormal3f(nx, ny, nz)
                glTexCoord2f(u, v)
                glVertex3f(radius * nx, radius * ny, radius * nz)
        glEnd()


def draw_column(x, z, marble_tex, is_shadow=False):
    """Рисует колонну: квадратное основание, цилиндр и капитель."""
    if not is_shadow:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, marble_tex)
        set_material(
            [0.25, 0.25, 0.25, 1.0],
            [0.85, 0.85, 0.83, 1.0],
            [0.6, 0.6, 0.6, 1.0],
            48.0,
        )

    glPushMatrix()
    glTranslatef(x, 0.0, z)

    glPushMatrix()
    glTranslatef(0.0, 0.2, 0.0)
    draw_box(0.95, 0.4, 0.95)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.4, 0.0)
    draw_cylinder(0.34, 0.30, 5.2, slices=24)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 5.8, 0.0)
    draw_box(0.95, 0.4, 0.95)
    glPopMatrix()

    glPopMatrix()


def draw_pedestal(x, z, marble_tex, is_shadow=False):
    """Рисует мраморную подставку под скульптуру."""
    if not is_shadow:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, marble_tex)
        set_material(
            [0.22, 0.22, 0.22, 1.0],
            [0.82, 0.80, 0.78, 1.0],
            [0.5, 0.5, 0.5, 1.0],
            40.0,
        )

    glPushMatrix()
    glTranslatef(x, 0.0, z)

    glPushMatrix()
    glTranslatef(0.0, 0.1, 0.0)
    draw_box(1.3, 0.2, 1.3)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.7, 0.0)
    draw_box(1.0, 1.0, 1.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 1.275, 0.0)
    draw_box(1.15, 0.15, 1.15)
    glPopMatrix()

    glPopMatrix()


def draw_sculpture_1(x, z, is_shadow=False):
    """Скульптура 1: закрытый пьедестал, повёрнутый куб и сфера."""
    if not is_shadow:
        glDisable(GL_TEXTURE_2D)
        set_material(
            [0.25, 0.19, 0.05, 1.0],
            [0.85, 0.65, 0.20, 1.0],
            [0.95, 0.85, 0.50, 1.0],
            80.0,
        )

    glPushMatrix()
    glTranslatef(x, 1.35, z)

    # Основание-цилиндр с закрытой верхней крышкой
    draw_cylinder(0.32, 0.25, 0.2, slices=24, cap_top=True)

    # Повёрнутый куб
    glPushMatrix()
    glTranslatef(0.0, 0.45, 0.0)
    glRotatef(35, 0, 1, 0)
    glRotatef(25, 1, 0, 1)
    draw_box(0.45, 0.45, 0.45)
    glPopMatrix()

    # Сфера
    glPushMatrix()
    glTranslatef(0.0, 0.98, 0.0)
    draw_sphere(0.26, stacks=18, slices=24)
    glPopMatrix()

    glPopMatrix()


def draw_sculpture_2(x, z, is_shadow=False):
    """Скульптура 2: закрытый цилиндр, конус и сфера."""
    if not is_shadow:
        glDisable(GL_TEXTURE_2D)
        set_material(
            [0.05, 0.20, 0.15, 1.0],
            [0.12, 0.55, 0.42, 1.0],
            [0.75, 0.90, 0.85, 1.0],
            70.0,
        )

    glPushMatrix()
    glTranslatef(x, 1.35, z)

    # Основание-цилиндр
    draw_cylinder(0.30, 0.30, 0.25, slices=24, cap_top=True)

    # Конус
    glPushMatrix()
    glTranslatef(0.0, 0.25, 0.0)
    draw_cylinder(0.30, 0.06, 0.85, slices=24)
    glPopMatrix()

    # Сфера на вершине конуса
    glPushMatrix()
    glTranslatef(0.0, 1.20, 0.0)
    draw_sphere(0.18, stacks=18, slices=24)
    glPopMatrix()

    glPopMatrix()


def draw_painting(x, y, z, rot_y, width, height, tex_id):
    """Рисует картину в раме."""
    glPushMatrix()
    glTranslatef(x, y, z)
    glRotatef(rot_y, 0, 1, 0)

    glDisable(GL_TEXTURE_2D)
    set_material(
        [0.20, 0.14, 0.06, 1.0],
        [0.58, 0.40, 0.18, 1.0],
        [0.55, 0.45, 0.25, 1.0],
        35.0,
    )
    draw_box(width + 0.24, height + 0.24, 0.08)

    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    set_material(
        [0.35, 0.35, 0.35, 1.0],
        [0.95, 0.95, 0.95, 1.0],
        [0.10, 0.10, 0.10, 1.0],
        5.0,
    )
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    hw, hh = width / 2.0, height / 2.0
    glTexCoord2f(0, 0); glVertex3f(-hw, -hh, 0.05)
    glTexCoord2f(1, 0); glVertex3f(hw, -hh, 0.05)
    glTexCoord2f(1, 1); glVertex3f(hw, hh, 0.05)
    glTexCoord2f(0, 1); glVertex3f(-hw, hh, 0.05)
    glEnd()

    glPopMatrix()


def draw_floor(floor_tex):
    """Рисует пол зала."""
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, floor_tex)
    set_material(
        [0.25, 0.25, 0.25, 1.0],
        [0.85, 0.85, 0.85, 1.0],
        [0.65, 0.65, 0.65, 1.0],
        64.0,
    )
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(-8, 0, 8)
    glTexCoord2f(6, 0); glVertex3f(8, 0, 8)
    glTexCoord2f(6, 6); glVertex3f(8, 0, -8)
    glTexCoord2f(0, 6); glVertex3f(-8, 0, -8)
    glEnd()


def draw_walls_and_ceiling(wall_tex):
    """Рисует 4 стены и потолок зала."""
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, wall_tex)
    set_material(
        [0.28, 0.26, 0.24, 1.0],
        [0.88, 0.84, 0.78, 1.0],
        [0.08, 0.08, 0.08, 1.0],
        8.0,
    )

    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(-8, 0, -8)
    glTexCoord2f(4, 0); glVertex3f(8, 0, -8)
    glTexCoord2f(4, 1); glVertex3f(8, 6, -8)
    glTexCoord2f(0, 1); glVertex3f(-8, 6, -8)

    glNormal3f(0, 0, -1)
    glTexCoord2f(0, 0); glVertex3f(8, 0, 8)
    glTexCoord2f(4, 0); glVertex3f(-8, 0, 8)
    glTexCoord2f(4, 1); glVertex3f(-8, 6, 8)
    glTexCoord2f(0, 1); glVertex3f(8, 6, 8)

    glNormal3f(1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(-8, 0, 8)
    glTexCoord2f(4, 0); glVertex3f(-8, 0, -8)
    glTexCoord2f(4, 1); glVertex3f(-8, 6, -8)
    glTexCoord2f(0, 1); glVertex3f(-8, 6, 8)

    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0); glVertex3f(8, 0, -8)
    glTexCoord2f(4, 0); glVertex3f(8, 0, 8)
    glTexCoord2f(4, 1); glVertex3f(8, 6, 8)
    glTexCoord2f(0, 1); glVertex3f(8, 6, -8)
    glEnd()

    glDisable(GL_TEXTURE_2D)
    set_material(
        [0.35, 0.35, 0.35, 1.0],
        [0.85, 0.85, 0.82, 1.0],
        [0.05, 0.05, 0.05, 1.0],
        5.0,
    )
    glBegin(GL_QUADS)
    glNormal3f(0, -1, 0)
    glVertex3f(-8, 6, -8)
    glVertex3f(8, 6, -8)
    glVertex3f(8, 6, 8)
    glVertex3f(-8, 6, 8)
    glEnd()


def draw_ceiling_lamp():
    """Рисует потолочный светильник в позиции источника света."""
    glDisable(GL_TEXTURE_2D)
    glPushMatrix()
    glTranslatef(LIGHT_POS[0], 5.75, LIGHT_POS[2])
    glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, [0.95, 0.90, 0.70, 1.0])
    draw_sphere(0.25, stacks=14, slices=16)
    glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
    glPopMatrix()
