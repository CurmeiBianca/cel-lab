import csv
import math
import os

AUTOMATE_SUPORTATE = ("Game of Life", "Brian's Brain", "Rule 30")
MODURI_STARE_INITIALA = ("Preset", "Aleatoare")

COLOANE_DATASET = (
    "simulation_id",
    "generation",
    "total_cells",
    "active_cells",
    "inactive_cells",
    "active_density",
    "changed_cells",
    "rows",
    "columns",
    "automaton",
    "target_active_cells_next",
)

def valideaza_configurare(nume_automat, randuri, coloane, stare_initiala, densitate=None):
    if nume_automat not in AUTOMATE_SUPORTATE:
        raise ValueError(
            f"Backend Error: Automatul '{nume_automat}' nu este suportat. "
            f"Valori permise: {', '.join(AUTOMATE_SUPORTATE)}."
        )
    
    if nume_automat == "Rule 30":
        randuri = 1
        
    if not (10 <= coloane <= 400):
        raise ValueError("Backend Error: Numărul de coloane trebuie să fie între 10 și 200.")
        
    if nume_automat != "Rule 30" and not (10 <= randuri <= 200):
        raise ValueError("Backend Error: Numărul de rânduri trebuie să fie între 10 și 200.")
    
    if stare_initiala == "Aleatoare":
        if densitate is None or not (0.0 <= densitate <= 1.0):
            raise ValueError("Backend Error: Densitatea trebuie să fie un număr între 0 și 1.")

    config = {
        "automat": nume_automat,
        "dimensiuni": {"randuri": randuri, "coloane": coloane},
        "stare_initiala": {"tip": stare_initiala, "densitate": densitate}
    }
    return config

def valideaza_fisier_salvat(date_json):
    if not isinstance(date_json, dict):
        raise ValueError("Fișier corupt: structura încărcată nu este un obiect JSON valid.")
    
    chei_obligatorii = ["automat", "generatie", "stare"]
    for cheie in chei_obligatorii:
        if cheie not in date_json:
            raise ValueError(f"Fișier corupt: lipsește cheia obligatorie '{cheie}'.")

    if date_json["automat"] not in AUTOMATE_SUPORTATE:
        raise ValueError(
            f"Fișier corupt: automat necunoscut '{date_json['automat']}'."
        )

    generatie = date_json["generatie"]
    if isinstance(generatie, bool) or not isinstance(generatie, int) or generatie < 0:
        raise ValueError("Fișier corupt: 'generatie' trebuie să fie un întreg >= 0.")

    stare = date_json["stare"]
    marime = getattr(stare, "size", None)
    if marime is not None:
        if marime == 0:
            raise ValueError("Fișier corupt: câmpul 'stare' este gol.")
    elif not isinstance(stare, list) or len(stare) == 0:
        raise ValueError("Fișier corupt: câmpul 'stare' trebuie să fie o listă nevidă.")
    
    return True

def valideaza_parametri_experiment(
    automat,
    nr_simulari,
    randuri,
    coloane,
    generatii,
    densitate_min=0.1,
    densitate_max=0.6,
):
    """Validează parametrii din secțiunea '5. Experiment AI' înainte de generarea datasetului."""
    if automat not in AUTOMATE_SUPORTATE:
        raise ValueError(
            f"Backend Error: Automatul '{automat}' nu este suportat în experiment."
        )

    if nr_simulari < 1 or nr_simulari > 2000:
        raise ValueError("Backend Error: Numărul de simulări trebuie să fie între 1 și 2000.")

    if generatii < 2 or generatii > 200:
        raise ValueError(
            "Backend Error: Numărul de generații trebuie să fie între 2 și 200 "
            "(minim 2 pentru a calcula target_active_cells_next)."
        )

    if automat == "Rule 30":
        randuri = 1
    elif not (5 <= randuri <= 60):
        raise ValueError("Backend Error: Numărul de rânduri pentru experiment trebuie să fie între 5 și 60.")

    if not (5 <= coloane <= 120):
        raise ValueError("Backend Error: Numărul de coloane pentru experiment trebuie să fie între 5 și 120.")

    if not (0.0 <= densitate_min <= 1.0) or not (0.0 <= densitate_max <= 1.0):
        raise ValueError("Backend Error: Limitele densității trebuie să fie între 0 și 1.")

    if densitate_min > densitate_max:
        raise ValueError("Backend Error: Densitatea minimă nu poate fi mai mare decât cea maximă.")

    return {
        "automat": automat,
        "nr_simulari": int(nr_simulari),
        "randuri": int(randuri),
        "coloane": int(coloane),
        "generatii": int(generatii),
        "densitate_min": float(densitate_min),
        "densitate_max": float(densitate_max),
    }


def valideaza_dataset(cale_csv, min_randuri=2):
    """Validează schema și valorile fișierului CSV produs de data/dataset.py înainte de antrenare."""
    cale = os.fspath(cale_csv)
    if not os.path.exists(cale):
        raise FileNotFoundError(f"Datasetul nu există la calea: {cale}")

    with open(cale, mode="r", encoding="utf-8", newline="") as fisier:
        reader = csv.DictReader(fisier)
        if not reader.fieldnames:
            raise ValueError("Datasetul CSV este gol sau nu are antet.")

        coloane_lipsa = [col for col in COLOANE_DATASET if col not in reader.fieldnames]
        if coloane_lipsa:
            raise ValueError(
                f"Dataset invalid: lipsesc coloanele obligatorii {', '.join(coloane_lipsa)}."
            )

        randuri = list(reader)

    if len(randuri) < min_randuri:
        raise ValueError(
            f"Datasetul are prea puține exemple ({len(randuri)}). "
            f"Sunt necesare minim {min_randuri} tranziții."
        )

    coloane_numerice_nenegative = (
        "generation",
        "total_cells",
        "active_cells",
        "inactive_cells",
        "active_density",
        "changed_cells",
        "rows",
        "columns",
        "target_active_cells_next",
    )

    for idx, rand in enumerate(randuri, start=1):
        if not str(rand.get("simulation_id", "")).strip():
            raise ValueError(f"Rândul {idx}: 'simulation_id' lipsește.")
        if not str(rand.get("automaton", "")).strip():
            raise ValueError(f"Rândul {idx}: 'automaton' lipsește.")

        valori = {}
        for col in coloane_numerice_nenegative:
            brut = rand.get(col)
            if brut is None or str(brut).strip() == "":
                raise ValueError(f"Rândul {idx}: valoare lipsă în coloana '{col}'.")
            try:
                val = float(brut)
            except ValueError:
                raise ValueError(f"Rândul {idx}: valoare nenumerică '{brut}' în coloana '{col}'.")
            if math.isnan(val) or math.isinf(val) or val < 0:
                raise ValueError(f"Rândul {idx}: valoare invalidă ({val}) în coloana '{col}'.")
            valori[col] = val

        total = valori["total_cells"]
        if total <= 0:
            raise ValueError(f"Rândul {idx}: 'total_cells' trebuie să fie > 0.")

        if int(valori["active_cells"] + valori["inactive_cells"]) != int(total):
            raise ValueError(
                f"Rândul {idx}: 'active_cells' + 'inactive_cells' nu este egal cu 'total_cells'."
            )

        if not (0.0 <= valori["active_density"] <= 1.0):
            raise ValueError(
                f"Rândul {idx}: 'active_density' ({valori['active_density']}) trebuie să fie în [0, 1]."
            )

        if valori["target_active_cells_next"] > total:
            raise ValueError(
                f"Rândul {idx}: 'target_active_cells_next' depășește 'total_cells'."
            )

    return {
        "valid": True,
        "numar_randuri": len(randuri),
        "coloane": list(reader.fieldnames),
    }