SpeechLab — instrukcja uruchomienia i zawartość oddawanej pracy

Repozytorium GitHub:
https://github.com/MacieyUBB/Speech-Lab

Autor projektu:
Grochowski Maciej
Nr albumu: 66190
MacieyUBB (GitHub)

Zawartość projektu:
- main.py oraz pakiet speechlab/ — program do rozpoznawania mowy;
- tests/ — testy jednostkowe i integracyjne;
- data/audio/dev/ — 7 nagrań rozwojowych w formacie M4A;
- data/audio/test/ — 3 nagrania testowe w formacie M4A;
- data/references/ — transkrypcje referencyjne dopasowane nazwami do nagrań;
- RAPORT.md — środowisko, procedura eksperymentów, wyniki i ograniczenia;
- requirements.txt oraz requirements-lock.txt — zależności projektu i ich dokładne wersje;
- wyniki/ — zapisane raporty CSV, JSON oraz transkrypcje z uruchomień.

Wymagania:
- Windows 64-bit;
- Python 3.14.7 (na tej wersji wykonano eksperymenty);
- dostęp do internetu przy pierwszym uruchomieniu, aby pobrać wagi modelu Whisper.

Projekt wykonuje inferencję na CPU. Karta AMD Radeon RX 5700 nie jest używana przez konfigurację CUDA tego projektu. Audio jest dekodowane lokalnie przez faster-whisper.

Instalacja
----------

Otworzyć terminal w katalogu SpeechLab i wykonać:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt

Testy
-----

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

Odtworzenie eksperymentów
-------------------------

Polecenia uruchamiać z głównego katalogu SpeechLab. Przykładowe porównanie modeli na zbiorze rozwojowym:

    .\.venv\Scripts\python.exe main.py data\audio\dev --references data\references\dev --output wyniki --model tiny --device cpu --beam-size 5
    .\.venv\Scripts\python.exe main.py data\audio\dev --references data\references\dev --output wyniki --model base --device cpu --beam-size 5
    .\.venv\Scripts\python.exe main.py data\audio\dev --references data\references\dev --output wyniki --model small --device cpu --beam-size 5

Porównanie beam size i VAD dla modelu small:

    .\.venv\Scripts\python.exe main.py data\audio\dev --references data\references\dev --output wyniki --model small --device cpu --beam-size 1
    .\.venv\Scripts\python.exe main.py data\audio\dev --references data\references\dev --output wyniki --model small --device cpu --beam-size 5 --no-vad

Końcowa ocena na odłożonym zbiorze testowym:

    .\.venv\Scripts\python.exe main.py data\audio\test --references data\references\test --output wyniki --model small --device cpu --beam-size 5

Każde polecenie tworzy nowy podkatalog w wyniki/ z wynikami CSV i JSON oraz plikami TXT, SRT i JSON dla poszczególnych nagrań. Zapisane wyniki dołączono do paczki; ponowne uruchomienie tworzy kolejne katalogi wynikowe.

Wyniki opisano również w RAPORT.md. Zbiór zawiera 7 próbek rozwojowych i 3 testowe; podział oraz ograniczenia małego zbioru są omówione w raporcie. Wzorce tekstowe należy traktować jako transkrypcję tego, co faktycznie słychać w nagraniu. Jeśli pojawi się rozbieżność, należy poprawić odpowiedni plik TXT przed ponownym liczeniem WER/CER.

Szczegóły opcji programu znajdują się w README.md.
