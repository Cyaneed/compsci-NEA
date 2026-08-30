import pygame

COLOUR = (255, 100, 98)        
SURFACE_COLOUR = (0, 0, 0) 
WIDTH = 1000
HEIGHT = 600
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAVITY = 98
BASE_SPEED = 20
DIVE_FORCE = 196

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

pygame.init()
size = (WIDTH, HEIGHT)
screen = pygame.display.set_mode(size)
pygame.display.set_caption("NEA")
spriteList = pygame.sprite.Group()
player = GameSprite(BLUE, 20, 20)
player.rect.x = 500
x_pos = 500
player.rect.y = 300 
y_pos = 300
spriteList.add(player)

slopeSurface = [(0, 0), (1000, 600)]
slope1Points = slopeSurface + [(0, 600)]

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

    spriteList.update()
    dt = clock.tick(60) / 1000
    y_vel += GRAVITY * dt
    y_pos += y_vel * dt
    player.rect.y = y_pos
    
    if not on_ground:
        x_vel = BASE_SPEED
    x_pos += x_vel * dt

    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        y_vel += DIVE_FORCE * dt

 
    feet_x = x_pos + player.rect.width / 2
    terrain_y = get_terrain_y(feet_x, slopeSurface)
    feet_y = y_pos + player.rect.height
    if feet_y >= terrain_y:
        y_pos = terrain_y - player.rect.height
        tangent, normal = get_slope_vectors(feet_x, slopeSurface)
        v_dot_t = x_vel * tangent[0] + y_vel * tangent[1]
        x_vel, y_vel = v_dot_t * tangent[0], v_dot_t * tangent[1]
        on_ground = True
    else:
        on_ground = False

    player.rect.x = x_pos
    player.rect.y = y_pos   


    screen.fill(SURFACE_COLOUR)
    spriteList.draw(screen)
    pygame.draw.polygon(screen, RED, slope1Points)
    pygame.display.flip()
pygame.quit()
    