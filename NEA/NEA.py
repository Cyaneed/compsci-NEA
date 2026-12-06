import pygame
import math

SURFACE_COLOUR = (0, 0, 0)          # colours
MENU_COLOUR = (25, 25, 30)                 
ACCENT = (235, 80, 80)
TEXT_COLOUR = (240, 240, 240)
OUTLINE = (170, 170, 170)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
WIDTH = 1000                        # constants
HEIGHT = 600                  
GRAVITY = 900                      
FRICTION = 0.05    
                        
TERRAIN_SETTINGS = {
    "Easy": (40, 1000, 0.3),
    "Medium": (60, 875, 0.45),
    "Hard": (90, 700, 0.85)
}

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

class Button:
    
    def __init__(self, text, centre_y, width=240, height=46):
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (WIDTH // 2, centre_y)  #so buttons are centred horizontally

    def draw(self, surface, font, selected):
        if selected:
            pygame.draw.rect(surface, ACCENT, self.rect, border_radius=6)  # highlight if selected
        else:
            pygame.draw.rect(surface, OUTLINE, self.rect, width=2, border_radius=6)  # outline if not selected
        label = font.render(self.text, True, TEXT_COLOUR)
        surface.blit(label, label.get_rect(center=self.rect.center))  # draw text centered in button

class Screen:
    name = "SCREEN"

    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self, surface):
        pass

class MenuScreen(Screen):
    def __init__(self, game, title, labels, first_y=260, gap=64):
        super().__init__(game)
        self.title = title
        self.buttons = [Button(label, first_y + i * gap) for i, label in enumerate(labels)]
        self.selected = 0                     # first button is main action

    def on_button(self, text):
        pass                                        # to be overridden in subclasses

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.on_button(self.buttons[self.selected].text)
        elif event.type == pygame.MOUSEMOTION:
            for i, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    self.on_button(button.text)

    def render(self, surface):
        surface.fill(MENU_COLOUR)
        heading = self.game.title_font.render(self.title, True, TEXT_COLOUR)
        surface.blit(heading, heading.get_rect(center=(WIDTH // 2, 140)))
        for i, button in enumerate(self.buttons):
            button.draw(surface, self.game.button_font, i == self.selected) 

class MainMenuScreen(MenuScreen):
    name = "MENU"

    def __init__(self, game):
        super().__init__(game, "Resultant", ["Play", "Leaderboard", "Settings", "Quit"])

    def on_button(self, text):
        if text == "Play":
            self.game.set_screen(PlayingScreen(self.game))
        elif text == "Leaderboard":
            self.game.set_screen(LeaderboardScreen(self.game))
        elif text == "Settings":
            self.game.set_screen(SettingsScreen(self.game))
        elif text == "Quit":
            self.game.running = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.running = False                   # esc on the main menu quits game
        else:
            super().handle_event(event)                 

class PlayingScreen(Screen):
    name = "PLAYING"

    def __init__(self, game):
        super().__init__(game)
        amp, wavelength, drift = TERRAIN_SETTINGS[self.game.difficulty]  
        self.slopeSurface = generate_wave_terrain(5000, 5, 100, amp, wavelength, drift)   # waveform parameters
        terrain_bottom = max(y for _, y in self.slopeSurface) + HEIGHT           # finds lowest point plus a screen
        self.slope1Points = self.slopeSurface + [(self.slopeSurface[-1][0], terrain_bottom), (0, terrain_bottom)]                
        self.on_ground = False
        self.spriteList = pygame.sprite.Group()
        self.player = GameSprite(TEXT_COLOUR, 20, 20)                  
        self.player.rect.x = 0
        self.x_pos = 0                                           # actual x position
        self.x_vel = 250                                         # starting vel (so player doesnt get stuck immediately)
        self.player.rect.y = 0
        self.y_pos = 0
        self.spriteList.add(self.player)
        self.y_vel = 0                                           # old global from top of file
        self.terrain_end = self.slopeSurface[-1][0]              # reaching this x finishes run
        self.run_time = 0
        self.camera_x = 0                                       
        self.camera_y = 0
        self.res_speed = 0
        self.direction = 0
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(PauseScreen(self.game, self))  # allows run to be paused and resumed

    def update(self, dt):
        keys = pygame.key.get_pressed()                 
        holding = keys[pygame.K_SPACE]
        g = GRAVITY * (3 if holding else 1)             # dive mult if space is held (NEEDS TUNING)
        self.spriteList.update()
        self.run_time += dt
        self.y_vel += g * dt                                 
        self.y_pos += self.y_vel * dt                            
        self.x_pos += self.x_vel * dt                             # basic physics --> position calcs
        feet_x = self.x_pos + self.player.rect.width / 2          # centre, for the tangent
        terrain_y = min(get_terrain_y(self.x_pos, self.slopeSurface),
                        get_terrain_y(self.x_pos + self.player.rect.width, self.slopeSurface))  # higher of both corners
        feet_y = self.y_pos + self.player.rect.height             # bottom edge
        if feet_y >= terrain_y or (self.on_ground and holding):
            self.y_pos = terrain_y - self.player.rect.height      # snap onto surface
            tangent, normal = get_slope_vectors(feet_x, self.slopeSurface)
            v_dot_t = self.x_vel * tangent[0] + self.y_vel * tangent[1]   # speed along the slope
            v_dot_t = v_dot_t * max(0, 1 - FRICTION * dt)       # shave friction off
            self.x_vel, self.y_vel = v_dot_t * tangent[0], v_dot_t * tangent[1]  # redirect along slope
            self.on_ground = True
        else:
            self.on_ground = False

        self.camera_x = self.x_pos - 300                          # offset, world -> screen
        self.camera_y = self.y_pos - 300                          # after collision so it doesn't lag

        self.player.rect.x = self.x_pos                           # float -> int, for drawing
        self.player.rect.y = self.y_pos

        self.res_speed = math.sqrt(self.x_vel**2 + self.y_vel**2)      # total speed
        self.direction = math.degrees(math.atan2(-self.y_vel, self.x_vel))  # minus flips pygame's y
        if self.x_pos >= self.terrain_end:
            self.game.set_screen(GameOverScreen(self.game, self.run_time))  # end game if player reaches the end

    def render(self, surface):
        font = self.game.font
        surface.fill(MENU_COLOUR)                     # clear last frame
        drawn_points = [(px - self.camera_x, py - self.camera_y) for px, py in self.slope1Points]  # rebuilt each frame
        pygame.draw.polygon(surface, ACCENT, drawn_points)
        x_speed_info = font.render(f"X Speed: {self.x_vel:.1f}", True, ACCENT)
        y_speed_info = font.render(f"Y Speed: {self.y_vel:.1f}", True, ACCENT)
        res_speed_info = font.render(f"Res Speed: {self.res_speed:.1f}", True, ACCENT)
        direction_info = font.render(f"Angle: {self.direction:.1f}", True, ACCENT)
        surface.blit(x_speed_info, (880, 32))
        surface.blit(y_speed_info, (880, 54))
        surface.blit(res_speed_info, (861, 10))
        surface.blit(direction_info, (897, 76))                                     # HUD not camera-adjusted, stays put
        surface.blit(self.player.image, (self.player.rect.x - self.camera_x, self.player.rect.y - self.camera_y))   

class PauseScreen(MenuScreen):
    name = "PAUSED"

    def __init__(self, game, playing_screen):
        super().__init__(game, "PAUSED", ["Resume", "Quit"])
        self.playing_screen = playing_screen

    def on_button(self, text):
        if text == "Resume":
            self.game.set_screen(self.playing_screen)                                    # return to the playing screen
        elif text == "Quit":
            self.game.set_screen(MainMenuScreen(self.game))                              # return to main menu

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(self.playing_screen)                               # resume game on esc
        else:
            super().handle_event(event)

    def render(self, surface):
        self.playing_screen.render(surface)                                                  # render playing screen in background
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)                              # create a transparent surface
        dim.fill((0, 0, 0, 100))
        surface.blit(dim, (0, 0))  
        heading = self.game.title_font.render(self.title, True, TEXT_COLOUR)
        surface.blit(heading, heading.get_rect(center=(WIDTH // 2, 140)))
        for i, button in enumerate(self.buttons):
            button.draw(surface, self.game.button_font, i == self.selected)                # draw buttons on top 

class SettingsScreen(MenuScreen):
    name = "SETTINGS"

    def __init__(self, game):
        super().__init__(game, "SETTINGS", ["Easy", "Medium", "Hard", "Back"])
        self.selected = ["Easy", "Medium", "Hard"].index(game.difficulty) 

    def on_button(self, text):
        if text in ["Easy", "Medium", "Hard"]:
            self.game.difficulty = text                 # update selected index
        elif text == "Back":
            self.game.set_screen(MainMenuScreen(self.game))                         # return to main menu

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))
        else:
            super().handle_event(event) 

    def render(self, surface):
        super().render(surface)
        current = self.game.font.render(f"Current Difficulty: {self.game.difficulty}", True, OUTLINE)
        surface.blit(current, current.get_rect(center=(WIDTH // 2, 205)))   

class GameOverScreen(Screen):
    name = "GAME_OVER"

    def __init__(self, game, run_time):
        super().__init__(game)
        self.run_time = run_time
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))  # return to main menu
    
    def render(self, surface):
        surface.fill(MENU_COLOUR)
        
class LeaderboardScreen(Screen):
    name = "LEADERBOARD"

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))  # return to main menu

    def render(self, surface):
        surface.fill(MENU_COLOUR)

class Game:
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Resultant")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.button_font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 72)
        self.difficulty = "Medium"
        self.running = True
        self.current_screen = MainMenuScreen(self)

    @property
    def state(self):
        return self.current_screen.name

    def set_screen(self, new_screen):
        self.current_screen = new_screen

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.current_screen.handle_event(event)
            self.current_screen.update(dt)
            self.current_screen.render(self.screen)
            pygame.display.flip()

if __name__ == "__main__":
    Game().run()
    pygame.quit()