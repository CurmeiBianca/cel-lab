import numpy as np

from core.world import World
from core.automaton import Automaton

def test_game_of_life_blinker():
    """
    Verifica oscilatorul clasic 'blinker' din Game of Life
    
    Configuratia initiala este o linie orizontala de 3 celule vii
    Dupa un pas, aceasta trebuie sa devina o linie verticala
    """

    # Generatie initiala
    initial = np.array(
        [
            [0, 0, 0],
            [1, 1, 1],
            [0, 0, 0]
        ],
        dtype=np.int8
    )

    # Generatia asteptata dupa un pas
    expected = np.array(
        [
            [0, 1, 0],
            [0, 1, 0],
            [0, 1, 0]
        ],
        dtype=np.int8
    )

    # Cream lumea si automatul
    world = World(3, 3, initial_state=initial)
    automaton = Automaton(world, "game_of_life")

    # Aplicam o generatie
    automaton.step()

    # Verificam rezultatul
    assert np.array_equal(automaton.world.grid, expected)


def test_brians_brain_state_transition():
    """
    Verifica tranzitia de stare pentru Brian's Brain
    
    O celula activa (1) trebuie sa treaca in starea 2
    dupa o generatie
    """

    initial = np.array(
        [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0]
        ],
        dtype=np.int8
    )

    world = World(3, 3, initial_state=initial)
    automaton = Automaton(world, "brians_brain")

    automaton.step()

    # Celula din centru trebuie sa treaca din 1 in 2
    assert automaton.world.grid[1, 1] == 2


def test_rule_30_single_cell():
    """
    Verifica evolutia unei singure celule active in Rule 30
    
    Modelul:
        00100
        
    trebuie sa devina:
    
        01110
    dupa o generatie
    """

    initial = np.array(
        [[0, 0, 1, 0, 0]],
        dtype=np.int8
    )

    expected = np.array(
        [[0, 1, 1, 1, 0]],
        dtype=np.int8
    )

    world = World(5, 1, initial_state=initial)
    automaton = Automaton(world, "rule_30")

    automaton.step()

    # Verificam daca regula 30 a fost aplicata corect
    assert np.array_equal(automaton.world.grid, expected)