import pygame
import math
        
SURFACE_COLOUR = (0, 0, 0) 
WIDTH = 1000
HEIGHT = 600
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAVITY = 98
FRICTION = 0.5

x_vel = 0
y_vel = 0


class GameSprite(pygame.sprite.Sprite):
    def __init__(self, colour, height, width):
        super().__init__()
        self.image = pygame.Surface([width, height])
        self.image.fill(SURFACE_COLOUR)
        pygame.draw.rect(self.image, colour, pygame.Rect(0, 0, width, height))
        self.rect = self.image.get_rect()

def get_slope_vectors(x, surface_points):
    for i in range(len(surface_points) - 1):
        x1, y1 = surface_points[i]
        x2, y2 = surface_points[i + 1]
        if x1 <= x <= x2:
            dx, dy = x2 - x1, y2 - y1
            length = (dx ** 2 + dy ** 2) ** 0.5
            tangent = (dx / length, dy / length)
            normal = (tangent[1], -tangent[0])
            return tangent, normal
    return (1,0), (0, -1)

def get_terrain_y(x, surface_points):
    if x <= surface_points[0][0]:
        return surface_points[0][1]
    if x >= surface_points[-1][0]:
        return surface_points[-1][1]
    for i in range(len(surface_points) - 1):
        x1, y1 = surface_points[i]
        x2, y2 = surface_points[i + 1]
        if x1 <= x <= x2:
            t = (x - x1) / (x2 - x1)
            return y1 + t * (y2 - y1)
    return surface_points[-1][1]

def generate_wave_terrain(width, step, baseline, amp, wavelength, drift):
    points = []
    for x in range(0, width + step, step):
        y = baseline + drift * x + amp * math.sin(2 * math.pi * x / wavelength)
        points.append((x, y))
    return points

pygame.init()
font = pygame.font.Font(None, 24)
size = (WIDTH, HEIGHT)
screen = pygame.display.set_mode(size)
pygame.display.set_caption("NEA")
spriteList = pygame.sprite.Group()
player = GameSprite(BLUE, 20, 20)
player.rect.x = 0
x_pos = 0
player.rect.y = 0 
y_pos = 0
spriteList.add(player)

slopeSurface = generate_wave_terrain(5000, 10, 100, 10, 200, 0.4)
terrain_bottom = max(y for _, y in slopeSurface) + HEIGHT
slope1Points = slopeSurface + [(slopeSurface[-1][0], terrain_bottom), (0, terrain_bottom)]

on_ground = False
running = True
clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    holding = keys[pygame.K_SPACE]
    g = GRAVITY * (3 if holding else 1)   #dive mult (NEEDS TUNING)

    spriteList.update()
    dt = clock.tick(60) / 1000
    y_vel += g * dt
    y_pos += y_vel * dt   
    x_pos += x_vel * dt
    camera_x = x_pos - 300
    camera_y = y_pos - 300

    feet_x = x_pos + player.rect.width / 2
    terrain_y = get_terrain_y(feet_x, slopeSurface)
    feet_y = y_pos + player.rect.height
    if feet_y >= terrain_y or (on_ground and holding):
        y_pos = terrain_y - player.rect.height
        tangent, normal = get_slope_vectors(feet_x, slopeSurface)
        v_dot_t = x_vel * tangent[0] + y_vel * tangent[1]
        v_dot_t = v_dot_t * max(0,1 - FRICTION * dt)
        x_vel, y_vel = v_dot_t * tangent[0], v_dot_t * tangent[1]
        on_ground = True
    else:
        on_ground = False

    player.rect.x = x_pos
    player.rect.y = y_pos   

    res_speed = math.sqrt(x_vel**2 + y_vel**2)
    direction = math.degrees(math.atan2(-y_vel, x_vel))

    screen.fill(SURFACE_COLOUR)
    drawn_points = [(px - camera_x, py - camera_y) for px, py in slope1Points]
    pygame.draw.polygon(screen, RED, drawn_points)
    x_speed_info=font.render(f"X Speed: {x_vel:.1f}", True, BLUE)
    y_speed_info=font.render(f"Y Speed: {y_vel:.1f}", True, BLUE)
    res_speed_info=font.render(f"Res Speed: {res_speed:.1f}", True, BLUE)
    direction_info=font.render(f"Angle: {direction:.1f}", True, BLUE)
    screen.blit(x_speed_info, (880, 32))
    screen.blit(y_speed_info, (880, 54))
    screen.blit(res_speed_info, (861, 10))
    screen.blit(direction_info, (897, 76))
    screen.blit(player.image, (player.rect.x, player.rect.y - camera_y))
    pygame.display.flip()
pygame.quit()
    