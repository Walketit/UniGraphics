"""Загрузка и генерация текстур для музея с помощью Pillow."""

import os
import random
from OpenGL.GL import (
    GL_LINEAR,
    GL_LINEAR_MIPMAP_LINEAR,
    GL_REPEAT,
    GL_RGBA,
    GL_TEXTURE_2D,
    GL_TEXTURE_MAG_FILTER,
    GL_TEXTURE_MIN_FILTER,
    GL_TEXTURE_WRAP_S,
    GL_TEXTURE_WRAP_T,
    GL_UNSIGNED_BYTE,
    glBindTexture,
    glGenTextures,
    glTexParameteri,
)
from OpenGL.GLU import gluBuild2DMipmaps
from PIL import Image, ImageDraw


def pil_to_gl_texture(image):
    """Загружает изображение Pillow в текстуру OpenGL и возвращает её ID."""
    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert("RGBA")
    img_data = image.tobytes()
    width, height = image.size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

    gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGBA, width, height, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    return tex_id


def create_floor_texture():
    """Текстура мраморного плиточного пола."""
    size = 256
    img = Image.new("RGB", (size, size), (220, 215, 205))
    draw = ImageDraw.Draw(img)

    half = size // 2
    draw.rectangle([0, 0, half, half], fill=(230, 225, 215))
    draw.rectangle([half, half, size, size], fill=(230, 225, 215))
    draw.rectangle([half, 0, size, half], fill=(165, 160, 155))
    draw.rectangle([0, half, half, size], fill=(165, 160, 155))

    rng = random.Random(42)
    for _ in range(25):
        x1, y1 = rng.randint(0, size), rng.randint(0, size)
        x2, y2 = x1 + rng.randint(-60, 60), y1 + rng.randint(-60, 60)
        draw.line([x1, y1, x2, y2], fill=(195, 190, 185), width=1)

    draw.line([0, half, size, half], fill=(120, 115, 110), width=2)
    draw.line([half, 0, half, size], fill=(120, 115, 110), width=2)
    draw.rectangle([0, 0, size - 1, size - 1], outline=(120, 115, 110), width=2)
    return pil_to_gl_texture(img)


def create_wall_texture():
    """Текстура стен музея."""
    size = 256
    img = Image.new("RGB", (size, size), (235, 226, 210))
    draw = ImageDraw.Draw(img)

    rng = random.Random(10)
    for _ in range(300):
        x = rng.randint(0, size - 1)
        y = rng.randint(0, size - 1)
        c = rng.randint(225, 242)
        draw.point((x, y), fill=(c, c - 8, c - 22))

    draw.rectangle([0, size - 30, size, size], fill=(195, 182, 162))
    draw.line([0, size - 30, size, size - 30], fill=(160, 145, 125), width=3)
    return pil_to_gl_texture(img)


def create_marble_texture():
    """Текстура белого мрамора (для колонн и подставок)."""
    size = 256
    img = Image.new("RGB", (size, size), (240, 238, 235))
    draw = ImageDraw.Draw(img)

    rng = random.Random(7)
    for _ in range(40):
        x1, y1 = rng.randint(0, size), rng.randint(0, size)
        x2, y2 = x1 + rng.randint(-80, 80), y1 + rng.randint(-80, 80)
        shade = rng.randint(185, 215)
        draw.line([x1, y1, x2, y2], fill=(shade, shade, shade + 2), width=rng.randint(1, 2))
    return pil_to_gl_texture(img)


def load_texture(filepath):
    """Загружает изображение с диска и превращает его в текстуру OpenGL."""
    img = Image.open(filepath)
    return pil_to_gl_texture(img)


def create_painting_textures():
    """Загружает 3 картины из папки images."""
    base_dir = os.path.join(os.path.dirname(__file__), "images")
    paintings = []

    for i in range(1, 4):
        for ext in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
            path = os.path.join(base_dir, f"painting{i}{ext}")
            if os.path.exists(path):
                paintings.append(load_texture(path))
                break
        else:
            raise FileNotFoundError(
                f"Не найден файл картины painting{i}.(png/jpg) в папке {base_dir}"
            )

    return paintings
