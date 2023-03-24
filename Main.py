import random
import time 

from Vector import Vector
import SimpleGUICS2Pygame.simpleguics2pygame as simplegui

WIDTH = 1280
HEIGHT = 720



# Global variables
STEP = -0.075

img_rot = 0
spawn_height = 470
running = False
time = 0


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
        self.framerate = 4

        self.current_animation = 5
        self.frame_amount = 7

        self.recently_jumped = False


    def draw(self, canvas):
        global img_rot
        canvas.draw_image(self.image, self.center_source, self.frame_dims, self.pos.get_p(), self.final_dims)

    def update(self):
        global img_rot
        self.sprite_check()
        self.pos.add(self.vel)
        self.vel.multiply(0.9)

    def on_ground(self):
        #print(self.pos.get_p()[1])
        
        if self.pos.get_p()[1] < 470 + 1 and self.pos.get_p()[1] > 470 - 1 :
            return True

        
    def sprite_check(self):

        if Clock.time % self.framerate == 0:
            self.center_source = (((self.frame_dims[0] * self.frame_index[0]) + self.frame_center[0]), ((self.frame_dims[1] * self.frame_index[1]) + self.frame_center[1]))
            

            if self.frame_index[0] < self.frame_amount:
                self.frame_index[0] += 1

            elif self.frame_index[1] == self.frame_amount:
                self.frame_index[1] = 0
                
            elif self.frame_index[0] == self.frame_amount:
                #print(self.frame_index)
                self.frame_index[0] = 0
                self.frame_index[1] = self.current_animation 
        
        Clock.tick()

    def bottom(self):
        return self.pos + Vector(0, 30)
    
    def top(self):
        return self.pos - Vector(0, 30)

class Platform:
    def __init__(self, y, xstart, xend):
        self.y = y
        
        self.xorigin_start = xstart
        self.xorigin_end = xend
        self.xstart = xstart
        self.xend = xend

        self.platformwidth = xend - xstart
        self.width = 10
        self.color = "White"
        self.top = 0
        self.bottom = 0
         
        self.in_collision = set()
    
    def draw(self, canvas):
        self.xstart -= 10
        self.xend -= 10

        self.top = self.y - self.width / 2 # y is the central line through the platform
        self.bottom = self.y + self.width / 2

        canvas.draw_line((self.xstart, self.y),(self.xend, self.y),self.width,self.color)

    def end_platform(self):
        if self.xend <= random.randint(-100000, 0):
            self.xstart = WIDTH
            self.xend = WIDTH + self.platformwidth + random.randint(-20, 20)

            self.y = random.randint(300, 400)

    def hit(self, player):
        return player.bottom().y > self.top and player.top().y < self.bottom and self.xstart < player.bottom().x and player.bottom().x < self.xend
    
    def interact_player(self, player):
        if self.hit(player):
            if player not in self.in_collision:
                self.in_collision.add(player)
                
                if player.vel.y >= 0: # If the player has landed
                    player.vel.y = 0
                    player.pos.y = self.top - 30
                    return True
                else:
                    # Player has hit the bottom
                    player.vel.y = 0
        else:
            self.in_collision.discard(player)
        return False

class Keyboard:
    def __init__(self):
        self.right = False
        self.left = False
        self.up = False
        self.down = False

    def keyDown(self, key):
        if key == simplegui.KEY_MAP['right'] or key == simplegui.KEY_MAP['d']:
            self.right = True
        elif key == simplegui.KEY_MAP['left'] or key == simplegui.KEY_MAP['a']:
            self.left = True
        elif key == simplegui.KEY_MAP['space']:
            self.up = True
        elif key == simplegui.KEY_MAP['down']:
            self.down = True

    def keyUp(self, key):
        if key == simplegui.KEY_MAP['right'] or key == simplegui.KEY_MAP['d']:
            self.right = False
        elif key == simplegui.KEY_MAP['left'] or key == simplegui.KEY_MAP['a']:
            self.left = False
        elif key == simplegui.KEY_MAP['space']:
            self.up = False
        elif key == simplegui.KEY_MAP['down']:
            self.down = False

class Interaction:
    def __init__(self, player, keyboard, canvas, platforms):
        self.player = player
        self.keyboard = keyboard
        self.backgrounds = [bg2, bg3]
        self.platforms = platforms

    def update(self):
        global img_rot

        global on_platform
        on_platform = False


        self.wrapping()

        for platform in self.platforms: 
            on_platform |= platform.interact_player(self.player)
            platform.interact_player(player)
            

       
        self.movement()

        if on_platform != True:
            self.gravity()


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
        elif self.keyboard.up and (on_platform == True or player.on_ground() == True):
            self.player.vel.add(Vector(0, -30))
            player.recently_jumped = True

    def parallax(self, canvas):
        
        if self.backgrounds[0].centre[0] + 640 <= 0:
            self.backgrounds[0].centre = (WIDTH/2 * 3, HEIGHT/2)

        if self.backgrounds[1].centre[0] + 640 <= 0:
            self.backgrounds[1].centre = (WIDTH/2 * 3, HEIGHT/2)
        

        for i in range(0, 2):
            self.backgrounds[i].draw(canvas)

    def platfrom_spawn(self, canvas):

        for platform in self.platforms:
            platform.draw(canvas)
            platform.end_platform()

            #if platform.hit(player) == True:
                #print(self.platforms.index(platform))

class Background:
    def __init__(self, Link, bg_num):
        self.image = simplegui.load_image(Link)
        self.image_dims = (1280, 720)
        self.image_centre = (self.image_dims[0]/2, self.image_dims[1]/2)
        self.final_dims = (WIDTH, HEIGHT)
        self.centre = (WIDTH/2 * bg_num, HEIGHT/2)

    def draw(self, canvas):
        canvas.draw_image(self.image, self.image_centre, self.image_dims, self.centre, self.final_dims)
        canvas.draw_line((0, 505), (WIDTH - 1, 505), 10, "White")
        self.centre = (self.centre[0] - 5, self.centre[1])

class Menu: 
    def __init__(self,Link):
        self.image = simplegui.load_image(Link)
        self.image_dims = (1304, 744)
        self.image_centre = (self.image_dims[0]/2, self.image_dims[1]/2)
        self.final_dims = (WIDTH, HEIGHT)
        self.centre = (WIDTH/2, HEIGHT/2)

    def draw(self, canvas):
        canvas.draw_image(self.image, self.image_centre, self.image_dims, self.centre, self.final_dims)
                  
class mouse():
    def __init__(self):
        self.pos = None

    def Change_Click_Position(self, Pos):
        global running
        if running == False:
            self.pos = Pos
            self.Click_Function()
            self.pos = None

    def Click_Function(self):
        global running

        if self.pos[0] < 792 and self.pos[0] > 458:
            
            if self.pos[1] > 310 and self.pos[1] < 380:
                running = True
                timer.start() 

                sound.set_volume(0.5) 
                sound.play()
        
        if self.pos[0] < 792 and self.pos[0] > 458: 
            if self.pos[1] > 410 and self.pos[1] < 480: 
                frame.stop()

class Obstacle:
    def __init__(self, x):
        self.y = 505
        self.OBSTACLE_WIDTH = 70
        self.OBSTACLE_HEIGHT = 70
        self.bottomLeft = [x, self.y]
        self.triangleTop = [(x + (self.OBSTACLE_WIDTH/2)), self.y - self.OBSTACLE_HEIGHT]
        self.bottomRight = [x + self.OBSTACLE_WIDTH, self.y]
        

        self.vel = [-5, 0]
   
    def draw(self, canvas):
        canvas.draw_polygon([self.bottomLeft,
                            self.triangleTop,
                            self.bottomRight],
                            fill_color="Red", line_color="Black", line_width=5)
   
    def update(self):
        self.hit()

        self.bottomLeft[0] += self.vel[0]
        self.triangleTop[0] += self.vel[0]
        self.bottomRight[0] += self.vel[0]
       
        if self.bottomRight[0] < -5:
            self.bottomLeft = [WIDTH, self.y]
            self.triangleTop = [WIDTH + self.OBSTACLE_WIDTH/2, self.y - self.OBSTACLE_HEIGHT]
            self.bottomRight = [WIDTH + self.OBSTACLE_WIDTH, self.y]

    def hit(self):
        player_x = player.pos.get_p()[0]
        player_y = player.pos.get_p()[1]
        leniency = 60 #70 precise

        if (player_x >= self.bottomLeft[0] and player_x <= self.bottomRight[0] and player_y >= (self.y - self.OBSTACLE_HEIGHT)):
            if (player_x - self.bottomLeft[0] <= 35) and player_y + leniency >= self.y - ((player_x - self.bottomLeft[0]) * 2):
                return True
            elif (player_x - self.bottomLeft[0] > 35) and player_y + leniency >= self.y - ((self.bottomRight[0] - player_x) * 2):
                return True
            else:
                return False
        else:
            return False

kbd = Keyboard() 
Mouse = mouse()
player = Player(Vector(WIDTH/2 -300, HEIGHT - 260), 40) #340, 460
Menu1 = Menu("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/Menu.png")
bg = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground.png", 1)
bg2 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(3).png", 3)
bg3 = Background("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/SpaceBackground(2).png", 5)
ob = Obstacle(WIDTH)
ob2 = Obstacle(WIDTH + random.randint(220, 320))
ob3 = Obstacle(WIDTH + random.randint(860, 960))
ob4 = Obstacle(WIDTH + random.randint(1820, 1920))  
objects = [ob, ob2, ob3, ob4]

p2 = Platform(505, 500, 700)
p3 = Platform(505, 500, 700)
p4 = Platform(505, 500, 700)
Clock = Clock()

inter = Interaction(player, kbd, bg, [p2, p3, p4])

def draw(canvas):
    if running == False:
        Menu1.draw(canvas)

    elif running == True:
        
        bg.draw(canvas)
        inter.update()
        inter.parallax(canvas)
        player.update()
        player.draw(canvas)
        inter.platfrom_spawn(canvas)
        canvas.draw_text(f"Current time: {str(time)}s", (Vector(20, 40)).get_p(), 50, "White")
        canvas.draw_text(f"Best time: {str(time)}s*", (Vector(20, 90)).get_p(), 50, "White")
        
        for objectsElement in objects:
            objectsElement.draw(canvas)
            objectsElement.update()
            
            collisionCheck = objectsElement.hit()
            if collisionCheck == True:
                print("Collision")

def timer_handler():
    global time

    time += 1
    pass    


timer = simplegui.create_timer(1000, timer_handler)
sound = simplegui.load_sound("https://www.cs.rhul.ac.uk/home/zlac231/CS1821-Game/Music.ogg")


frame = simplegui.create_frame('Interactions', WIDTH, HEIGHT)
frame.set_canvas_background('#2C6A6A')
frame.set_draw_handler(draw)
frame.set_keydown_handler(kbd.keyDown)
frame.set_keyup_handler(kbd.keyUp)
frame.set_mouseclick_handler(Mouse.Change_Click_Position)
frame.start()
