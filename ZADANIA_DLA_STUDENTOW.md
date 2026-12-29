# Laboratorium: rozpoznawanie mowy

## Cel
Zbudować i ocenić system ASR wykorzystujący gotowy model. Wyjaśnić różnicę między inferencją, doborem parametrów a trenowaniem modelu. Projekt realizuje inferencję; nie dostraja wag Whispera.

## Przebieg (około 3–5 godzin)
1. Uruchomić program dla własnego nagrania. Otworzyć TXT, SRT i JSON. Wyjaśnić strukturę słów i segmentów.
2. Przygotować co najmniej 10 krótkich nagrań z dokładnymi wzorcami: czysta mowa, szybka mowa, szum, pauzy i słownictwo techniczne. Oddzielić nagrania rozwojowe od końcowego testu. W miarę możliwości rozdzielić też mówców.
3. Na zbiorze rozwojowym porównać modele tiny, base i small. Następnie zbadać beam_size 1 i 5 oraz VAD włączony/wyłączony. Zmieniać jeden parametr naraz.
4. Zestawić WER i RTF. WER zbioru obliczać jako sumę błędów / sumę słów wzorców. Nie zastępować go średnią procentów z nagrań o różnych długościach.
5. Przeanalizować zamiany, usunięcia i wstawienia. Sprawdzić liczby i nazwy własne. Wyjaśnić wpływ normalizacji na ocenę.
6. Wybrać konfigurację i ocenić ją na niewykorzystywanym wcześniej zbiorze testowym. Sporządzić raport z ograniczeniami.

## Rozszerzenia implementacyjne
- Dodać CER, czyli błąd znakowy, i testy jego poprawności.
- Dodać wykres WER–RTF z raportów wielu eksperymentów.
- Dodać nagrywanie mikrofonu z kontrolą przesterowania.
- Rozbudować napisy: ograniczyć długość wierszy i czas ekspozycji.
- Wskazywać słowa o niskim probability do ręcznej kontroli; sprawdzić empirycznie, czy są błędne.
- Dodać kontrolowany szum dla kilku SNR. Zachować oryginał i identyczny tekst referencyjny.

## Oddanie
Kod, wersje zależności (pip freeze), opis sprzętu, tabela konfiguracji i wyników, przykłady błędów oraz wnioski. Nie załączać .venv ani pobranych wag modelu.

## Punktacja (100 pkt)
Przygotowanie danych i podział: 20. Poprawne uruchomienie i interpretacja wyników: 15. Eksperymenty: 25. Rozszerzenie i testy: 20. Analiza błędów i raport: 20.
