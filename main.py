
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import (
    Color, Rectangle, Ellipse,
    RoundedRectangle, Line
)
from kivy.clock import Clock
from math import sqrt
import random


class GameWorld(Widget):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)

        self.app = app

        self.level = 1
        self.max_levels = 100

        self.score = 0
        self.lives = 3

        self.player_x = 35
        self.player_y = 24
        self.player_w = 42
        self.player_h = 54

        self.vy = 0
        self.direction = 0

        self.gravity = 1100
        self.jump_power = 480
        self.speed = 270

        self.on_ground = True
        self.invincible = 0

        self.paused = False
        self.finished = False
        self.ready = False

        self.platforms = []
        self.coins = []
        self.enemies = []

        self.message = Label(
            text="",
            font_size="25sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(340, 120),
            halign="center",
            valign="middle"
        )

        self.add_widget(self.message)

        self.bind(size=self.prepare)

        Clock.schedule_once(self.prepare, 0)
        Clock.schedule_interval(self.update, 1 / 60)

    # ---------------------------------
    # LEVEL GENERATION
    # ---------------------------------

    def prepare(self, *args):

        if self.width < 100 or self.height < 150:
            return

        self.ready = True
        self.ground = 24

        self.start_new_game()

    def start_new_game(self):

        self.score = 0
        self.lives = 3
        self.level = 1

        self.paused = False
        self.finished = False

        self.start_level()

    def start_level(self):

        if not self.ready:
            return

        w = self.width
        h = self.height

        self.player_x = 35
        self.player_y = self.ground

        self.vy = 0
        self.direction = 0

        self.on_ground = True
        self.invincible = 1.0

        self.finished = False
        self.paused = False

        self.message.text = ""

        # Jump height stays reachable
        self.jump_power = sqrt(
            2 * self.gravity * h * 0.19
        )

        # Different layouts
        patterns = [
            [0.15, 0.54, 0.20, 0.58, 0.15, 0.54, 0.22],
            [0.55, 0.16, 0.58, 0.18, 0.56, 0.17, 0.58],
            [0.20, 0.48, 0.17, 0.58, 0.24, 0.52, 0.18],
            [0.48, 0.16, 0.55, 0.20, 0.60, 0.18, 0.52],
            [0.14, 0.58, 0.25, 0.52, 0.16, 0.58, 0.24]
        ]

        pattern = patterns[(self.level - 1) % len(patterns)]

        heights = [
            0.13, 0.23, 0.33, 0.43,
            0.53, 0.63, 0.73
        ]

        self.platforms = [
            (0, 0, w, self.ground)
        ]

        self.coins = []

        for i in range(7):

            x = pattern[i] * w
            y = heights[i] * h

            pw = w * 0.32
            ph = 17

            x = max(0, min(x, w - pw))

            self.platforms.append(
                (x, y, pw, ph)
            )

            self.coins.append({
                "x": x + pw / 2 - 11,
                "y": y + ph + 25,
                "taken": False
            })

        # Difficulty
        self.enemy_speed = min(
            100 + self.level * 5,
            380
        )

        enemy_count = min(
            1 + self.level // 12,
            7
        )

        self.enemies = []

        # Enemies patrol platforms
        available = self.platforms[:-1]

        for i in range(enemy_count):

            platform_index = (
                (i * 2 + self.level) % len(available)
            )

            x, y, pw, ph = available[platform_index]

            margin = min(15, pw * 0.1)

            enemy = {
                "x": x + margin,
                "y": y + ph,
                "left": x + margin,
                "right": x + pw - 40 - margin,
                "direction": 1 if i % 2 == 0 else -1,
                "speed": self.enemy_speed + i * 7
            }

            self.enemies.append(enemy)

        self.app.update_hud()
        self.draw_game()

    # ---------------------------------
    # PLAYER
    # ---------------------------------

    def jump(self):

        if self.finished or self.paused:
            return

        if self.on_ground:

            self.vy = self.jump_power
            self.on_ground = False

    def move(self, direction):

        if self.finished or self.paused:
            self.direction = 0
            return

        self.direction = direction

    # ---------------------------------
    # LEVEL FINISH
    # ---------------------------------

    def next_level(self):

        if self.level >= self.max_levels:

            self.finished = True

            self.message.text = (
                "YOU ARE THE CHAMPION!\n"
                "100 LEVELS COMPLETED!\n"
                "SCORE: " + str(self.score)
            )

            self.app.update_hud()
            self.draw_game()

            return

        self.level += 1

        # Small reward after each level
        self.score += 20

        self.start_level()

    # ---------------------------------
    # DRAWING
    # ---------------------------------

    def draw_game(self):

        if not self.ready:
            return

        w = self.width
        h = self.height

        ox = self.x
        oy = self.y

        self.canvas.clear()

        with self.canvas:

            # Sky
            Color(0.025, 0.035, 0.13, 1)

            Rectangle(
                pos=(ox, oy),
                size=(w, h)
            )

            # Distant glow
            Color(0.10, 0.10, 0.28, 0.35)

            Ellipse(
                pos=(ox + w * 0.35, oy + h * 0.60),
                size=(w * 0.65, h * 0.45)
            )

            # Stars
            Color(1, 1, 1, 0.8)

            for i in range(30):

                sx = (i * 73 % 997) / 997 * w
                sy = (i * 137 % 991) / 991 * h

                Ellipse(
                    pos=(ox + sx, oy + sy),
                    size=(3, 3)
                )

            # Moon
            Color(0.85, 0.88, 1, 1)

            Ellipse(
                pos=(ox + w - 85, oy + h - 100),
                size=(55, 55)
            )

            # Platforms
            for x, y, pw, ph in self.platforms:

                Color(0.04, 0.30, 0.25, 1)

                RoundedRectangle(
                    pos=(ox + x, oy + y),
                    size=(pw, ph),
                    radius=[8]
                )

                Color(0.10, 0.95, 0.50, 1)

                Rectangle(
                    pos=(ox + x, oy + y + ph - 4),
                    size=(pw, 4)
                )

                Color(0.02, 0.15, 0.16, 1)

                Line(
                    rounded_rectangle=(
                        ox + x, oy + y, pw, ph, 8
                    ),
                    width=1
                )

            # Coins
            for coin in self.coins:

                if coin["taken"]:
                    continue

                Color(1, 0.68, 0.02, 1)

                Ellipse(
                    pos=(
                        ox + coin["x"],
                        oy + coin["y"]
                    ),
                    size=(23, 23)
                )

                Color(1, 0.96, 0.45, 1)

                Ellipse(
                    pos=(
                        ox + coin["x"] + 7,
                        oy + coin["y"] + 4
                    ),
                    size=(7, 14)
                )

            # Enemies
            for enemy in self.enemies:

                ex = enemy["x"]
                ey = enemy["y"]

                Color(0.95, 0.08, 0.18, 1)

                RoundedRectangle(
                    pos=(ox + ex, oy + ey),
                    size=(40, 40),
                    radius=[10]
                )

                Color(1, 1, 1, 1)

                Ellipse(
                    pos=(ox + ex + 6, oy + ey + 23),
                    size=(10, 10)
                )

                Ellipse(
                    pos=(ox + ex + 24, oy + ey + 23),
                    size=(10, 10)
                )

                Color(0.08, 0.02, 0.03, 1)

                Ellipse(
                    pos=(ox + ex + 9, oy + ey + 26),
                    size=(5, 5)
                )

                Ellipse(
                    pos=(ox + ex + 27, oy + ey + 26),
                    size=(5, 5)
                )

            # Robo
            if (
                self.invincible <= 0
                or int(self.invincible * 10) % 2 == 0
            ):

                px = self.player_x
                py = self.player_y

                # Legs
                Color(0.03, 0.20, 0.55, 1)

                RoundedRectangle(
                    pos=(ox + px + 5, oy + py),
                    size=(12, 12),
                    radius=[4]
                )

                RoundedRectangle(
                    pos=(ox + px + 26, oy + py),
                    size=(12, 12),
                    radius=[4]
                )

                # Body
                Color(0.02, 0.48, 0.95, 1)

                RoundedRectangle(
                    pos=(ox + px, oy + py + 8),
                    size=(42, 46),
                    radius=[10]
                )

                # Head screen
                Color(0.03, 0.07, 0.20, 1)

                RoundedRectangle(
                    pos=(ox + px + 5, oy + py + 25),
                    size=(32, 23),
                    radius=[6]
                )

                # Eyes
                Color(0.0, 0.95, 1, 1)

                Ellipse(
                    pos=(ox + px + 10, oy + py + 32),
                    size=(7, 8)
                )

                Ellipse(
                    pos=(ox + px + 25, oy + py + 32),
                    size=(7, 8)
                )

                # Chest light
                Color(0.2, 1, 0.8, 1)

                Ellipse(
                    pos=(ox + px + 17, oy + py + 13),
                    size=(8, 8)
                )

        self.message.pos = (
            self.center_x - 170,
            self.center_y - 60
        )

    # ---------------------------------
    # GAME UPDATE
    # ---------------------------------

    def update(self, dt):

        if not self.ready:
            return

        if self.finished or self.paused:
            return

        dt = min(dt, 0.025)

        # Movement
        self.player_x += self.direction * self.speed * dt

        self.player_x = max(
            0,
            min(
                self.player_x,
                self.width - self.player_w
            )
        )

        # Gravity
        old_y = self.player_y

        self.vy -= self.gravity * dt
        self.player_y += self.vy * dt

        self.on_ground = False

        # Platform collision
        if self.vy <= 0:

            for x, y, pw, ph in self.platforms:

                top = y + ph

                if (
                    old_y >= top - 1
                    and self.player_y <= top
                    and self.player_x + self.player_w > x
                    and self.player_x < x + pw
                ):

                    self.player_y = top
                    self.vy = 0
                    self.on_ground = True
                    break

        # Coins
        for coin in self.coins:

            if coin["taken"]:
                continue

            cx = coin["x"] + 11
            cy = coin["y"] + 11

            px = self.player_x + self.player_w / 2
            py = self.player_y + self.player_h / 2

            if (
                abs(px - cx) < 34
                and abs(py - cy) < 42
            ):

                coin["taken"] = True
                self.score += 10

        # Enemy movement and collision
        for enemy in self.enemies:

            enemy["x"] += (
                enemy["direction"] *
                enemy["speed"] * dt
            )

            if enemy["x"] <= enemy["left"]:

                enemy["x"] = enemy["left"]
                enemy["direction"] = 1

            if enemy["x"] >= enemy["right"]:

                enemy["x"] = enemy["right"]
                enemy["direction"] = -1

            touching = (
                self.player_x + self.player_w > enemy["x"]
                and self.player_x < enemy["x"] + 40
                and self.player_y + self.player_h > enemy["y"]
                and self.player_y < enemy["y"] + 40
            )

            if touching and self.invincible <= 0:

                self.lives -= 1
                self.invincible = 1.6

                self.player_x = 35
                self.player_y = self.ground

                self.vy = 0
                self.on_ground = True

                break

        # Invincibility
        if self.invincible > 0:
            self.invincible -= dt

        # Falling
        if self.player_y < -80:

            self.lives -= 1

            self.player_x = 35
            self.player_y = self.ground

            self.vy = 0
            self.on_ground = True

            self.invincible = 1.6

        # Game over
        if self.lives <= 0:

            self.lives = 0
            self.finished = True

            self.message.text = (
                "GAME OVER!\n"
                "PRESS RESTART"
            )

        # Level completed
        elif all(c["taken"] for c in self.coins):

            self.next_level()
            return

        self.app.update_hud()
        self.draw_game()

    # ---------------------------------
    # PAUSE
    # ---------------------------------

    def toggle_pause(self):

        if self.finished:
            return

        self.paused = not self.paused

        if self.paused:
            self.direction = 0
            self.message.text = "PAUSED"
        else:
            self.message.text = ""

        self.draw_game()


class ShadowAdventureApp(App):

    def build(self):

        root = BoxLayout(
            orientation="vertical",
            spacing=0
        )

        # TOP HEADER
        header = BoxLayout(
            orientation="horizontal",
            size_hint=(1, 0.09),
            padding=4,
            spacing=2
        )

        with header.canvas.before:

            Color(0.035, 0.05, 0.17, 1)

            header.bg = Rectangle(
                pos=header.pos,
                size=header.size
            )

        header.bind(
            pos=lambda obj, val:
                setattr(header.bg, "pos", val),
            size=lambda obj, val:
                setattr(header.bg, "size", val)
        )

        self.score_label = Label(
            text="SCORE: 0",
            font_size="13sp",
            bold=True,
            color=(1, 1, 1, 1)
        )

        self.lives_label = Label(
            text="LIVES: 3",
            font_size="13sp",
            bold=True,
            color=(1, 0.8, 0.2, 1)
        )

        self.level_label = Label(
            text="LEVEL: 1/100",
            font_size="13sp",
            bold=True,
            color=(0.2, 1, 0.8, 1)
        )

        pause = Button(
            text="PAUSE",
            font_size="11sp",
            background_normal="",
            background_color=(0.3, 0.2, 0.7, 1)
        )

        pause.bind(
            on_release=lambda obj:
                self.game.toggle_pause()
        )

        restart = Button(
            text="RESET",
            font_size="11sp",
            background_normal="",
            background_color=(0.7, 0.18, 0.2, 1)
        )

        restart.bind(
            on_release=lambda obj:
                self.game.start_new_game()
        )

        header.add_widget(self.score_label)
        header.add_widget(self.lives_label)
        header.add_widget(self.level_label)
        header.add_widget(pause)
        header.add_widget(restart)

        root.add_widget(header)

        # GAME
        self.game = GameWorld(
            app=self,
            size_hint=(1, 0.75)
        )

        root.add_widget(self.game)

        # CONTROLS
        controls = BoxLayout(
            orientation="horizontal",
            size_hint=(1, 0.16),
            padding=6,
            spacing=6
        )

        with controls.canvas.before:

            Color(0.025, 0.035, 0.12, 1)

            controls.bg = Rectangle(
                pos=controls.pos,
                size=controls.size
            )

        controls.bind(
            pos=lambda obj, val:
                setattr(controls.bg, "pos", val),
            size=lambda obj, val:
                setattr(controls.bg, "size", val)
        )

        left = Button(
            text="LEFT",
            font_size="17sp",
            background_normal="",
            background_color=(0.08, 0.25, 0.8, 1)
        )

        right = Button(
            text="RIGHT",
            font_size="17sp",
            background_normal="",
            background_color=(0.08, 0.25, 0.8, 1)
        )

        jump = Button(
            text="JUMP",
            font_size="17sp",
            background_normal="",
            background_color=(0.05, 0.65, 0.35, 1)
        )

        left.bind(
            on_press=lambda obj:
                self.game.move(-1)
        )

        left.bind(
            on_release=lambda obj:
                self.game.move(0)
        )

        right.bind(
            on_press=lambda obj:
                self.game.move(1)
        )

        right.bind(
            on_release=lambda obj:
                self.game.move(0)
        )

        jump.bind(
            on_press=lambda obj:
                self.game.jump()
        )

        controls.add_widget(left)
        controls.add_widget(right)
        controls.add_widget(jump)

        root.add_widget(controls)

        return root

    def update_hud(self):

        self.score_label.text = (
            "SCORE: " + str(self.game.score)
        )

        self.lives_label.text = (
            "LIVES: " + str(self.game.lives)
        )

        self.level_label.text = (
            "LEVEL: " +
            str(self.game.level) +
            "/100"
        )


ShadowAdventureApp().run()
