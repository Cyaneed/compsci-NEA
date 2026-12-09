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
WIDTH = 1920                        # constants
HEIGHT = 1080                  
GRAVITY = 750                      
FRICTION = 0.05
DRAG = 0.0004
ARROW_SCALE = 0.3
X_COLOUR = (90, 210, 120)
Y_COLOUR = (90, 160, 120)    
TERRAIN_SETTINGS = {
    "Easy": (100, 900, 0.25),
    "Medium": (110, 900, 0.25),
    "Hard": (120, 900, 0.3)
}
 
class GameSprite(pygame.sprite.Sprite):
    def __init__(self, colour, height, width):
        super().__init__()
        self.image = pygame.Surface([width, height])                        # blank image buffer (of given size)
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
        y = baseline + drift * x + amp * math.sin(2 * math.pi * x / wavelength)                     # tilt + hills
        points.append((x, y))
    return points
 
def draw_arrow(surface, colour, start, end, width=3, head_size=12):                                 
    dx, dy = end[0] - start[0], end[1] - start[1]                                               #arrow as a vectory
    length = math.hypot(dx, dy)                                                                 # arrow length by hypotenuse
    if length < 1:
        return
    pygame.draw.line(surface, colour, start, end, width)
    ux, uy = dx / length, dy / length                                                          # unit vector (direction with length 1)
    px, py = -uy, ux                                                                           # perp unit vector 
    back_x, back_y = end[0] - ux * head_size, end[1] - uy * head_size
    left = (back_x + px * head_size / 2, back_y + py * head_size / 2)                          # left and right form the arrowhead base (6 pixels from arrow centre), back x and y being 12 pixels back from arrow tip
    right = (back_x - px * head_size / 2, back_y - py * head_size / 2)
    pygame.draw.polygon(surface, colour, [end, left, right])                                    
 
class PhysicsOverlay:
    def __init__(self):
        self.visible = True
 
    def toggle(self):
        self.visible = not self.visible                                         # setting up toggle feature (self.visible tracks if arrow is visible or not)
 
    def draw(self, surface, font, centre, x_vel, y_vel, res_speed, direction):
        if not self.visible:
            return                                                                  # draw returns instantly if visible is off --> draws nothing
        cx, cy = centre
        x_arrow_end = (cx + x_vel * ARROW_SCALE, cy)                                # drawn head to tail, size given by vel x arrow scale
        y_arrow_end = (cx, cy + y_vel * ARROW_SCALE)
        res_arrow_end = (cx + x_vel * ARROW_SCALE, cy + y_vel * ARROW_SCALE)  
        draw_arrow(surface, X_COLOUR, centre, x_arrow_end)
        draw_arrow(surface, Y_COLOUR, centre, y_arrow_end)
        draw_arrow(surface, BLUE, centre, res_arrow_end)
 
        lines = [
            (f"Res Speed: {res_speed:.1f}", TEXT_COLOUR),                          # speed text in top right corner
            (f"X Speed: {x_vel:.1f}", X_COLOUR),
            (f"Y Speed: {y_vel:.1f}", Y_COLOUR),
            (f"Angle: {direction:.1f}", TEXT_COLOUR)
        ]
        for i, (text, colour) in enumerate(lines):                              # gives each pair a num
            label = font.render(text, True, colour)
            surface.blit(label, (label.get_rect(topright=(WIDTH - 10, 10 + i * 22))))       # each line is drawn in line, 22 pixels below the one above
 
class Button:
    def __init__(self, text, centre_y, width=240, height=46):                   #standard button sizes
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (WIDTH // 2, centre_y)                            #so buttons are centred horizontally
 
    def draw(self, surface, font, selected):
        if selected:
            pygame.draw.rect(surface, ACCENT, self.rect, border_radius=6)           # highlight if selected
        else:
            pygame.draw.rect(surface, OUTLINE, self.rect, width=2, border_radius=6)          # outline if not selected
        label = font.render(self.text, True, TEXT_COLOUR)
        surface.blit(label, label.get_rect(center=self.rect.center))                 # draw text centered in button
 
class Screen:
    name = "SCREEN"                                                           #screen class template
 
    def __init__(self, game):                                               #keeps reference to game, so one screen can switch to another depending on gamestate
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
        self.selected = 0                                                   # first button is highlighted (signalling main action [play] )
 
    def on_button(self, text):
        pass                                                        # is overridden in subclasses
 
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)                    # allows up arrow / w to move selection up, down arrow / s to go down         
            elif event.key in (pygame.K_DOWN, pygame.K_s):                                 # "%" means that cycling buttons wraps around
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):                        # enter presses selected button (calls on_button)
                self.on_button(self.buttons[self.selected].text)
        elif event.type == pygame.MOUSEMOTION:
            for i, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):                                     # uses 'collidepoint' to allow button to be selected by hovering over it with mouse
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:                                                     # left clicking button presses it (calls on_button like above)
                if button.rect.collidepoint(event.pos):
                    self.on_button(button.text)
 
    def render(self, surface):
        surface.fill(MENU_COLOUR)                                                           #fills background
        heading = self.game.title_font.render(self.title, True, TEXT_COLOUR)                # sets up title
        surface.blit(heading, heading.get_rect(center=(WIDTH // 2, 140)))                   # draws title at x = centre, y = 140
        for i, button in enumerate(self.buttons):
            button.draw(surface, self.game.button_font, i == self.selected)                 # draws each button
 
class MainMenuScreen(MenuScreen):
    name = "MENU"
 
    def __init__(self, game):
        super().__init__(game, "Resultant", ["Play", "Leaderboard", "Settings", "Quit"])        # passes title + button names to MenuScreen
 
    def on_button(self, text):
        if text == "Play":
            self.game.set_screen(PlayingScreen(self.game))
        elif text == "Leaderboard":
            self.game.set_screen(LeaderboardScreen(self.game))                                 # dictates what each button does on press
        elif text == "Settings":
            self.game.set_screen(SettingsScreen(self.game))
        elif text == "Quit":
            self.game.running = False
 
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.running = False                                                   # esc on the main menu quits game
        else:
            super().handle_event(event)                 
 
class PlayingScreen(Screen):
    name = "PLAYING"
 
    def __init__(self, game):
        super().__init__(game)
        amp, wavelength, drift = TERRAIN_SETTINGS[self.game.difficulty]                      # allows difficulty to dictate wavelength amp and drift
        self.slopeSurface = generate_wave_terrain(5000, 5, 100, amp, wavelength, drift)      # waveform parameters
        terrain_bottom = max(y for _, y in self.slopeSurface) + HEIGHT                       # finds lowest point plus a screen
        self.slope1Points = self.slopeSurface + [(self.slopeSurface[-1][0], terrain_bottom), (0, terrain_bottom)]                
        self.on_ground = False
        self.spriteList = pygame.sprite.Group()
        self.player = GameSprite(TEXT_COLOUR, 20, 20)                  
        self.player = GameSprite(TEXT_COLOUR, 20, 20)                  
        self.player.rect.x = 0
        self.x_pos = 0                                                           # actual x pos
        self.x_vel = 250                                                         # starting vel (so player doesnt get stuck immediately)
        self.player.rect.y = 0
        self.y_pos = 0
        self.spriteList.add(self.player)
        self.y_vel = 0                                                          # old global from top of file
        self.terrain_end = self.slopeSurface[-1][0]                             # reaching this x finishes run
        self.run_time = 0
        self.camera_x = 0                                       
        self.camera_y = 0
        self.res_speed = 0
        self.direction = 0
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(PauseScreen(self.game, self))              # allows run to be paused and resumed
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_h:
            self.game.overlay.toggle()                                          # toggle physics overlay on/off
 
    def update(self, dt):
        keys = pygame.key.get_pressed()                 
        holding = keys[pygame.K_SPACE]
        g = GRAVITY * (5 if holding else 1)             # dive mult if space is held (NEEDS TUNING)
        self.spriteList.update()
        self.run_time += dt
        self.y_vel += g * dt  
        speed = math.hypot(self.x_vel, self.y_vel)
        if speed > 0:
                slow_down = DRAG * speed * speed * dt             # slowed proportional to the squared vel
                self.x_vel -= slow_down * self.x_vel / speed      # opposes motion
                self.y_vel -= slow_down * self.y_vel / speed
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
        surface.fill(MENU_COLOUR)                     # clear last frame
        drawn_points = [(px - self.camera_x, py - self.camera_y) for px, py in self.slope1Points]  # rebuilt each frame
        pygame.draw.polygon(surface, ACCENT, drawn_points) 
        pygame.draw.polygon(surface, ACCENT, drawn_points) 
        surface.blit(self.player.image, (self.player.rect.x - self.camera_x, self.player.rect.y - self.camera_y))   
        centre = (self.player.rect.centerx - self.camera_x, self.player.rect.centery - self.camera_y)                   # sprite centre on screen
        self.game.overlay.draw(surface, font, centre, self.x_vel, self.y_vel, self.res_speed, self.direction)           
 
class PauseScreen(MenuScreen):
    name = "PAUSED"
 
    def __init__(self, game, playing_screen):
        super().__init__(game, "PAUSED", ["Resume", "Quit"])                            # setting up title and button names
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
        super().__init__(game, "SETTINGS", ["Easy", "Medium", "Hard", "Back"])         # title and button names
        self.selected = ["Easy", "Medium", "Hard"].index(game.difficulty)
 
    def on_button(self, text):
        if text in ["Easy", "Medium", "Hard"]:
            self.game.difficulty = text                                              # update difficulty to selected
        elif text == "Back":
            self.game.set_screen(MainMenuScreen(self.game))                         # return to main menu
 
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))                         # esc goes back to main menu
        else:
            super().handle_event(event)
 
    def render(self, surface):
        super().render(surface)
        current = self.game.font.render(f"Current Difficulty: {self.game.difficulty}", True, OUTLINE)      #displays current difficulty at top
        surface.blit(current, current.get_rect(center=(WIDTH // 2, 205)))   
 
class GameOverScreen(Screen):                                               #PLACEHOLDER (blank screen)
    name = "GAME_OVER"
 
    def __init__(self, game, run_time):
        super().__init__(game)
        self.run_time = run_time
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))  # return to main menu
    def render(self, surface):
        surface.fill(MENU_COLOUR)
class LeaderboardScreen(Screen):                                               #PLACEHOLDER (blank screen)
    name = "LEADERBOARD"
 
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.set_screen(MainMenuScreen(self.game))  # return to main menu
 
    def render(self, surface):
        surface.fill(MENU_COLOUR)
 
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))                          # starts pygame and opens window titled resultant with width and height specified in constants
        pygame.display.set_caption("Resultant")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.button_font = pygame.font.Font(None, 32)                                   # sets up fonts and font sizes
        self.title_font = pygame.font.Font(None, 72)
        self.difficulty = "Medium"                                                      # starting difficulty
        self.overlay = PhysicsOverlay()
        self.running = True
        self.current_screen = MainMenuScreen(self)                                      # starts on main menu screen
 
    @property                                                                           # allows state to be read like var
    def state(self):
        return self.current_screen.name                                                 # returns screens current state (e.g. 'paused' ect)