from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18
from OpenGL.GLU import *
import math
import random
import sys
import time

window_width, window_height = 1200, 700
paddle_width, paddle_height = 150, 20
paddle_x = window_width / 2 - paddle_width / 2
paddle_y = 50
game_status = 0  # 0: menu, 1: running, 2: game over

ball_lives = 3
ball_radius = 12
ball_x = window_width / 2
ball_y = paddle_y + paddle_height + ball_radius + 5
ball_type = 'regular'
ball_colors = {
    'regular': (0.7, 0.7, 0.7),
    'fire': (1.0, 0.45, 0.0),
    'straight': (0.0, 0.6, 1.0)
}
ball_speeds = {
    'regular': 0.2,
    'fire': 0.2,
    'straight': 0.2
}
ball_dx = ball_speeds['regular'] * 0.7
ball_dy = ball_speeds['regular'] * 0.7
fire_effects = []

block_rows = 5
block_columns = 10
block_width = 100
block_height = 30
block_padding = 10
block_offset_top = 550
block_offset_left = 50
blocks = []

for row in range(block_rows):
    for col in range(block_columns):
        x = block_offset_left + col * (block_width + block_padding)
        y = block_offset_top - row * (block_height + block_padding)
        blocks.append({
            'x': x,
            'y': y,
            'width': block_width,
            'height': block_height,
            'visible': True,
            'color': (0.2 + 0.15 * row, 0.4 + 0.1 * col / block_columns, 0.9 - 0.1 * row)
        })


def showScreen():
    """
    Display function to render the game scene:
    - Clears the screen and sets up the camera.
    - Draws the blocks, paddle, ball, and HUD.
    """
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0.0, window_width, 0.0, window_height)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)



    if game_status == 0:
        draw_menu()
    else:
        draw_blocks()
        draw_paddle()
        draw_ball()
        draw_fire_effects()
        draw_hud()

    glutSwapBuffers()


def draw_circle(x, y, radius, segments=24):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for i in range(segments + 1):
        angle = 2 * math.pi * i / segments
        glVertex2f(x + math.cos(angle) * radius, y + math.sin(angle) * radius)
    glEnd()


def draw_ball():
    # if ball_type == 'fire':
    #     draw_fire_glow()
    color = ball_colors.get(ball_type, (0.7, 0.7, 0.7))
    glColor3f(*color)
    draw_circle(ball_x, ball_y, ball_radius)


def draw_fire_glow():
    glColor4f(1.0, 0.5, 0.0, 0.25)
    draw_circle(ball_x, ball_y, ball_radius + 6, segments=16)
    glColor4f(1.0, 0.6, 0.0, 0.45)
    draw_circle(ball_x, ball_y, ball_radius + 3, segments=16)


def draw_fire_effects():
    alive_effects = []
    for effect in fire_effects:
        age = effect['age'] + 1
        if age >= effect['duration']:
            continue
        effect['age'] = age
        intensity = 1.0 - age / effect['duration']
        glColor4f(1.0, 0.8, 0.0, intensity)
        draw_circle(effect['x'], effect['y'], effect['size'] * intensity, segments=10)
        alive_effects.append(effect)
    fire_effects[:] = alive_effects


def draw_text(x, y, text):
    glColor3f(1.0, 1.0, 1.0)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))


def draw_hud():
    draw_text(20, window_height - 30, f"Lives: {ball_lives}")
    if ball_lives <= 0:
        draw_text(window_width / 2 - 80, window_height / 2, "Game Over")
        draw_text(window_width / 2 - 105, window_height / 2 - 30, "Press R to restart")
        draw_text(window_width / 2 - 200, window_height / 2 - 30, "Press Q to quit")


def draw_menu():
    draw_text(window_width / 2 - 50, window_height / 2 + 30, "DX Ball")
    draw_text(window_width / 2 - 90, window_height / 2, "Press P/Left Click to Play")
    draw_text(window_width / 2 - 90, window_height / 2 - 30, "Press Q/Right Click to Quit")


def draw_rectangle(x, y, width, height):
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + width, y)
    glVertex2f(x + width, y + height)
    glVertex2f(x, y + height)
    glEnd()


def draw_paddle():
    glColor3f(1.0, 1.0, 1.0)
    draw_rectangle(paddle_x, paddle_y, paddle_width, paddle_height)


def draw_blocks():
    for block in blocks:
        if not block['visible']:
            continue
        r, g, b = block['color']
        glColor3f(r, g, b)
        draw_rectangle(block['x'], block['y'], block['width'], block['height'])


def add_fire_effect(x, y):
    for i in range(4):
        fire_effects.append({
            'x': x + random.uniform(-6, 6),
            'y': y + random.uniform(-6, 6),
            'size': random.uniform(4, 8),
            'age': 0,
            'duration': 200
        })


def set_ball_direction(offset):
    global ball_dx, ball_dy
    speed = ball_speeds.get(ball_type, 4.0)
    max_angle = math.radians(60)
    angle = offset * max_angle
    ball_dx = speed * math.sin(angle)
    ball_dy = abs(speed * math.cos(angle))


def reset_ball():
    global ball_x, ball_y, ball_dx, ball_dy
    ball_x = window_width / 2
    ball_y = paddle_y + paddle_height + ball_radius + 5
    if ball_type == 'straight':
        ball_dx = 0.0
        ball_dy = ball_speeds['straight']
    else:
        direction = random.choice([-1, 1])
        ball_dx = ball_speeds[ball_type] * 0.7 * direction
        ball_dy = ball_speeds[ball_type] * 0.7


def reset_game():
    global ball_lives, ball_type, ball_dx, ball_dy
    for block in blocks:
        block['visible'] = True
    ball_lives = 3
    ball_type = 'regular'
    reset_ball()


def update_ball():
    global ball_x, ball_y, ball_dx, ball_dy, ball_lives
    if ball_lives <= 0:
        return
    ball_x += ball_dx
    ball_y += ball_dy

    if ball_x - ball_radius < 0:
        ball_x = ball_radius
        ball_dx = abs(ball_dx)
    elif ball_x + ball_radius > window_width:
        ball_x = window_width - ball_radius
        ball_dx = -abs(ball_dx)

    if ball_y + ball_radius > window_height:
        ball_y = window_height - ball_radius
        ball_dy = -abs(ball_dy)

    if ball_y - ball_radius < 0:
        ball_lives -= 1
        if ball_lives > 0:
            reset_ball()
        else:
            ball_dx = 0.0
            ball_dy = 0.0
        return

    if ball_x + ball_radius >= paddle_x and ball_x - ball_radius <= paddle_x + paddle_width:
        if ball_y - ball_radius <= paddle_y + paddle_height and ball_y > paddle_y:
            ball_y = paddle_y + paddle_height + ball_radius
            if ball_type == 'straight':
                ball_dx = 0.0
                ball_dy = ball_speeds['straight']
            else:
                offset = (ball_x - (paddle_x + paddle_width / 2)) / (paddle_width / 2)
                offset = max(-1.0, min(offset, 1.0))
                set_ball_direction(offset)

    for block in blocks:
        if not block['visible']:
            continue
        bx, by = block['x'], block['y']
        bw, bh = block['width'], block['height']
        if (ball_x + ball_radius > bx and ball_x - ball_radius < bx + bw and
                ball_y + ball_radius > by and ball_y - ball_radius < by + bh):
            block['visible'] = False
            if ball_type == 'fire':
                add_fire_effect(bx + bw / 2, by + bh / 2)
                add_fire_effect(ball_x, ball_y)
            if ball_type != 'straight':
                ball_dy = -ball_dy
            ball_y += ball_dy
            break


def clamp_paddle_x():
    global paddle_x
    paddle_x = max(0, min(paddle_x, window_width - paddle_width))


def reshape(width, height):
    global window_width, window_height
    if height == 0:
        height = 1
    window_width, window_height = width, height
    glViewport(0, 0, width, height)
    clamp_paddle_x()


def keyboardListener(key, x, y):
    global paddle_x, ball_type, ball_dx, ball_dy, game_status
    key = key.decode('utf-8') if isinstance(key, bytes) else key
    if game_status == 0:
        if key.lower() == 'p':
            reset_game()
            game_status = 1
        elif key.lower() == 'q':
            sys.exit(0)
    else:
        if key.lower() == 'a':
            paddle_x -= 60
        elif key.lower() == 'd':
            paddle_x += 60
        elif key == '1':
            ball_type = 'regular'
            ball_dx = ball_speeds['regular'] * 0.7
            ball_dy = ball_speeds['regular'] * 0.7
        elif key == '2':
            ball_type = 'fire'
            ball_dx = ball_speeds['fire'] * 0.7
            ball_dy = ball_speeds['fire'] * 0.7
        elif key == '3':
            ball_type = 'straight'
            ball_dx = 0.0
            ball_dy = ball_speeds['straight']
        elif key.lower() == 'r':
            reset_game()
            game_status = 1
    clamp_paddle_x()
    glutPostRedisplay()


def specialKeyListener(key, x, y):
    global paddle_x
    if key == GLUT_KEY_LEFT:
        paddle_x -= 60
    elif key == GLUT_KEY_RIGHT:
        paddle_x += 60
    clamp_paddle_x()
    glutPostRedisplay()


def mouseListener(button, state, x, y):
    global game_status
    if game_status == 0:
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            reset_game()
            game_status = 1
        if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
            sys.exit(0)

def idle():
    if game_status == 1:
        update_ball()
    glutPostRedisplay()


glutInit()
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH)
glutInitWindowSize(window_width, window_height)  # window size
glutInitWindowPosition(0, 0)
wind = glutCreateWindow(b"DX Ball")  # window name

glEnable(GL_BLEND)
glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

glutDisplayFunc(showScreen)
glutReshapeFunc(reshape)
glutKeyboardFunc(keyboardListener)
glutSpecialFunc(specialKeyListener)
glutMouseFunc(mouseListener)
glutIdleFunc(idle)

glutMainLoop()