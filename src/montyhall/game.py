"""Core rules and reproducible simulations for Monty Hall."""

from __future__ import annotations

import random
from dataclasses import dataclass


DOORS = (0, 1, 2)


def host_opens(car_door: int, player_door: int, rng: random.Random | None = None) -> int:
    """Open a goat door other than the player's choice, resolving ties randomly."""
    if car_door not in DOORS or player_door not in DOORS:
        raise ValueError("car_door and player_door must be 0, 1, or 2")
    chooser = rng if rng is not None else random.Random()
    candidates = [door for door in DOORS if door != player_door and door != car_door]
    return chooser.choice(candidates)


@dataclass(frozen=True)
class Game:
    car_door: int
    player_door: int
    opened_door: int

    @classmethod
    def new(
        cls,
        car_door: int | None = None,
        player_door: int | None = None,
        rng: random.Random | None = None,
    ) -> "Game":
        chooser = rng if rng is not None else random.Random()
        car = chooser.choice(DOORS) if car_door is None else car_door
        player = chooser.choice(DOORS) if player_door is None else player_door
        opened = host_opens(car, player, chooser)
        return cls(car, player, opened)

    @property
    def switch_door(self) -> int:
        return next(door for door in DOORS if door not in (self.player_door, self.opened_door))

    @property
    def stay_wins(self) -> bool:
        return self.player_door == self.car_door

    @property
    def switch_wins(self) -> bool:
        return self.switch_door == self.car_door


def simulate(rounds: int, seed: int | None = None) -> dict[str, int]:
    """Simulate rounds; each round samples a car and an initial choice uniformly."""
    if rounds <= 0:
        raise ValueError("rounds must be a positive integer")
    rng = random.Random(seed)
    stay_wins = switch_wins = 0
    for _ in range(rounds):
        game = Game.new(rng=rng)
        stay_wins += game.stay_wins
        switch_wins += game.switch_wins
    return {"rounds": rounds, "stay_wins": stay_wins, "switch_wins": switch_wins}
