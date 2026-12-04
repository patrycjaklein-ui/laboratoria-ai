# Sprawozdanie z laboratorium 4 — ocena klasyfikatora spamu

[Repozytorium laboratoria-ai](https://github.com/patrycjaklein-ui/laboratoria-ai)

**Aplikacja** — Codex Desktop  
**Model** — `gpt-6.2-sol`  
**Poziom rozumowania** — średni (`medium`)

## 1. Cel i oceniany rezultat

Chciałam ustalić, czy lokalny klasyfikator z lab 3 spełnia wcześniejsze ustalenia i czy mamy na to wystarczające dowody. Program analizuje temat i treść wiadomości i zwraca etykietę `spam` lub `ham`. Oceniałam zapisany liniowy SVM z TF-IDF słów i bigramów. Priorytetem była ochrona zwykłej poczty przed oznaczeniem jako spam. [Plan z lab 2](../lab2/sprawozdanie.md) · [Projekt lab 3](../lab3/README.md) · [Delegacja](../lab3/sprawozdanie.md)

## 2. Ustalenia code review

[Wyniki dodatkowych sprawdzeń z lab 4](wyniki-sprawdzen.json)

- **Ryzyko oceny na danych treningowych.** Polecenie oceny przyjmuje `train.csv` i przy zwykłym uruchomieniu może nadpisać raport walidacyjny. Zapisany raport z lab 3 dotyczy właściwego zbioru, co potwierdzają jego suma SHA-256 i identyfikatory wszystkich 60 predykcji. Rozważyłam porównanie sumy pliku z sumą danych użytych do treningu. Taka blokada pozwoliłaby nadal oceniać nowe dane z etykietami. Dopuszczenie wyłącznie oryginalnego `validation.csv` ograniczyłoby tę możliwość. [Kod oceny](../lab3/classifier.py#L63)
- **Podobne wiadomości w obu zbiorach.** Cztery z 20 spamów walidacyjnych miały bardzo podobne odpowiedniki w treningu. Po ich pominięciu wykrywalność wyniosła 15/16 zamiast 19/20. To wynik pomocniczy. Żeby lepiej sprawdzić skuteczność na nowych kampaniach, można w przyszłości umieszczać całe grupy podobnych wiadomości po jednej stronie podziału, uczącej albo sprawdzającej. [Opis danych](../lab3/data/README.md) · [Predykcje](../lab3/results/predictions.csv)
- **Brak rozpoznanych cech.** Pusty tekst, same spacje i pojedyncze emoji dostały etykietę `ham`, bo TF-IDF nie znalazł żadnej znanej cechy, a stały wynik modelu był poniżej progu spamu. Każda wiadomość walidacyjna i każda z czterech dodatkowych prób miała rozpoznane cechy. Można zwracać komunikat o braku podstaw do oceny bez ponownego trenowania modelu. [Kod predykcji](../lab3/classifier.py#L34) · [Dodatkowe próby](../lab3/results/additional-trials.json)

## 3. Zgodność z celem i dowody

1. **Środowisko i dane.** W lokalnym środowisku działała wektoryzacja. Odczytano 180 rekordów treningowych i 60 walidacyjnych, a sumy kontrolne zgadzały się z manifestem. Sumy i liczebności nie mówią, czy zbiory zawierają podobne wiadomości. [Zapis kontroli](../lab3/sesje/rollout-2026-12-04T16-02-24-01a24193-f06e-72b0-b38e-a8359352b842.jsonl#L204) · [Manifest](../lab3/data/manifest.json)
2. **Wybór modelu i progu.** Oba modele porównano w pięciu podziałach `train.csv`. Przy limicie jednego alarmu SVM wykrył 53 spamy bez fałszywych alarmów, a regresja 48 przy jednym alarmie. To porównanie nie rozstrzyga, czy SVM zachowa przewagę na nowych danych. [Kod porównania](../lab3/modeling.py#L75) · [Raport](../lab3/results/comparison.json)
3. **Trening i zapis.** Na pełnym zbiorze treningowym dopasowano model i zapisano go razem z TF-IDF i progiem. Sam zapis nie potwierdza, że model działa po wczytaniu. [Kod treningu](../lab3/classifier.py#L16) · [Plik modelu](../lab3/artifacts/spam-classifier.joblib)
4. **Ponowne użycie modelu.** W nowym procesie bez danych treningowych dwie wiadomości otrzymały identyczne etykiety i wyniki liczbowe jak przed zapisem. Uważam, że nie trzeba powtarzać tej próby. Chciałam potwierdzić, że zapisany model można wczytać i użyć bez ponownego uczenia. Dwie próby nie wystarczają do oceny skuteczności, którą sprawdziliśmy osobno na 60 wiadomościach. [Zapis próby wczytania](../lab3/sesje/rollout-2026-12-04T16-02-24-01a24193-f06e-72b0-b38e-a8359352b842.jsonl#L241)
5. **Końcowa ocena.** Na `validation.csv` model wykrył 19 z 20 spamów i poprawnie oznaczył wszystkie 40 zwykłych wiadomości. Precision wyniosło 100%, recall 95%, a F1 97,44%. Wyniki opisują tę małą, historyczną próbkę i nie pozwalają oszacować skuteczności na współczesnej poczcie. [Raport oceny](../lab3/results/evaluation.json) · [Predykcje](../lab3/results/predictions.csv)
6. **Odtwarzalność.** W świeżym środowisku na Windowsie z Pythonem 3.12 wykonano instrukcję od instalacji zależności po predykcję. Pliki porównania, oceny i predykcji odtworzyły się bajt w bajt. Próba dotyczyła Windowsa i Pythona 3.12, a porównanie objęło tylko te trzy pliki. [Instrukcja](../lab3/README.md) · [Log odtworzenia](../lab3/sesje/rollout-2026-12-04T16-02-24-01a24193-f06e-72b0-b38e-a8359352b842.jsonl#L285)

## 4. Decyzja z uzasadnieniem

Przyjmuję rozwiązanie jako lokalny prototyp bez wprowadzania poprawek. Przyjęcie prototypu nie oznacza gotowości do obsługi rzeczywistej poczty. Dowody potwierdzają spełnienie sześciu kryteriów technicznych. Rozważane zabezpieczenia mogłyby pomóc przy kolejnych uruchomieniach i nietypowych wiadomościach. Podobieństwo części wiadomości ogranicza wnioski o nowych kampaniach, a wyniki odbioru odnoszą się do dostarczonych danych. Odnotowuję też, że w lab 3 wyniki kolejnych etapów były raportowane, ale zabrakło przerw na ich wspólne omówienie. [Przebieg pracy w lab 3](../lab3/sprawozdanie.md#2-uzasadnienie-organizacji-pracy)
