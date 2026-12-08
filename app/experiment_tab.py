"""Secțiunea Experiment AI: generare dataset și antrenarea modelului."""

import numpy as np

from analysis.queries import simulate_history
from data.dataset import build_dataset, save_dataset
from ai_experiment.model_training import DEFAULT_DATASET, train_model
from nlp.parser import valideaza_dataset

REGULI = {"Game of Life": "game_of_life", "Brian's Brain": "brians_brain", "Rule 30": "rule_30"}
MODEL_PATH = DEFAULT_DATASET.parent / "model.joblib"


def genereaza_simulari(automat, nr_simulari, randuri, coloane, generatii,
                       densitate_min=0.1, densitate_max=0.6, seed=0, progres=None):
    """Rulează simulări cu stări inițiale aleatoare."""
    rng = np.random.default_rng(seed)
    regula = REGULI[automat]
    simulari = []
    for i in range(nr_simulari):
        densitate = rng.uniform(densitate_min, densitate_max)
        forma = (coloane,) if automat == "Rule 30" else (randuri, coloane)
        initiala = (rng.random(forma) < densitate).astype(np.int8)
        istoric = simulate_history(initiala, generatii, regula)
        simulari.append({"simulation_id": f"{regula}_{i}", "automaton": automat,
                         "rule": regula, "history": istoric, "start_generation": 0})
        if progres is not None:
            progres((i + 1) / nr_simulari)
    return simulari


def construieste_si_salveaza(simulari, cale=DEFAULT_DATASET):
    randuri = build_dataset(simulari)
    if not randuri:
        return [], None
    return randuri, save_dataset(randuri, cale)


def render_experiment_section():
    import pandas as pd
    import streamlit as st

    st.subheader("5. Experiment AI – dataset și rețea neuronală")
    st.caption("Întrebarea: câte celule active vor exista în generația următoare? "
               "Modelul învață răspunsul din mii de tranziții simulate.")

    st.markdown("**Pasul 1 – Generează datasetul**")
    c1, c2, c3 = st.columns(3)
    automat = c1.selectbox("Automat", list(REGULI), key="exp_automat")
    nr_sim = c2.number_input("Nr. simulări", 5, 2000, 100, step=5, key="exp_nr_sim")
    generatii = c3.number_input("Generații / simulare", 2, 200, 30, key="exp_generatii")
    c4, c5, c6 = st.columns(3)
    randuri = 1 if automat == "Rule 30" else c4.number_input("Rânduri", 5, 60, 20, key="exp_randuri")
    coloane = c5.number_input("Coloane", 5, 120, 20 if automat != "Rule 30" else 60,
                              key=f"exp_coloane_{REGULI[automat]}")
    dens = c6.slider("Densitate inițială", 0.05, 0.95, (0.1, 0.6), key="exp_densitate")

    if st.button("🧪 Generează dataset", use_container_width=True):
        bara = st.progress(0.0, text="Rulez simulările...")
        simulari = genereaza_simulari(automat, int(nr_sim), int(randuri), int(coloane),
                                      int(generatii), dens[0], dens[1],
                                      progres=lambda p: bara.progress(p, text=f"Simulări: {p:.0%}"))
        randuri_ds, cale = construieste_si_salveaza(simulari)
        bara.empty()
        if cale is None:
            st.error("Datasetul a ieșit gol (fiecare simulare are nevoie de cel puțin 2 generații).")
        else:
            st.session_state.exp_dataset = pd.DataFrame(randuri_ds)
            st.session_state.pop("exp_rezultat", None)
            st.success(f"Salvat {len(randuri_ds)} tranziții în {cale.name}")

    df = st.session_state.get("exp_dataset")
    if df is None and DEFAULT_DATASET.exists():
        df = st.session_state.exp_dataset = pd.read_csv(DEFAULT_DATASET)

    if df is not None and len(df):
        st.markdown("**Automat:** " + ", ".join(sorted(df["automaton"].astype(str).unique())))
        m1, m2, m3 = st.columns(3)
        m1.metric("Exemple", len(df), help="Tranziții generație → generația următoare")
        m2.metric("Simulări", df["simulation_id"].nunique())
        m3.metric("Medie celule active", f"{df['active_cells'].mean():.1f}")
        st.caption("Celule active în medie, pe generații")
        st.line_chart(df.groupby("generation")["active_cells"].mean())
        with st.expander("Vezi datasetul"):
            st.dataframe(df.head(200), use_container_width=True)
        st.download_button("⬇️ Descarcă dataset CSV", df.to_csv(index=False),
                           "cell_activity.csv", "text/csv")
    st.markdown("**Pasul 2 – Antrenează modelul**")
    if st.button("🧠 Antrenează și evaluează", use_container_width=True,
                 disabled=df is None or not len(df)):
        try:
            valideaza_dataset(DEFAULT_DATASET)
            with st.spinner("Antrenez modelul..."):
                st.session_state.exp_rezultat = train_model(DEFAULT_DATASET, model_path=MODEL_PATH)
        except (FileNotFoundError, ValueError) as eroare:
            st.error(f"Dataset invalid: {eroare}")

    rez = st.session_state.get("exp_rezultat")
    if rez is not None:
        if not rez.get("trained"):
            st.error(rez.get("message", "Antrenarea a eșuat."))
        else:
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("MAE", f"{rez['mae']:.2f}", help="Eroarea medie absolută (în celule)")
            r2.metric("RMSE", f"{rez['rmse']:.2f}", help="Penalizează mai tare greșelile mari")
            r3.metric("Antrenare", rez["train_size"])
            r4.metric("Test", rez["test_size"])
            if "model_type" in rez:
                st.caption(f"Model: {rez['model_type']}")
            if "y_true" in rez and "y_pred" in rez:
                st.caption("Prezis vs. real (setul de test)")
                st.scatter_chart(pd.DataFrame({"real": rez["y_true"], "prezis": rez["y_pred"]}),
                                 x="real", y="prezis")
            if "loss_curve" in rez:
                st.caption("Curba de loss la antrenare")
                st.line_chart(pd.DataFrame({"loss": rez["loss_curve"]}))

               