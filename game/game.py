"""Модуль игрового процесса."""

import math
import random

import arcade

import config
from game import Event
from sprites import BaseSprite, Car, Obstacle, Player


class Game:
    """Игра."""

    def __init__(
            self,
            window_width: float,
            window_height: float,
            textures: dict[str, arcade.Texture],
    ) -> None:
        """Создает игру."""
        self.world_width = window_width * config.WORLD_WIDTH
        self.world_height = window_height * config.WORLD_HEIGHT

        self.textures = textures

        # спрайтлисты
        self.sprites: arcade.SpriteList[BaseSprite] = arcade.SpriteList()
        self.obstacles: arcade.SpriteList[Obstacle] = arcade.SpriteList()
        self.debug_sprites: arcade.SpriteList[
            arcade.SpriteSolidColor | arcade.SpriteCircle
        ] = arcade.SpriteList()

        # игрок
        self.player: Car | None = None

        # создание спрайтов
        self._make_player()
        self._make_world_bounds()

        self.events: list[Event] = []

    def _make_player(self) -> None:
        """Создает игрока и кладет его в спрайтлисты."""
        self.player = Car(
            0,
            0,
            self.textures["car_wheelbase"],
            scale=1,
            pivot_offset_x=0,
            pivot_offset_y=-65,
        )
        self.sprites.append(self.player)
        self.debug_sprites.append(self.player.collider)
        self.debug_sprites.append(self.player.pivot_marker)

    def _make_world_bounds(self) -> None:
        """Создает 4 стены вокруг мира."""
        top = Obstacle(
            self.world_width / 2,
            self.world_height,
            self.world_width,
            self.world_height * 0.1,
        )
        bottom = Obstacle(
            self.world_width / 2,
            0,
            self.world_width,
            self.world_height * 0.1,
        )
        left = Obstacle(
            0,
            self.world_height / 2,
            self.world_height * 0.1,
            self.world_height,
        )
        right = Obstacle(
            self.world_width,
            self.world_height / 2,
            self.world_height * 0.1,
            self.world_height,
        )
        self.obstacles.extend([top, bottom, left, right])

    def _rotate_sprites(self) -> None:
        """Поворачивает активные спрайты."""
        active_sprites: list[Player] = [self.player]
        for sprite in active_sprites:
            if not sprite.d_angle:
                continue

            total_steps = max(abs(math.ceil(sprite.d_angle)), 1)
            angle = sprite.d_angle / total_steps

            for _ in range(total_steps):
                old_angle = sprite.angle
                sprite.angle += angle
                if sprite.collider.collides_with_list(self.obstacles):
                    sprite.angle = old_angle
                    break

    def _move_sprites(self) -> None:
        """Двигает активные спрайты."""
        active_sprites: list[Player] = [self.player]
        for sprite in active_sprites:
            if not sprite.d_x and not sprite.d_y:
                continue

            distance_to_go = math.hypot(sprite.d_x, sprite.d_y)
            steps = math.ceil(math.log2(max(distance_to_go, 2)))
            step_x = sprite.d_x / steps
            step_y = sprite.d_y / steps

            for _ in range(steps):
                old_x = sprite.center_x
                old_y = sprite.center_y

                sprite.center_x += step_x
                sprite.center_y += step_y

                if sprite.collider.collides_with_list(self.obstacles):
                    sprite.center_x = old_x
                    sprite.center_y = old_y
                    break

    def setup(self) -> None:
        """Возвращает игру в исходное состояние."""
        self.sprites.clear()
        self.debug_sprites.clear()

        self.player.center_x = self.world_width / 2
        self.player.center_y = self.world_height / 2
        self.player.angle = 0
        self.sprites.append(self.player)
        self.debug_sprites.append(self.player.collider)
        self.debug_sprites.append(self.player.pivot_marker)

    def update(self, delta_time: float) -> None:
        """."""
        self.events.clear()
        self.sprites.update(delta_time)

        self._rotate_sprites()
        self._move_sprites()
