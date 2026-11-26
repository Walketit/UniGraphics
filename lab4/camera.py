"""Динамическая камера от первого лица."""

import math
from OpenGL.GLU import gluLookAt


class Camera:
    """Свободная камера с управлением клавиатурой и мышью."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.x = 0.0
        self.y = 2.4
        self.z = 6.2
        self.yaw = -90.0
        self.pitch = -6.0

    def get_direction(self):
        rad_yaw = math.radians(self.yaw)
        rad_pitch = math.radians(self.pitch)
        dx = math.cos(rad_yaw) * math.cos(rad_pitch)
        dy = math.sin(rad_pitch)
        dz = math.sin(rad_yaw) * math.cos(rad_pitch)
        return dx, dy, dz

    def apply(self):
        dx, dy, dz = self.get_direction()
        gluLookAt(
            self.x, self.y, self.z,
            self.x + dx, self.y + dy, self.z + dz,
            0.0, 1.0, 0.0,
        )

    def rotate(self, d_yaw, d_pitch):
        self.yaw += d_yaw
        self.pitch = max(-80.0, min(80.0, self.pitch + d_pitch))

    def move(self, forward, strafe, up, dt):
        speed = 4.5 * dt
        rad_yaw = math.radians(self.yaw)
        fx, fz = math.cos(rad_yaw), math.sin(rad_yaw)
        rx, rz = -fz, fx

        self.x += (fx * forward + rx * strafe) * speed
        self.z += (fz * forward + rz * strafe) * speed
        self.y += up * speed

        # Ограничиваем камеру внутри стен зала
        self.x = max(-7.3, min(7.3, self.x))
        self.z = max(-7.3, min(7.3, self.z))
        self.y = max(0.8, min(5.4, self.y))
