"""Teste pentru secțiunea Experiment AI (app/experiment_tab.py), fără Streamlit."""

from joblib import load
from sklearn.neural_network import MLPRegressor

from app.experiment_tab import construieste_si_salveaza, genereaza_simulari
from ai_experiment.model_training import train_model


def test_genereaza_simulari_are_istoric_complet():
    simulari = genereaza_simulari("Game of Life", 3, 10, 10, 5, seed=1)
    assert len(simulari) == 3
    assert all(len(s["history"]) == 6 for s in simulari)  # generația 0 + 5


def test_rule30_este_1d():
    simulari = genereaza_simulari("Rule 30", 2, 1, 30, 4, seed=1)
    assert simulari[0]["history"][0].ndim == 1


def test_dataset_si_antrenare(tmp_path):
    simulari = genereaza_simulari("Brian's Brain", 10, 10, 10, 6, seed=2)
    randuri, cale = construieste_si_salveaza(simulari, tmp_path / "ds.csv")
    assert len(randuri) == 10 * 6  # 6 tranziții pe simulare
    cale_model = tmp_path / "model.joblib"
    rezultat = train_model(cale, model_path=cale_model)
    assert rezultat["trained"]
    assert rezultat["mae"] >= 0 and rezultat["rmse"] >= rezultat["mae"]
    assert rezultat["model_type"] == "MLP"
    assert len(rezultat["y_true"]) == len(rezultat["y_pred"]) == rezultat["test_size"] == 12
    assert rezultat["loss_curve"]
    assert isinstance(load(cale_model).steps[-1][1].regressor_, MLPRegressor)
