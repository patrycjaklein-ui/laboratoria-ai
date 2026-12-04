# Laboratorium 3 — lokalny klasyfikator spamu

Klasyfikator przyjmuje temat i treść wiadomości i zwraca etykietę `spam` lub `ham`. Dane w `data/` są kopiami plików z laboratorium 2. `dataset.py` sprawdza ich sumy SHA-256, kolumny, liczebności i rozdzielenie identyfikatorów.

## Uruchomienie na Windowsie

Otwórz PowerShell w katalogu `lab3`. Wymagany jest Python 3.12 z launcherem `py`. Polecenia korzystają bezpośrednio z interpretera projektu, więc aktywacja środowiska jest zbędna.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B dataset.py
```

## Porównanie, trening i ocena

```powershell
.\.venv\Scripts\python.exe -B modeling.py
.\.venv\Scripts\python.exe -B classifier.py train
.\.venv\Scripts\python.exe -B classifier.py evaluate
```

`modeling.py` porównuje regresję logistyczną i liniowy SVM w pięciu stratyfikowanych podziałach `train.csv`. Oba modele korzystają z TF-IDF słów i bigramów. Słownik i wagi TF-IDF w każdym podziale powstają na jego części treningowej. `results/comparison.json` zawiera progi i wyniki dla limitów 0, 1 i 3 fałszywych alarmów.

Przy limicie jednego alarmu SVM wykrył 53 z 60 spamów i popełnił 0 fałszywych alarmów. Regresja wykryła 48 spamów przy jednym alarmie. Limit trzech dał SVM jeden dodatkowy wykryty spam, więc przyjęto limit jednego. `train` dopasowuje wybrany model na całym `train.csv` i zapisuje TF-IDF, model oraz próg w `artifacts/spam-classifier.joblib`.

`evaluate` wczytuje ten plik i stosuje zapisany próg do `validation.csv`. Tworzy `results/predictions.csv` z identyfikatorem, rzeczywistą etykietą, przewidywaniem i wynikiem liczbowym oraz `results/evaluation.json` z metrykami i macierzą pomyłek. W zapisanym raporcie model wykrył 19 z 20 spamów i poprawnie sklasyfikował 40 z 40 wiadomości `ham`. Kolejne uruchomienia treningu, porównania i oceny nadpisują odpowiednie pliki wynikowe.

## Przewidywanie z zapisanego modelu

Mając przygotowane środowisko i plik `artifacts/spam-classifier.joblib`, uruchom:

```powershell
.\.venv\Scripts\python.exe -B classifier.py predict --text 'Subject: Earn cash now. Limited time offer, click here for your free prize.'
```

Polecenie wczytuje gotowy model i zwraca JSON z polami `prediction` i `score`. Do jego uruchomienia wystarczy treść wiadomości. `score` jest wynikiem funkcji decyzyjnej SVM. Wynik co najmniej równy zapisanemu progowi daje etykietę `spam`.
