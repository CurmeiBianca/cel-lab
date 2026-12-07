# Experiment AI 

## Întrebarea

Câte celule active (starea 1) vor exista după încă o generație? Experimentul tratează cazul **X = activ, N = 1** al întrebării despre numărul de celule de un anumit tip după N generații.

## Dataset și antrenare

Am rulat 100 de simulări Game of Life pe grile de 20 × 20, fiecare cu 30 de pași. Pentru fiecare simulare, densitatea inițială a fost aleasă aleator între 0,10 și 0,60, cu seed 0.

`data/dataset.py` extrage câte un rând pentru fiecare tranziție între două generații consecutive. Intrările descriu generația curentă prin indicele ei, dimensiunile grilei, numărul total de celule, numărul și densitatea celulelor active, numărul de celule inactive și numărul de celule schimbate față de generația anterioară. Ținta `target_active_cells_next` este numărul de celule active din generația următoare, calculat de simulator. CSV-ul păstrează aceste valori agregate.

Datasetul are **3.000 de tranziții**. Ținta variază de la 0 la 177 de celule active, cu o medie de 58,91. Numărul mediu de celule active din grilele de intrare scade de la 141,77 la generația 0 la 62,52 la generația 10 și la 42,55 la generația 29.

Rețeaua `MLPRegressor` are două straturi ascunse, cu 32 și 16 neuroni. Pipeline-ul standardizează intrările și ținta pe datele de antrenare și convertește apoi predicțiile în număr de celule. Împărțirea folosește ID-ul simulării și seed 42. Toate tranzițiile unei simulări sunt în același set.

## Rezultate

Am antrenat modelul pe 2.400 de tranziții din 80 de simulări și l-am evaluat pe 600 de tranziții din celelalte 20 de simulări. Pentru comparație, predicția de referință păstrează numărul curent de celule active. Erorile sunt exprimate în celule.

| Metodă | MAE | RMSE |
|---|---:|---:|
| Rețea neuronală MLP | **5,54** | **7,81** |
| Păstrarea numărului curent | 6,49 | 12,50 |

Pe acest set de test, rețeaua greșește în medie cu 5,54 celule, iar ambele erori sunt mai mici decât ale predicției de referință. MLP-ul folosește caracteristici agregate ale grilei și produce estimări reale, care pot fi fracționare sau ușor negative în apropiere de zero. Măsurătorile de mai sus se referă la Game of Life pe grile de 20 × 20.

## Reproducerea experimentului

Pornește aplicația cu `streamlit run app/ui.py`. În secțiunea **5. Experiment AI**, lasă setările implicite pentru Game of Life și apasă **Generează dataset**, apoi **Antrenează și evaluează**. Interfața afișează distribuția în timp a numărului mediu de celule active, MAE, RMSE, predicțiile față de valorile reale și curba erorii de antrenare.

Datasetul se salvează în `data/datasets/cell_activity.csv`, iar pipeline-ul antrenat în `data/datasets/model.joblib`. Generarea datasetului rulează propriile simulări și este disponibilă și când opțiunea de salvare a istoricului simulatorului este debifată.

Măsurătorile au fost obținute cu scikit-learn 1.9.1 și NumPy 2.5.5.
