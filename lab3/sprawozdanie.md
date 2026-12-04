# Sprawozdanie z laboratorium 3 — lokalny klasyfikator spamu

[Repozytorium laboratoria-ai](https://github.com/patrycjaklein-ui/laboratoria-ai)

**Aplikacja** — Codex Desktop  
**Model** — `gpt-6.2-sol`  
**Poziom rozumowania** — średni (`medium`)

## 1. Delegacja

Poniżej przytaczam moje główne zlecenie dla Codexa.

> Rozumiem. Zostańmy na razie przy TF-IDF słów i bigramów, a ewentualną zmianę reprezentacji omówimy, jeśli wyniki będą słabe.
>
> Chciałabym, żebyś zrealizowała nasz plan z lab 2 zgodnie z ustalonymi sześcioma zleceniami i kryteriami. Wszystkie pliki rozwiązania zapisuj w lab3 w naszym repozytorium, zachowując oryginalne dane.
>
> Możesz samodzielnie wykonywać ustalone sprawdzenia, poprawiać błędy i ponawiać testy. Większe zmiany planu konsultuj ze mną (tłumacz też od razu co dana zmiana robi). Po każdym etapie pokaż mi rezultaty sprawdzeń i ewentualne problemy(tłumacz też od razu co dana zmiana robi).
>
> Za zakończone uznamy zadanie, gdy wszystkie ustalone kryteria odbioru zostaną spełnione.
>
> Zacznijmy od pierwszego zlecenia.

Po wykonaniu etapów poprosiłam jeszcze o sprawdzenie własnych wiadomości na zapisanym modelu. Następnie ustaliliśmy, że wyniki tych prób trafią do osobnego pliku w `results`, a model i próg zostaną zachowane.

## 2. Uzasadnienie organizacji pracy

Podzieliliśmy pracę na sześć etapów obejmujących sprawdzenie środowiska i danych, porównanie modeli, trening i zapis, odczyt modelu bez ponownego uczenia, ocenę końcową i sprawdzenie README w świeżym środowisku. Sumy SHA-256 pozwoliły potwierdzić, że pracujemy na dostarczonych danych. Przewidywanie uruchomiliśmy w nowym procesie bez danych treningowych jeszcze przed końcową oceną, żeby osobno sprawdzić zapis i odczyt modelu. Model i próg wybraliśmy wyłącznie na `train.csv`, dzięki czemu `validation.csv` posłużył do oceny gotowego rozwiązania. Uruchomienie instrukcji w świeżym środowisku sprawdziło, czy da się odtworzyć wyniki z samego README i plików projektu.

Chciałam zacząć od pierwszego zlecenia i omówić wynik każdego etapu przed przejściem dalej. Codex raportował wyniki po kolejnych etapach, ale wykonał całość w jednym przebiegu, bez przerwy na wspólne omówienie. Zwróciłam na to uwagę po zakończeniu.

## 3. Jeden konkretny moment wykorzystania feedbacku

Przed implementacją poprosiłam Codexa o sprawdzenie, czy wykryta niezgodność bibliotek rzeczywiście przeszkadza w ich użyciu. Sam import SciPy 1.11.4 przeszedł z ostrzeżeniem, ale import `scipy.sparse` zakończył się błędem przy NumPy 2.0.2. To był konkretny problem, bo TF-IDF korzysta z macierzy rzadkich.

Codex utworzył osobne środowisko `.venv` dla labu 3 i zainstalował w nim NumPy 1.26.4. Po powtórzeniu próby działały importy `scipy.sparse` i `TfidfVectorizer`, próbna wektoryzacja zwróciła macierz rzadką, a `pip check` potwierdził zgodność zależności. Poprawka dotyczyła tylko środowiska tego projektu.

## 4. Rezultat i ograniczenia rozwiązania

Przy limicie jednego fałszywego alarmu SVM wykrył w walidacji krzyżowej 53 z 60 spamów przy zerze fałszywych alarmów. Regresja wykryła 48 przy jednym alarmie. Limit trzech dał SVM tylko jeden dodatkowy wykryty spam, więc zgodnie z naszymi kryteriami wybraliśmy SVM i zostaliśmy przy limicie jednego. [Porównanie modeli](results/comparison.json)

Powstał lokalny klasyfikator z [zapisanym modelem](artifacts/spam-classifier.joblib) i [instrukcją uruchomienia](README.md). Klasyfikator analizuje tylko podany tekst lub dane z lokalnego pliku i zwraca etykietę. Nie łączy się ze skrzynką pocztową ani nie usuwa wiadomości. Na zbiorze walidacyjnym wykrył 19 z 20 spamów i poprawnie oznaczył wszystkie 40 zwykłych wiadomości. Precision wyniosło 100%, recall 95%, a F1 97,44%. [Wyniki oceny](results/evaluation.json) · [Plik z predykcjami](results/predictions.csv)

W czterech dodatkowych próbach trzy etykiety zgodziły się z moimi oczekiwaniami. Zwykła prośba o spotkanie otrzymała etykietę `ham`, a wiadomość o wygranej `spam`. Pytanie „Are you free tomorrow for a meeting?” zostało błędnie oznaczone jako `spam`. Po zmianie `free` na `available` model zwrócił `ham`. To pokazuje, że przy reprezentacji opartej na słowach i bigramach zmiana jednego słowa może odwrócić decyzję. Wyniki na małym, historycznym zbiorze anglojęzycznym opisują działanie na tej próbce. Po dodatkowych próbach nie zmienialiśmy modelu ani progu. [Dodatkowe próby](results/additional-trials.json)
