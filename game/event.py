"""Модуль события."""

from dataclasses import dataclass


@dataclass
class Event:
    """Игровое событие."""

    event_type: str
