import pygame
import math

SURFACE_COLOUR = (0, 0, 0)          # background + sprite base fill
WIDTH = 1000
HEIGHT = 600
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)                  # constants
GRAVITY = 900                      
FRICTION = 0.05                     

x_vel = 0                   #starting velocities
y_vel = 0                           


class GameSprite(pygame.sprite.Sprite):
    def __init__(self, colour, height, width):
        super().__init__()
        self.image = pygame.Surface([width, height])                        # blank image buffer
        self.image.fill(SURFACE_COLOUR)
        pygame.draw.rect(self.image, colour, pygame.Rect(0, 0, width, height))  # paint
        self.rect = self.image.get_rect()                                   # pos + size


def get_slope_vectors(x, surface_points):
    for i in range(len(surface_points) - 1):
        x1, y1 = surface_points[i]
        x2, y2 = surface_points[i + 1]
        if x1 <= x <= x2:                           # x is in this segment
            dx, dy = x2 - x1, y2 - y1               # segment as a vector
            length = (dx ** 2 + dy ** 2) ** 0.5     # pythagoras
            tangent = (dx / length, dy / length)    
            normal = (tangent[1], -tangent[0])      # rotated 90 deg to point up
            return tangent, normal
    return (1, 0), (0, -1)                          # fallback: flat ground


def get_terrain_y(x, surface_points):
    if x <= surface_points[0][0]:
        return surface_points[0][1]                 # x is before terrain starts
    if x >= surface_points[-1][0]:
        return surface_points[-1][1]                # x is past terrain end
    for i in range(len(surface_points) - 1):
        x1, y1 = surface_points[i]
        x2, y2 = surface_points[i + 1]
        if x1 <= x <= x2:
            t = (x - x1) / (x2 - x1)                # 0 at x1, 1 at x2
            return y1 + t * (y2 - y1)               # linear interpolate between heights
    return surface_points[-1][1]


def generate_wave_terrain(width, step, baseline, amp, wavelength, drift):
    points = []
    for x in range(0, width + step, step):          
        y = baseline + drift * x + amp * math.sin(2 * math.pi * x / wavelength)  # tilt + hills
        points.append((x, y))
    return points                                  


pygame.init()
font = pygame.font.Font(None, 24)                   # sets up font
size = (WIDTH, HEIGHT)
screen = pygame.display.set_mode(size)
pygame.display.set_caption("NEA")
spriteList = pygame.sprite.Group()
player = GameSprite(BLUE, 20, 20)                  
player.rect.x = 0
x_pos = 0                                           # actual x position
x_vel = 250                                         # starting vel (so player doesnt get stuck immediately)
player.rect.y = 0
y_pos = 0
spriteList.add(player)

slopeSurface = generate_wave_terrain(5000, 5, 100, 90, 875, 0.15)   # waveform parameters
terrain_bottom = max(y for _, y in slopeSurface) + HEIGHT           # finds lowest point plus a screen
slope1Points = slopeSurface + [(slopeSurface[-1][0], terrain_bottom), (0, terrain_bottom)]                

on_ground = False
running = True
clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():                # clear queue every frame
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
        if event.type == pygame.QUIT:               # window close button
            running = False

    keys = pygame.key.get_pressed()                 
    holding = keys[pygame.K_SPACE]
    g = GRAVITY * (3 if holding else 1)             # dive mult if space is held (NEEDS TUNING)

    spriteList.update()                            
    dt = min(clock.tick(60) / 1000, 0.05)           # seconds since last frame, capped

    y_vel += g * dt                                 
    y_pos += y_vel * dt                            
    x_pos += x_vel * dt                             # basic physics --> position calcs

    feet_x = x_pos + player.rect.width / 2          # centre, for the tangent
    terrain_y = min(get_terrain_y(x_pos, slopeSurface),
                    get_terrain_y(x_pos + player.rect.width, slopeSurface))  # higher of both corners
    feet_y = y_pos + player.rect.height             # bottom edge
    if feet_y >= terrain_y or (on_ground and holding):
        y_pos = terrain_y - player.rect.height      # snap onto surface
        tangent, normal = get_slope_vectors(feet_x, slopeSurface)
        v_dot_t = x_vel * tangent[0] + y_vel * tangent[1]   # speed along the slope
        v_dot_t = v_dot_t * max(0, 1 - FRICTION * dt)       # shave friction off
        x_vel, y_vel = v_dot_t * tangent[0], v_dot_t * tangent[1]  # redirect along slope
        on_ground = True
    else:
        on_ground = False

    camera_x = x_pos - 300                          # offset, world -> screen
    camera_y = y_pos - 300                          # after collision so it doesn't lag

    player.rect.x = x_pos                           # float -> int, for drawing
    player.rect.y = y_pos

    res_speed = math.sqrt(x_vel**2 + y_vel**2)      # total speed
    direction = math.degrees(math.atan2(-y_vel, x_vel))  # minus flips pygame's y

    screen.fill(SURFACE_COLOUR)                     # clear last frame
    drawn_points = [(px - camera_x, py - camera_y) for px, py in slope1Points]  # rebuilt each frame
    pygame.draw.polygon(screen, RED, drawn_points)
    x_speed_info = font.render(f"X Speed: {x_vel:.1f}", True, BLUE)
    y_speed_info = font.render(f"Y Speed: {y_vel:.1f}", True, BLUE)
    res_speed_info = font.render(f"Res Speed: {res_speed:.1f}", True, BLUE)
    direction_info = font.render(f"Angle: {direction:.1f}", True, BLUE)
    screen.blit(x_speed_info, (880, 32))
    screen.blit(y_speed_info, (880, 54))
    screen.blit(res_speed_info, (861, 10))
    screen.blit(direction_info, (897, 76))          # HUD not camera-adjusted, stays put
    screen.blit(player.image, (player.rect.x - camera_x, player.rect.y - camera_y))   
    # player is
    pygame.display.flip()                           # render finished frame
pygame.quit()