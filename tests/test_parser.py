import numpy as np
import pytest

from data.dataset import save_dataset
from data.storage import load_simulation, save_simulation
from nlp.parser import (
    COLOANE_DATASET,
    valideaza_configurare,
    valideaza_dataset,
    valideaza_fisier_salvat,
    valideaza_parametri_experiment,
)

def test_configurare_valida_2d():
    cfg = valideaza_configurare("Game of Life", 30, 30, "Aleatoare", 0.35)
    assert cfg["automat"] == "Game of Life"
    assert cfg["dimensiuni"] == {"randuri": 30, "coloane": 30}
    assert cfg["stare_initiala"] == {"tip": "Aleatoare", "densitate": 0.35}


def test_configurare_rule_30_accepta_pana_la_400_coloane():
    cfg = valideaza_configurare("Rule 30", 50, 350, "Preset")
    assert cfg["dimensiuni"] == {"randuri": 1, "coloane": 350}


def test_configurare_automat_invalid():
    with pytest.raises(ValueError, match="nu este suportat"):
        valideaza_configurare("Wireworld", 20, 20, "Preset")


def test_configurare_dimensiuni_invalide():
    with pytest.raises(ValueError, match="coloane"):
        valideaza_configurare("Game of Life", 20, 5, "Preset")
    with pytest.raises(ValueError, match="coloane"):
        valideaza_configurare("Rule 30", 1, 500, "Preset")
    with pytest.raises(ValueError, match="rânduri"):
        valideaza_configurare("Brian's Brain", 250, 20, "Preset")


def test_configurare_densitate_invalida():
    with pytest.raises(ValueError, match="Densitatea"):
        valideaza_configurare("Game of Life", 20, 20, "Aleatoare", 1.2)
    with pytest.raises(ValueError, match="Densitatea"):
        valideaza_configurare("Game of Life", 20, 20, "Aleatoare", None)


def test_fisier_salvat_integrare_cu_storage(tmp_path):
    grila = np.array([[0, 1, 0], [1, 1, 0], [0, 0, 0]], dtype=np.int8)
    cale = save_simulation(initial_state=grila, automaton="Game of Life", path=tmp_path / "sim.json")
    date_incarcate = load_simulation(cale)
    assert valideaza_fisier_salvat(date_incarcate) is True


def test_fisier_salvat_cheie_lipsa():
    with pytest.raises(ValueError, match="stare"):
        valideaza_fisier_salvat({"automat": "Game of Life", "generatie": 3})


def test_fisier_salvat_generatie_negativa_sau_stare_goala():
    with pytest.raises(ValueError, match="generatie"):
        valideaza_fisier_salvat({"automat": "Game of Life", "generatie": -1, "stare": [[1]]})
    with pytest.raises(ValueError, match="stare"):
        valideaza_fisier_salvat({"automat": "Game of Life", "generatie": 0, "stare": np.array([])})


def test_parametri_experiment_valizi():
    params = valideaza_parametri_experiment("Brian's Brain", 20, 15, 15, 10, 0.1, 0.6)
    assert params["nr_simulari"] == 20
    assert params["generatii"] == 10


def test_parametri_experiment_rule_30_forteaza_un_rand():
    params = valideaza_parametri_experiment("Rule 30", 10, 30, 60, 15, 0.2, 0.5)
    assert params["randuri"] == 1
    assert params["coloane"] == 60


def test_parametri_experiment_invalizi():
    with pytest.raises(ValueError, match="simulări"):
        valideaza_parametri_experiment("Game of Life", 0, 20, 20, 10)
    with pytest.raises(ValueError, match="generații"):
        valideaza_parametri_experiment("Game of Life", 10, 20, 20, 1)
    with pytest.raises(ValueError, match="rânduri"):
        valideaza_parametri_experiment("Game of Life", 10, 3, 20, 10)
    with pytest.raises(ValueError, match="Densitatea minimă"):
        valideaza_parametri_experiment("Game of Life", 10, 20, 20, 10, 0.8, 0.2)


def _randuri_dataset_valide(n=8):
    return [
        {
            "simulation_id": "game_of_life_0",
            "generation": i,
            "total_cells": 100,
            "active_cells": 20 + i,
            "inactive_cells": 80 - i,
            "active_density": (20 + i) / 100.0,
            "changed_cells": 5,
            "rows": 10,
            "columns": 10,
            "automaton": "Game of Life",
            "target_active_cells_next": 21 + i,
        }
        for i in range(n)
    ]


def test_dataset_valid_integrare_cu_save_dataset(tmp_path):
    cale = save_dataset(_randuri_dataset_valide(8), path=tmp_path / "cell_activity.csv")
    rezultat = valideaza_dataset(cale)
    assert rezultat["valid"] is True
    assert rezultat["numar_randuri"] == 8
    assert tuple(rezultat["coloane"]) == COLOANE_DATASET


def test_dataset_inexistent(tmp_path):
    with pytest.raises(FileNotFoundError):
        valideaza_dataset(tmp_path / "lipsa.csv")


def test_dataset_coloane_lipsa(tmp_path):
    cale = tmp_path / "incomplet.csv"
    cale.write_text("simulation_id,generation,active_cells\n0,0,10\n", encoding="utf-8")
    with pytest.raises(ValueError, match="target_active_cells_next"):
        valideaza_dataset(cale)


def test_dataset_inconsistent_active_plus_inactive(tmp_path):
    randuri = _randuri_dataset_valide(6)
    randuri[2]["inactive_cells"] = 999
    cale = save_dataset(randuri, path=tmp_path / "stricat.csv")
    with pytest.raises(ValueError, match="total_cells"):
        valideaza_dataset(cale)


def test_dataset_prea_putine_randuri(tmp_path):
    cale = save_dataset(_randuri_dataset_valide(2), path=tmp_path / "mic.csv")
    with pytest.raises(ValueError, match="prea puține exemple"):
        valideaza_dataset(cale, min_randuri=5)