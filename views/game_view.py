"""Модуль представлений."""

from __future__ import annotations

from typing import TYPE_CHECKING

import arcade

import config
import utils
from sprites import (
    TextOutlined,
)

from .base_view import BaseView

if TYPE_CHECKING:
    from core import AssetsManager, SoundManager, Window
    from game import Game


class GameView(BaseView):
    """Представление геймплея."""

    def __init__(
            self,
            window: Window,
            assets_manager: AssetsManager,
            sound_manager: SoundManager,
            game: Game,
    ) -> None:
        """Конструктор класса.

        Создает спрайтлисты: все (для отрисовки), мыши (для столкновений);
        Создает спрайты: игрок и фон;
        Подгоняет фон к размеру окна (не оставляет пустых областей).
        """
        arcade.enable_timings()  # Для сбора диагностической информации
        super().__init__(
            window,
            assets_manager,
            sound_manager,
            "game_bg",
        )

        self.game = game
        self._resize_bg()

        self.fps_hud = TextOutlined(
            "",
            self.window.width * 0.5,
            int(self.window.height * 0.9),
            font_size=30,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.fps_hud)

        self.speed_hud = TextOutlined(
            "",
            self.window.width * 0.2,
            self.window.height * 0.1,
            font_size=20,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.speed_hud)

        self.ignition_hud = TextOutlined(
            "",
            self.window.width * 0.4,
            self.window.height * 0.1,
            font_size=20,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.ignition_hud)

        self.gear_hud = TextOutlined(
            "",
            self.window.width * 0.6,
            self.window.height * 0.1,
            font_size=20,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.gear_hud)

        self.engine_rpm_hud = TextOutlined(
            "",
            self.window.width * 0.8,
            self.window.height * 0.1,
            font_size=20,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.engine_rpm_hud)

        self.is_debug = False
        self.camera_player = arcade.Camera2D()

    def _resize_bg(self) -> None:
        """Ресайзит фон под размеры игрового мира."""
        # ресайз фона
        bg = self.bg_sprites[0]
        bg.scale = utils.get_scale(
            self.game.world_width,
            self.game.world_height,
            bg.texture.width,
            bg.texture.height,
        )
        bg.center_x = self.game.world_width / 2
        bg.center_y = self.game.world_height / 2

    def on_draw(self) -> None:
        """Сначала рисует все, а потом границы мира."""
        self.clear()
        self.camera_player.use()
        self.bg_sprites.draw()
        self.game.sprites.draw()
        self.game.obstacles.draw()

        if self.is_debug:
            self.game.debug_sprites.draw()

        self.camera_hud.use()
        for text_object in self.text_objects:
            text_object.draw()
        for button in self.buttons:
            button.on_draw()

    def setup(self) -> None:
        """Возвращает представление в исходное состояние."""
        self.game.setup()

    def on_key_press(self, symbol: int, _: int) -> None:
        """Система ввода: нажатие клавиш."""
        if symbol == arcade.key.ESCAPE:
            self.window.switch_view("menu")

        if symbol == arcade.key.D:
            self.game.player.steering = 1
        if symbol == arcade.key.A:
            self.game.player.steering = -1

        if symbol == arcade.key.W:
            self.game.player.is_acceleration = True
        if symbol == arcade.key.S:
            self.game.player.is_brake = True

        if symbol == arcade.key.KEY_1:
            self.game.player.gear = 1
        if symbol == arcade.key.KEY_2:
            self.game.player.gear = 2
        if symbol == arcade.key.KEY_3:
            self.game.player.gear = 3
        if symbol == arcade.key.KEY_4:
            self.game.player.gear = 4
        if symbol == arcade.key.KEY_5:
            self.game.player.gear = 5
        if symbol == arcade.key.R:
            self.game.player.gear = -1
        if symbol == arcade.key.N:
            self.game.player.gear = 0

        if symbol == arcade.key.RETURN:
            self.game.player.is_ignition = not self.game.player.is_ignition
        if symbol == arcade.key.SPACE:
            self.is_debug = not self.is_debug

    def on_key_release(self, symbol: int, _: int) -> None:
        """Система ввода: отпускание клавиш."""
        if symbol == arcade.key.D:
            self.game.player.steering = 0
        if symbol == arcade.key.A:
            self.game.player.steering = 0

        if symbol == arcade.key.W:
            self.game.player.is_acceleration = False
        if symbol == arcade.key.S:
            self.game.player.is_brake = False

    def on_update(self, delta_time: float) -> None:
        """Спавнит мышей, двигает игрока, удаляет пойманных мышей."""
        self.game.update(delta_time)

        self.update_camera()

        self._update_hud()

        for event in self.game.events:
            if event.event_type == "catch":
                self.sound_manager.play_sound("catch")

    def _update_hud(self) -> None:
        """Обновляет пользовательский интерфейс."""
        self.fps_hud.text = f"FPS: {round(arcade.get_fps(config.FPS), 2)}"
        self.speed_hud.text = f"скорость: {round(self.game.player.motion_speed)}"
        self.ignition_hud.text = f"зажигание: {self.game.player.is_ignition}"
        self.gear_hud.text = f"передача: {self.game.player.gear}"
        self.engine_rpm_hud.text = f"об/м: {self.game.player.engine_rpm}"

    def update_camera(self) -> None:
        """Камера игрока следует за игрком.

        Камера перестает двигаться, когда игрок пересечет середины крайних экранов.
        """
        cam_y = self.game.player.center_y

        min_x = self.window.width / 2
        cam_x = self.game.player.center_x
        max_x = self.game.world_width - self.window.width / 2

        min_y = self.window.height / 2
        cam_y = self.game.player.center_y
        max_y = self.game.world_height - self.window.height / 2

        cam_x = max(min_x, min(cam_x, max_x))
        cam_y = max(min_y, min(cam_y, max_y))
        self.camera_player.position = (cam_x, cam_y)
