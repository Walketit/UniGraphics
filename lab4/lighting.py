"""Настройка освещения, материалов и матрицы теней."""

from OpenGL.GL import (
    GL_AMBIENT,
    GL_DIFFUSE,
    GL_FRONT_AND_BACK,
    GL_LIGHT0,
    GL_LIGHTING,
    GL_LIGHT_MODEL_AMBIENT,
    GL_NORMALIZE,
    GL_POSITION,
    GL_SHININESS,
    GL_SPECULAR,
    glEnable,
    glLightModelfv,
    glLightfv,
    glMaterialf,
    glMaterialfv,
)

# Позиция источника света
LIGHT_POS = [1.5, 5.4, 2.5, 1.0]


def set_material(ambient, diffuse, specular, shininess):
    """Устанавливает свойства материала для текущей геометрии."""
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, ambient)
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, diffuse)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, specular)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


def setup_lighting():
    """Настраивает освещение OpenGL."""
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_NORMALIZE)

    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, [0.25, 0.24, 0.22, 1.0])

    glLightfv(GL_LIGHT0, GL_POSITION, LIGHT_POS)
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.20, 0.19, 0.17, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.95, 0.92, 0.85, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 0.98, 0.92, 1.0])


def make_shadow_matrix(plane, light):
    """
    Строит матрицу проекции теней на плоскость plane = [A, B, C, D]
    от источника света light = [Lx, Ly, Lz, Lw].
    """
    dot = plane[0] * light[0] + plane[1] * light[1] + plane[2] * light[2] + plane[3] * light[3]
    return [
        dot - light[0] * plane[0], -light[1] * plane[0], -light[2] * plane[0], -light[3] * plane[0],
        -light[0] * plane[1], dot - light[1] * plane[1], -light[2] * plane[1], -light[3] * plane[1],
        -light[0] * plane[2], -light[1] * plane[2], dot - light[2] * plane[2], -light[3] * plane[2],
        -light[0] * plane[3], -light[1] * plane[3], -light[2] * plane[3], dot - light[3] * plane[3],
    ]
