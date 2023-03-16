import math
import random
import os
import time 

from Vector import Vector
import SimpleGUICS2Pygame.simpleguics2pygame as simplegui

WIDTH = 1280
HEIGHT = 720




Character = simplegui.load_image(
    'http://www.cs.rhul.ac.uk/courses/CS1830/sprites/coach_wheel-512.png')
IMG_CENTRE = (256, 256)
IMG_DIMS = (512, 512)

STEP = 1

# Global variables
img_rot = 0


class Wheel:
    def __init__(self, pos, radius=100):
        self.pos = pos
        self.vel = Vector()
        self.radius = 100
        self.colour = 'White'

        self.image = simplegui.load_image("http://www.cs.rhul.ac.uk/courses/CS1830/sprites/coach_wheel-512.png")
        self.image_dims = (512, 512)
        self.image_centre = (256, 256)
        self.dims = (self.radius, self.radius)        

    def draw(self, canvas):
        global img_rot
        canvas.draw_image(self.image, self.image_centre, self.image_dims, self.pos.get_p(), self.dims, img_rot)

    def update(self):
        global img_rot
        self.pos.add(self.vel)
        self.vel.multiply(0.9)

    def on_ground(self):
        if self.pos.get_p()[1] < 671 and self.pos.get_p()[1] > 669:
            return True


class Keyboard:
    def __init__(self):
        self.right = False
        self.left = False
        self.up = False
        self.down = False

    def keyDown(self, key):
        if key == simplegui.KEY_MAP['right']:
            self.right = True
        elif key == simplegui.KEY_MAP['left']:
            self.left = True
        elif key == simplegui.KEY_MAP['space']:
            self.up = True
        elif key == simplegui.KEY_MAP['down']:
            self.down = True

    def keyUp(self, key):
        if key == simplegui.KEY_MAP['right']:
            self.right = False
        elif key == simplegui.KEY_MAP['left']:
            self.left = False
        elif key == simplegui.KEY_MAP['space']:
            self.up = False
        elif key == simplegui.KEY_MAP['down']:
            self.down = False


class Interaction:
    def __init__(self, wheel, keyboard, canvas):
        self.wheel = wheel
        self.keyboard = keyboard
        self.backgrounds = [bg2, bg3]

    def update(self):
        global img_rot

        self.wheel.vel.add(Vector(1, 0))
        img_rot -= STEP

        if self.wheel.on_ground() == True:
            self.movement()
        self.wrapping()
        self.gravity()

    def wrapping(self):
        if self.wheel.pos.get_p()[0] > (WIDTH + (self.wheel.radius * 2)) or self.wheel.pos.get_p()[0] < -self.wheel.radius:
            if self.wheel.vel.x > 0:
                self.wheel.pos = Vector(-self.wheel.radius, self.wheel.pos.get_p()[1])

            elif self.wheel.vel.x < 0:
                self.wheel.pos = Vector((WIDTH + (self.wheel.radius * 2)), self.wheel.pos.get_p()[1])

        elif self.wheel.pos.get_p()[1] > (HEIGHT + (self.wheel.radius * 2)) or self.wheel.pos.get_p()[1] < -self.wheel.radius:
            if self.wheel.vel.y > 0:
                self.wheel.pos = Vector(self.wheel.pos.get_p()[0], -self.wheel.radius)

            elif self.wheel.vel.y < 0:
                self.wheel.pos = Vector(self.wheel.pos.get_p()[0], HEIGHT + (self.wheel.radius * 2))

    def gravity(self):

        if self.wheel.pos.get_p()[1] < HEIGHT - 50:
            self.wheel.vel.add(Vector(0, 2))

        if self.wheel.pos.get_p()[1] > HEIGHT - 50:
            self.wheel.pos.y = 720 - 50
            self.wheel.vel.y = 0

    def movement(self):
        global img_rot

        if self.keyboard.right:
            self.wheel.vel.add(Vector(1, 0))
            img_rot -= STEP
        elif self.keyboard.left:
            self.wheel.vel.add(Vector(-1, 0))
            img_rot += STEP
        elif self.keyboard.up:
            self.wheel.vel.add(Vector(0, -50))

    def parallax(self, canvas):
        if self.backgrounds[0].centre[0] + 640 <= 0:
            self.backgrounds[0].centre = (WIDTH/2 * 3, HEIGHT/2)

        if self.backgrounds[1].centre[0] + 640 <= 0:
            self.backgrounds[1].centre = (WIDTH/2 * 3, HEIGHT/2)
        

        for i in range(0, 2):
            self.backgrounds[i].draw(canvas)





class Background:
    def __init__(self, Link, bg_num):
        self.image = simplegui.load_image(Link)
        self.image_dims = (1280, 720)
        self.image_centre = (self.image_dims[0]/2, self.image_dims[1]/2)
        self.dims = (WIDTH, HEIGHT)
        self.centre = (WIDTH/2 * bg_num, HEIGHT/2)

    def draw(self, canvas):
        canvas.draw_image(self.image, self.image_centre, self.image_dims, self.centre, self.dims)
        self.centre = (self.centre[0] - 5, self.centre[1])

kbd = Keyboard()
wheel = Wheel(Vector(WIDTH/2, HEIGHT-60), 40)
bg = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground.png", 1)
bg2 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(3).png", 3)
bg3 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(2).png", 5)


inter = Interaction(wheel, kbd, bg)


def draw(canvas):
    bg.draw(canvas)
    inter.update()
    inter.parallax(canvas)
    wheel.update()
    wheel.draw(canvas)


frame = simplegui.create_frame('Interactions', WIDTH, HEIGHT)
frame.set_canvas_background('#2C6A6A')
frame.set_draw_handler(draw)
frame.set_keydown_handler(kbd.keyDown)
frame.set_keyup_handler(kbd.keyUp)
frame.start()



