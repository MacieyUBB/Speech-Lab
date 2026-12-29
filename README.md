# SpeechLab — zaawansowane rozpoznawanie mowy

Projekt dydaktyczny w Pythonie: Whisper, VAD, znaczniki czasu słów, napisy SRT, WER z rozbiciem na S/D/I, CER i przetwarzanie katalogów. Korzysta z gotowego modelu — nie trenuje sieci od podstaw.

Autor projektu: Grochowski Maciej, nr albumu 66190.
GitHub: [@MacieyUBB](https://github.com/MacieyUBB).

## Szybki start w PyCharmies
1. Rozpakować ZIP i otworzyć katalog **SpeechLab** jako projekt.
2. Utworzyć interpreter virtualenv. Przykładowe środowiska to Python 3.11, 3.12 lub 3.14; Python 3.14 został sprawdzony na Windows.
3. W terminalu projektu wykonać:

```bash
python -m pip install -r requirements.txt
python main.py --help
```

4. Nagrać tekst z `data/tekst_do_nagrania.txt`, zapisać nagranie jako `data/audio/proba.wav`. W `data/references/proba.txt` zapisać to, co faktycznie wypowiedziano (łącznie z pomyłkami i powtórzeniami).
5. Uruchomić:

```bash
python main.py data/audio/proba.wav --reference data/references/proba.txt
```

W konfiguracji Run dla `main.py` wpisać powyższe argumenty w polu Parameters i ustawić Working directory na katalog SpeechLab. Uruchomienie bez argumentów wyświetli pomoc o wymaganym pliku.

## Katalog nagrań

Repozytorium zawiera 10 nagrań M4A wykorzystanych w eksperymentach: 7 rozwojowych i 3 testowe. Obsługiwane pliki audio mogą być śledzone przez Git. Pasujące wzorce tekstowe znajdują się w `data/references`.

```bash
python main.py data/audio/dev --references data/references/dev --model base
python main.py data/audio/dev --references data/references/dev --model tiny --beam-size 1
python main.py data/audio/dev --references data/references/dev --model small --no-vad
python main.py data/audio/test --references data/references/test --model small --beam-size 5
```

Wzorce mają tę samą ścieżkę względną i rozszerzenie `.txt`. Na przykład `audio/grupa/a.wav` odpowiada `references/grupa/a.txt`. Pliki o tym samym rdzeniu, np. a.wav i a.mp3, współdzielą wzorzec. Nie umieszczać kopii tego samego nagrania jako oddzielnych przykładów w ocenie.

Każde uruchomienie tworzy nowy katalog w `wyniki/`. Zawiera `wyniki.csv`, `podsumowanie.json` oraz osobny katalog wyników każdego nagrania: TXT, JSON i SRT. Błąd pojedynczego pliku nie zatrzymuje pozostałych. Kod zakończenia 1 oznacza błąd lub niekompletną zamówioną ocenę; szczegóły znajdują się w raportach i terminalu.

## Model i urządzenie
Domyślnie `base`, język polski, CPU int8. `--language auto` włącza automatyczne wykrywanie języka. `--model` może wskazywać obsługiwany model albo lokalny katalog modelu CTranslate2. Pierwsze uruchomienie standardowej nazwy pobiera wagi z internetu; paczka nie zawiera wag. Po pobraniu model może działać lokalnie. Sam dźwięk jest przetwarzany lokalnie.

```bash
python main.py data/audio/proba.wav --model small --device cuda
```

GPU wymaga zgodnych sterowników i bibliotek CUDA/cuDNN obsługiwanych przez zainstalowany CTranslate2. W razie błędów bibliotek GPU użyć `--device cpu` i sprawdzić aktualną instrukcję faster-whisper. Zależności mają zakres wersji, nie są pełnym zamrożonym środowiskiem. Po udanej instalacji zapisać `python -m pip freeze > requirements-lock.txt` dla odtworzenia eksperymentów na zgodnej platformie.

## Jak czytać wyniki
- WER = (zamiany + usunięcia + wstawienia) / liczba słów wzorca. Może przekroczyć 100%.
- CER = odległość edycyjna znaków / liczba znaków wzorca. Używa tej samej normalizacji co WER; znaki interpunkcyjne są zastępowane spacjami, a słowa łączone pojedynczymi spacjami.
- Normalizacja: Unicode NFC, małe litery, interpunkcja zamieniana na spacje. Cyfry nie są rozwijane słownie. `25` i `dwadzieścia pięć` są różnymi zapisami.
- Pusty wzorzec nie ma WER. Dla ciszy osobno ocenić fałszywie wygenerowane słowa; nie dopisywać sztucznych słów do wzorca.
- Corpus WER i CER obejmują wyłącznie pliki z poprawnym wzorcem; są liczone z łącznych błędów i łącznej długości wzorców, nie jako średnia z wyników poszczególnych nagrań. Zawsze sprawdzać licznik `evaluated`.
- RTF = czas przetwarzania / czas audio przed VAD. Wynik poniżej 1 oznacza szybciej niż długość nagrania, ale nie oznacza obsługi strumienia w czasie rzeczywistym.
- Pomiar obejmuje odczyt/dekodowanie, VAD i iterację po segmentach. Nie obejmuje ładowania modelu ani zapisu wyników. Osobno zapisano czas ładowania, który przy pierwszym uruchomieniu może obejmować pobieranie.
- Czasy CPU/GPU porównywać przy tych samych warunkach. Wykonać rozgrzewkę i kilka powtórzeń; mały zbiór nie uzasadnia mocnych wniosków.
- Probability słowa nie jest skalibrowaną gwarancją poprawności. Znaczniki czasu są przybliżone. VAD może pominąć cichą mowę.
- SRT jest prostym eksportem segmentów, bez ograniczania długości wierszy.

## Budowa projektu
`main.py`: uruchomienie. `speechlab/cli.py`: argumenty i eksperyment. `recognizer.py`: adapter modelu. `metrics.py`: algorytm oceny. `export.py`: zapis wyników. Testy są niezależne od pobierania modelu i nie wymagają GPU.

```bash
python -m unittest discover -s tests -v
```

Testy sprawdzają metryki, eksport i przebieg pracy na kontrolowanym zastępniku modelu. Nie dowodzą jakości rozpoznawania rzeczywistej mowy. Inferencję na dostarczonym zbiorze oraz wyniki eksperymentów opisano w `RAPORT.md`.

## Źródło API
https://github.com/SYSTRAN/faster-whisper

Zadania i punktacja: `ZADANIA_DLA_STUDENTOW.md`.
