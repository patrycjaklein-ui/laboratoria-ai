# Sprawozdanie z laboratorium 5. Rozpoznawanie odręcznie zapisanych cyfr

| Informacja | Wartość |
|---|---|
| Repozytorium | [patrycjaklein-ui/laboratoria-ai](https://github.com/patrycjaklein-ui/laboratoria-ai) |
| Aplikacja agenta | Codex, aplikacja desktopowa |
| Model językowy i poziom rozumowania | `gpt-6.2-sol`, średni (`medium`) |

## Podejście i wybór modelu

Zbudowaliśmy lokalny program, który przyjmuje obraz jednej cyfry w skali szarości i zwraca liczbę od 0 do 9. Obrazy miały już rozmiar 8 × 8, więc w obu modelach użyliśmy tych samych 64 jasności odczytanych wierszami i podzielonych przez 255. Zostawiliśmy obrazy bez progowania i centrowania, żeby sprawdzić, ile można uzyskać z dostarczonych pikseli. [Kod odczytu danych](data_loading.py)

Porównaliśmy k-NN i SVM z jądrem RBF. Przed poznaniem wyników ustaliliśmy, że wybierzemy SVM, jeśli rozpozna poprawnie co najmniej o pięć obrazów więcej. Przy mniejszej różnicy preferowałam k-NN, bo jego decyzję można prześledzić, oglądając najbliższe obrazy. Dopasowaliśmy 29 konfiguracji na 600 obrazach treningowych i sprawdziliśmy je na 200 walidacyjnych. SVM miał 196 trafień, a k-NN 193. Przewaga trzech trafień nie osiągnęła progu, więc wybraliśmy k-NN. Przy remisie konfiguracji k-NN zastosowaliśmy uzgodnioną kolejność: najpierw równe głosy, potem mniejsze `k`. Wygrało `k = 1`. [Kod porównania](compare_models.py) · [Wyniki walidacji](wyniki_walidacji.json)

Po zamknięciu wyboru dopasowaliśmy model na 800 obrazach z części treningowej i walidacyjnej. Zapis zawiera ich wektory pikseli i etykiety, więc do rozpoznania wystarczą zapisany model, kod, zależności i pojedynczy PNG. Zbiór testowy został użyty do oceny tego zapisu. [Kod dopasowania i predykcji](digit_model.py) · [Zapis modelu](model.joblib)

## Współpraca z agentem

Najpierw omówiliśmy zadanie bez implementowania. Później pracowaliśmy etapami i omawialiśmy wyniki przed przejściem dalej. Jedno z moich zleceń brzmiało:

> Zrealizuj teraz wyłącznie(!) pierwszy etap.

Chciałam najpierw sprawdzić odczyt danych, kolejność pikseli i działanie osobnego środowiska Pythona. Dzięki temu wiedziałam, że oba modele dostaną tak samo przygotowane dane. Po walidacji sprawdziliśmy też, co oznacza remis między `k = 1` i `k = 3`. Dla pokazanej cyfry 5 trzej sąsiedzi głosowali 9, 5 i 5, więc `k = 3` poprawiało tę odpowiedź. W całej walidacji poprawiło dwie odpowiedzi i zepsuło dwie inne. To utwierdziło mnie w wyborze `k = 1` zgodnie z ustaloną regułą. [Sprawdzenia danych](check_data.py) · [Wyniki walidacji](wyniki_walidacji.json)

Pierwszy etap agent zapisał omyłkowo w otwartym katalogu `lab-2-project/project`, poza właściwym repozytorium. Zapytałam o lokalizację, a po sprawdzeniu zleciłam skopiowanie pracy do `laboratoria-ai/lab5`. Agent utworzył tam nowe środowisko i ponownie uruchomił sprawdzenia. Wyniki się zgadzały, a sumy SHA-256 wszystkich 5837 plików w `lab1`–`lab4` pozostały takie same. Sprawdziliśmy też, że wszystkie 1005 plików z danymi i dokumentacją zgadza się bajtowo z oryginalnym ZIP-em. [Instrukcja odtworzenia](README.md) · [Sprawdzenia danych](check_data.py)

## Ocena i pomyłki

Na zbiorze testowym model rozpoznał poprawnie **193 z 200 obrazów (96,5%)** i popełnił **7 pomyłek**. Najczęściej mylił 9 z 4, co zdarzyło się dwukrotnie. Cyfrę 9 rozpoznał poprawnie na 17 z 20 obrazów. Pozostałe pomyłki to 1 → 8, 3 → 8, 6 → 5, 7 → 9 i 9 → 5. Sprawdziliśmy, że dla wszystkich 200 PNG pojedyncze rozpoznanie daje tę samą cyfrę co zapis w ocenie zbiorczej. [Przewidywania i macierz pomyłek](wyniki_testu.json) · [Kod oceny](evaluate_test.py)

Pomyłka 9 → 4 była dla mnie zrozumiała po obejrzeniu obrazu. Widać na nim mocną poprzeczną kreskę i prawą kreskę schodzącą w dół. Bardziej zastanowiło mnie 1 → 8, więc poprosiłam o pokazanie najbliższego sąsiada testowej jedynki `digit-d2fe87b2ce4d`. Okazała się nim treningowa ósemka `digit-36d6f0faa5f9`. Oba obrazy mają szeroki, jasny ślad przez środek. Odległość do tej ósemki wyniosła 1,339, a do najbliższej jedynki 1,502. Przy `k = 1` ta różnica wyjaśnia odpowiedź modelu. [Powiększenia błędnie rozpoznanych cyfr](bledy_testowe.png) · [Identyfikatory obrazów testowych](wyniki_testu.json)

## Sprawdzenia końcowe i decyzja

W świeżym środowisku na Windows z Pythonem 3.12.6 odtworzyliśmy model, oba pliki wyników i ilustrację pomyłek. Wszystkie cztery pliki były identyczne bajtowo. Opisaliśmy konfigurację i zapisaliśmy sprawdzone wersje zależności. Podczas przeglądu znaleźliśmy jeszcze jeden problem. Podanie JSON-a jako modelu wyświetlało techniczny traceback. Agent poprawił obsługę brakujących, uszkodzonych i niezgodnych plików. Po poprawce sprawdził siedem błędnych przypadków i porównał przewidywania dla wszystkich 1000 obrazów. Każda odpowiedź była taka sama jak przed zmianą, a sumy kontrolne modelu i wyników pozostały bez zmian. [Instrukcja](README.md) · [Wersje zależności](requirements.txt) · [Kod wczytywania modelu](digit_model.py#L26)

Przyjmuję rozwiązanie jako prototyp do rozpoznawania pojedynczych przygotowanych cyfr 8 × 8. Podstawą decyzji są działanie zapisanego modelu bez ponownego uczenia, odtworzenie całego przebiegu i wynik na oddzielnym zbiorze testowym. W teście było tylko 20 obrazów każdej cyfry. Nie sprawdzaliśmy działania na całych formularzach, zdjęciach z telefonu ani odtwarzalności na systemach innych niż Windows. Wynik przy takiej próbie nie określa skuteczności dla wszystkich stylów pisma. Zapis sesji znajduje się w [katalogu sesje](sesje/). Przed oddaniem pozostaje zapisanie plików w commicie.
