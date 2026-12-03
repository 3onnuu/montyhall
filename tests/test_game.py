from montyhall.game import Game, host_opens, simulate


def test_host_opens_goat_door_that_is_not_players_choice():
    opened = host_opens(car_door=2, player_door=1)
    assert opened in {0, 2}
    assert opened != 1
    assert opened != 2


def test_switch_wins_exactly_when_first_choice_was_not_car():
    for car in range(3):
        for choice in range(3):
            game = Game.new(car_door=car, player_door=choice)
            assert game.switch_wins is (car != choice)
            assert game.stay_wins is (car == choice)


def test_game_keeps_the_single_remaining_unopened_door():
    game = Game.new(car_door=0, player_door=0)
    assert game.opened_door in {1, 2}
    assert game.switch_door in {1, 2}
    assert game.opened_door != game.switch_door


def test_simulation_converges_to_monty_hall_probabilities():
    result = simulate(30_000, seed=42)
    assert abs(result["stay_wins"] / result["rounds"] - 1 / 3) < 0.01
    assert abs(result["switch_wins"] / result["rounds"] - 2 / 3) < 0.01
    assert result["rounds"] == 30_000


def test_simulation_rejects_non_positive_round_counts():
    import pytest

    with pytest.raises(ValueError):
        simulate(0, seed=42)
