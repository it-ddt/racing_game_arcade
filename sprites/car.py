"""Модуль автомобиля."""

# TODO: предусмотреть остальные передачи
# TODO: обороты двигателя для переключения передач
# TODO: при столкновении с препятствием двигаться в противоположную сторону с потерей скорости

import math

from sprites import BaseSprite


class Car(BaseSprite):
    """Автомобиль."""

    def __init__(
            self,
            x,
            y,
            texture,
            scale = 1,
            pivot_offset_x = 0,
            pivot_offset_y = 0,
    ):
        """Создает автомобиль."""
        super().__init__(
            x, y, texture, scale, pivot_offset_x, pivot_offset_y,
        )
        # Управление
        self.is_ignition = False
        self.is_acceleration = False
        self.is_brake = False
        self.gear = 0  # 0 - нейтральная, -1 - задняя, передние 1, 2, 3, 4, 5

        self.acceleration_force = 30.0
        self.brake_force = 1.05
        self.engine_rpm = 0
        self.engine_idle_rpm = 800
        self.engine_max_rpm = 7000

        self.weight = 1000  # TODO: учитывать вес
        self.gear_ratios = {
            -1: 3.5,
            0: 0,
            1: 3.8,  # большие обороты
            2: 2.2,
            3: 1.5,
            4: 1,
            5: 0.8,  # маленькие обороты
        }

        self.friction = 1.05  # коэффицент потери скорости (чем больше, тем больше потеря)

        self.steering = 0  # направление руля (-1 против часовой, 1 по чаовой стрелке)
        self.steering_force = 10
        self.wheel_base = 136  # расстояние между ведущим и ведомым колесом

    def update(self, delta_time: float) -> None:
        """Обновление."""
        self._update_engine_rpm()
        self._update_speed(delta_time)

        steering_angle = self.steering * self.steering_force
        angular_speed = (
            self.motion_speed
            / self.wheel_base
            * math.tan(math.radians(steering_angle))
        )

        self.d_angle = math.degrees(angular_speed * delta_time)
        angle_rad = math.radians(self.angle + self.d_angle)

        self.d_x = (
            math.sin(angle_rad)
            * self.motion_speed
            * delta_time
        )
        self.d_y = (
            math.cos(angle_rad)
            * self.motion_speed
            * delta_time
        )

    def _update_speed(self, delta_time: float) -> None:
        """Измение скорости.

        При нажатии на газ - увеличивается,
        при нажатии на тормоз - уменьшается,
        без газа - уменьшается.
        """
        coef = 60

        self.motion_speed *= (1 / self.friction) * (delta_time * coef)
        if abs(self.motion_speed) < 1:
            self.motion_speed = 0

        if self.is_acceleration and self.is_ignition:
            self.motion_speed += (
            self.acceleration_force
            * (delta_time * coef)
            * self.gear
        )
        if self.is_brake:
            self.motion_speed *= (1 / self.brake_force) * (delta_time * coef)

    def _update_engine_rpm(self) -> None:
        """Обновление скорости вращения двигателя."""
        if not self.is_ignition:
            self.engine_rpm = 0
            return

        # Здесь везде есть зажигание

        # нейтральная передача
        if self.gear == 0:
            if self.is_acceleration:
                self.engine_rpm = self.engine_max_rpm  # 7000
            else:
                self.engine_rpm = self.engine_idle_rpm
            return

        # не нейтральная передача
        ratio = self.gear_ratios[self.gear]
        self.engine_rpm = self.engine_idle_rpm * ratio

        # TODO: как обороты влияют на скорость?

# TODO: заносы
