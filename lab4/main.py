"""
Лабораторная работа №4: Создание простейшей реалистической сцены средствами OpenGL.
Тема 12: Музей (зал с картинами и скульптурами).
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

from camera import Camera
from lighting import LIGHT_POS, make_shadow_matrix, setup_lighting
from objects import (
    draw_ceiling_lamp,
    draw_column,
    draw_floor,
    draw_painting,
    draw_pedestal,
    draw_sculpture_1,
    draw_sculpture_2,
    draw_walls_and_ceiling,
)
from textures import (
    create_floor_texture,
    create_marble_texture,
    create_painting_textures,
    create_wall_texture,
)


COLUMNS = [(-4.8, -4.8), (4.8, -4.8), (-4.8, 4.8), (4.8, 4.8)]
SCULPTURE_1_POS = (-2.5, -1.2)
SCULPTURE_2_POS = (2.5, -1.2)


def draw_scene_objects(marble_tex=None, is_shadow=False):
    for cx, cz in COLUMNS:
        draw_column(cx, cz, marble_tex, is_shadow=is_shadow)

    draw_pedestal(*SCULPTURE_1_POS, marble_tex, is_shadow=is_shadow)
    draw_sculpture_1(*SCULPTURE_1_POS, is_shadow=is_shadow)

    draw_pedestal(*SCULPTURE_2_POS, marble_tex, is_shadow=is_shadow)
    draw_sculpture_2(*SCULPTURE_2_POS, is_shadow=is_shadow)


def draw_shadows(shadow_mat):
    """Рисует полупрозрачные тени от объектов сцены на полу."""
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glEnable(GL_STENCIL_TEST)
    glStencilFunc(GL_EQUAL, 1, 0xFF)
    glStencilOp(GL_KEEP, GL_KEEP, GL_ZERO)

    glDepthMask(GL_FALSE)
    glColor4f(0.05, 0.05, 0.07, 0.42)

    glPushMatrix()
    glTranslatef(0.0, 0.004, 0.0)
    glMultMatrixf(shadow_mat)

    draw_scene_objects(is_shadow=True)

    glPopMatrix()

    glDepthMask(GL_TRUE)
    glDisable(GL_STENCIL_TEST)
    glDisable(GL_BLEND)
    glEnable(GL_LIGHTING)


def main():
    pygame.display.init()
    width, height = 1200, 760

    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    pygame.display.gl_set_attribute(pygame.GL_STENCIL_SIZE, 8)
    pygame.display.set_mode((width, height), DOUBLEBUF | OPENGL | RESIZABLE)
    pygame.display.set_caption("Лабораторная работа №4 — Музей (OpenGL)")

    glEnable(GL_DEPTH_TEST)
    glClearColor(0.1, 0.1, 0.12, 1.0)
    setup_lighting()

    floor_tex = create_floor_texture()
    wall_tex = create_wall_texture()
    marble_tex = create_marble_texture()
    paintings = create_painting_textures()

    shadow_mat = make_shadow_matrix([0.0, 1.0, 0.0, 0.0], LIGHT_POS)

    camera = Camera()
    clock = pygame.time.Clock()
    mouse_drag = False

    def set_projection(w, h):
        glViewport(0, 0, w, max(1, h))
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(55.0, w / max(1, h), 0.1, 50.0)
        glMatrixMode(GL_MODELVIEW)

    set_projection(width, height)

    running = True
    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == VIDEORESIZE:
                set_projection(event.w, event.h)
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_r:
                    camera.reset()
                elif event.key == K_1:
                    camera.x, camera.y, camera.z, camera.yaw, camera.pitch = 0.0, 2.4, 6.2, -90.0, -6.0
                elif event.key == K_2:
                    camera.x, camera.y, camera.z, camera.yaw, camera.pitch = 1.5, 2.2, 2.5, -135.0, -5.0
                elif event.key == K_3:
                    camera.x, camera.y, camera.z, camera.yaw, camera.pitch = -1.5, 2.2, 2.5, -45.0, -5.0
            elif event.type == MOUSEBUTTONDOWN and event.button == 1:
                mouse_drag = True
            elif event.type == MOUSEBUTTONUP and event.button == 1:
                mouse_drag = False
            elif event.type == MOUSEMOTION and mouse_drag:
                dx, dy = event.rel
                camera.rotate(dx * 0.25, -dy * 0.25)

        keys = pygame.key.get_pressed()
        forward = (1 if keys[K_w] else 0) - (1 if keys[K_s] else 0)
        strafe = (1 if keys[K_d] else 0) - (1 if keys[K_a] else 0)
        up = (1 if keys[K_e] or keys[K_SPACE] else 0) - (1 if keys[K_q] or keys[K_LSHIFT] else 0)
        camera.move(forward, strafe, up, dt)

        rot_yaw = ((1 if keys[K_RIGHT] else 0) - (1 if keys[K_LEFT] else 0)) * 90.0 * dt
        rot_pitch = ((1 if keys[K_UP] else 0) - (1 if keys[K_DOWN] else 0)) * 60.0 * dt
        if rot_yaw or rot_pitch:
            camera.rotate(rot_yaw, rot_pitch)

        glClear(int(GL_COLOR_BUFFER_BIT) | int(GL_DEPTH_BUFFER_BIT) | int(GL_STENCIL_BUFFER_BIT))
        glLoadIdentity()
        camera.apply()

        glLightfv(GL_LIGHT0, GL_POSITION, LIGHT_POS)

        glEnable(GL_STENCIL_TEST)
        glStencilFunc(GL_ALWAYS, 1, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE)
        draw_floor(floor_tex)
        glDisable(GL_STENCIL_TEST)

        draw_walls_and_ceiling(wall_tex)
        draw_ceiling_lamp()
        draw_shadows(shadow_mat)
        draw_scene_objects(marble_tex=marble_tex)

        draw_painting(0.0, 3.1, -7.94, 0.0, 3.4, 2.2, paintings[0])
        draw_painting(-7.94, 3.1, 0.0, 90.0, 2.8, 2.1, paintings[1])
        draw_painting(7.94, 3.1, 0.0, -90.0, 2.8, 2.1, paintings[2])

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
