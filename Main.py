import math
import random
import os
import time 

from Vector import Vector
import SimpleGUICS2Pygame.simpleguics2pygame as simplegui

WIDTH = 1280
HEIGHT = 720
OBSTACLE_WIDTH = 70
OBSTACLE_HEIGHT = 70
BOTTOM_LEFT = [WIDTH, 505]
TRIANGLE_TOP = [((WIDTH + WIDTH + OBSTACLE_WIDTH)/2), 505 - OBSTACLE_HEIGHT]
BOTTOM_RIGHT = [WIDTH + OBSTACLE_WIDTH, 505]

# Global variables
STEP = -0.075
img_rot = 0
spawn_height = 470

class Clock():
    # Keeps a running value of the current tick
    def __init__(self):
        self.time = 0

    def tick(self):
        self.time += 1

    def transition(self, frame_duration):
        return True

class Player:
    def __init__(self, pos, radius=100):
        self.pos = pos
        self.vel = Vector()
        self.radius = 100
        self.colour = 'White'

        # Loading the image and its image dimentions
        self.image = simplegui.load_image("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/spritesheet.png")
        self.final_dims = (self.radius, self.radius)
        self.dims = (482, 300)      

        # Attributes for the spritesheet
        self.Rows = 6
        self.Columns = 10 
        
        self.frame_dims = ((self.dims[0]/self.Columns), (self.dims[1]/ self.Rows))
        self.frame_center = ((self.frame_dims[0]/2), (self.frame_dims[1]/2))
        self.frame_index = [0,5]

    def draw(self, canvas):
        #global img_rot
        canvas.draw_image(self.image, self.center_source, self.frame_dims, self.pos.get_p(), self.final_dims)

    def update(self):
        #global img_rot
        self.sprite_check()
        self.pos.add(self.vel)
        self.vel.multiply(0.9)

    def on_ground(self):
        if self.pos.get_p()[1] < spawn_height + 1 and self.pos.get_p()[1] > spawn_height - 1:
            return True
        
    def sprite_check(self):
        if Clock.time % 5 == 0:
            self.center_source = (((self.frame_dims[0] * self.frame_index[0]) + self.frame_center[0]), ((self.frame_dims[1] * self.frame_index[1]) + self.frame_center[1]))

            if self.frame_index[0] < 7:
                self.frame_index[0] += 1

            elif self.frame_index[1] == 7:
                self.frame_index[1] = 0
                
            elif self.frame_index[0] == 7:
                print(self.frame_index)
                self.frame_index[0] = 0
                self.frame_index[1] = 5 
        
        Clock.tick()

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
    def __init__(self, player, keyboard, canvas):
        self.player = player
        self.keyboard = keyboard
        self.backgrounds = [bg2, bg3]

        #Daz 23/03/2023
        #self.floor_height = HEIGHT - 50 

    def update(self):
        global img_rot

        img_rot -= STEP

        if self.player.on_ground() == True:
            self.movement()
        self.wrapping()
        self.gravity()
        
    """
    Daz 23/03/2023
    def draw_floor(self, canvas):
       floor_pos = (self.player.pos.x, self.floor_height)
       floor_width = WIDTH - self.player.pos.x
       floor_height = 50
    """


    def wrapping(self):
        if self.player.pos.get_p()[0] > (WIDTH + (self.player.radius * 2)) or self.player.pos.get_p()[0] < -self.player.radius:
            if self.player.vel.x > 0:
                self.player.pos = Vector(-self.player.radius, self.player.pos.get_p()[1])

            elif self.player.vel.x < 0:
                self.player.pos = Vector((WIDTH + (self.player.radius * 2)), self.player.pos.get_p()[1])

        elif self.player.pos.get_p()[1] > (HEIGHT + (self.player.radius * 2)) or self.player.pos.get_p()[1] < -self.player.radius:
            if self.player.vel.y > 0:
                self.player.pos = Vector(self.player.pos.get_p()[0], -self.player.radius)

            elif self.player.vel.y < 0:
                self.player.pos = Vector(self.player.pos.get_p()[0], HEIGHT + (self.player.radius * 2))

    def gravity(self):

        if self.player.pos.get_p()[1] < HEIGHT - 250:
            self.player.vel.add(Vector(0, 1))

        if self.player.pos.get_p()[1] > HEIGHT - 250:
            self.player.pos.y = HEIGHT - 250
            self.player.vel.y = 0

    def movement(self):
        global img_rot

        if self.keyboard.right:
            self.player.vel.add(Vector(1, 0))
            img_rot -= STEP
        elif self.keyboard.left:
            self.player.vel.add(Vector(-1, 0))
            img_rot += STEP
        elif self.keyboard.up:
            self.player.vel.add(Vector(0, -30))

    def parallax(self, canvas):
        if self.backgrounds[0].centre[0] + 640 <= 0:
            self.backgrounds[0].centre = (WIDTH/2 * 3, HEIGHT/2)

        if self.backgrounds[1].centre[0] + 640 <= 0:
            self.backgrounds[1].centre = (WIDTH/2 * 3, HEIGHT/2)
        

        for i in range(0, 2):
            self.backgrounds[i].draw(canvas)

class Obstacle:
    def __init__(self, bottomLeftArg, triangleTopArg, bottomRightArg):
        self.bottomLeft = bottomLeftArg
        self.triangleTop = triangleTopArg
        self.bottomRight = bottomRightArg

        self.vel = [-5, 0]
    
    def draw(self, canvas):
        canvas.draw_polygon([self.bottomLeft, 
                            self.triangleTop,
                            self.bottomRight], 
                            fill_color="Red", line_color="Black", line_width=5)

        """
        canvas.draw_polygon([(self.pos[0], self.pos[1] + OBSTACLE_HEIGHT),
                             (self.pos[0] + OBSTACLE_WIDTH, self.pos[1] + OBSTACLE_HEIGHT),
                             (self.pos[0] + OBSTACLE_WIDTH/2, self.pos[1])],
                            1, 'White', 'White')
        """
    
    def update(self):
        self.bottomLeft[0] += self.vel[0]
        self.triangleTop[0] += self.vel[0]
        self.bottomRight[0] += self.vel[0]
        
        if self.bottomRight[0] < -5:
            self.bottomLeft = BOTTOM_LEFT
            self.triangleTop = TRIANGLE_TOP
            self.bottomRight = BOTTOM_RIGHT

class Background:
    def __init__(self, Link, bg_num):
        self.image = simplegui.load_image(Link)
        self.image_dims = (1280, 720)
        self.image_centre = (self.image_dims[0]/2, self.image_dims[1]/2)
        self.final_dims = (WIDTH, HEIGHT)
        self.centre = (WIDTH/2 * bg_num, HEIGHT/2)

    def draw(self, canvas):
        canvas.draw_image(self.image, self.image_centre, self.image_dims, self.centre, self.final_dims)
        canvas.draw_line((0, 505), (WIDTH - 1, 505), 10, "Black")
        self.centre = (self.centre[0] - 5, self.centre[1])

kbd = Keyboard()
player = Player(Vector(WIDTH/2 - 300, HEIGHT - 260), 40)
bg = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground.png", 1)
bg2 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(3).png", 3)
bg3 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(2).png", 5)
ob = Obstacle(BOTTOM_LEFT, TRIANGLE_TOP, BOTTOM_RIGHT)
#ob2 = Obstacle()

Clock = Clock()

inter = Interaction(player, kbd, bg)

def draw(canvas):
    bg.draw(canvas)
    inter.update()
    inter.parallax(canvas)
    player.update()
    player.draw(canvas)
    ob.draw(canvas)
    #ob2.draw(canvas)
    ob.update()
    #ob2.update()

    print(player.pos.y)


frame = simplegui.create_frame('Interactions', WIDTH, HEIGHT)
frame.set_canvas_background('#2C6A6A')
frame.set_draw_handler(draw)
frame.set_keydown_handler(kbd.keyDown)
frame.set_keyup_handler(kbd.keyUp)
frame.start()
