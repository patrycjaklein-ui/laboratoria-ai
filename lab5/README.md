# Laboratorium 5. Rozpoznawanie odręcznie zapisanych cyfr

Program rozpoznaje pojedyncze cyfry od 0 do 9 na obrazach PNG 8 × 8 w skali szarości. Działa lokalnie na CPU i jest uruchamiany z terminala.

## Środowisko i dane

Pełne odtworzenie sprawdzono na Windows w PowerShellu z Pythonem 3.12.6. Polecenia poniżej uruchamiaj w katalogu `lab5`. Instalacja zależności wymaga dostępu do indeksu pakietów Pythona. W `requirements.txt` zapisano sprawdzone wersje zależności bezpośrednich i pośrednich.

Przygotuj oryginalny plik `lab-5-data.zip` z materiałów do zadania. W pierwszej linii wpisz własną ścieżkę do tego pliku. Rozpakowanie wykona się przy pierwszym uruchomieniu, jeśli katalog `dataset` jeszcze nie istnieje.

```powershell
$lab5Archive = 'C:\sciezka\do\lab-5-data.zip'
if (-not (Test-Path -LiteralPath $lab5Archive -PathType Leaf)) {
    throw 'Ustaw $lab5Archive na ścieżkę do oryginalnego lab-5-data.zip.'
}
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath 'dataset')) {
    .\.venv\Scripts\python.exe -m zipfile -e $lab5Archive dataset
}
```

W `dataset/data/` są obrazy i oryginalne pliki CSV. W `dataset/README.md` jest opis dołączony do archiwum. Kopia danych i środowisko są wyłączone ze śledzenia przez Git.

## Sprawdzenie danych

```powershell
.\.venv\Scripts\python.exe -X utf8 check_data.py $lab5Archive
```

Skrypt powinien potwierdzić zgodność 1005 plików z ZIP-em, podział 600/200/200 oraz odczyt 1000 obrazów. Sprawdza też kolejność i skalę 64 pikseli oraz komunikaty dla złych wymiarów i brakującego pliku.

## Porównanie modeli na walidacji

```powershell
.\.venv\Scripts\python.exe -X utf8 compare_models.py
```

Skrypt dopasowuje konfiguracje na `train.csv` i porównuje je na `validation.csv`. Oczekiwane wyniki najlepszych konfiguracji to 193/200 dla k-NN i 196/200 dla SVM. Przewaga SVM wynosi trzy trafienia, więc według przyjętego progu pięciu trafień wybrany model to k-NN z `k = 1`.

W `wyniki_walidacji.json` są wyniki 29 konfiguracji, przewidywania dwóch najlepszych konfiguracji dla 200 obrazów, macierze pomyłek i wynik reguły wyboru.

## Dopasowanie i rozpoznawanie pojedynczego obrazu

Aby odtworzyć dopasowanie, uruchom:

```powershell
.\.venv\Scripts\python.exe -X utf8 digit_model.py fit
```

Polecenie `fit` zapisuje `model.joblib` po dopasowaniu k-NN z `k = 1` na 600 obrazach z `train.csv` i 200 z `validation.csv`. Plik zawiera parametry i stan klasyfikatora, w tym 800 przeskalowanych wektorów pikseli wraz z etykietami, opis wejścia i nazwy wykorzystanych podziałów. Skrypt porównuje przewidywania dla sześciu obrazów przed zapisem i po wczytaniu.

Jeśli masz już `model.joblib`, możesz od razu uruchomić rozpoznawanie:

```powershell
.\.venv\Scripts\python.exe -X utf8 digit_model.py predict .\dataset\data\images\digit-3dca758e468c.png
```

Dla podanego obrazu polecenie powinno wypisać `5`. Możesz podać ścieżkę do innego PNG 8 × 8 w 8-bitowej skali szarości. Do rozpoznawania wystarczą `digit_model.py`, `data_loading.py`, zapis modelu, zależności i obraz wejściowy. Oba polecenia przyjmują opcjonalne `--model` ze ścieżką do innego pliku zapisu.

## Końcowa ocena na zbiorze testowym

```powershell
.\.venv\Scripts\python.exe -X utf8 evaluate_test.py
```

Skrypt wczytuje zapisany model. Oczekiwany wynik to 193/200 trafień (96,5%) i siedem pomyłek. Plik `wyniki_testu.json` zawiera przewidywania z identyfikatorami, skuteczność, macierz pomyłek i sumę SHA-256 ocenionego modelu. W macierzach wiersze odpowiadają prawidłowym etykietom, a kolumny przewidywaniom. Plik `bledy_testowe.png` pokazuje do czterech błędnie rozpoznanych obrazów, po jednym z najczęstszych typów pomyłek.
