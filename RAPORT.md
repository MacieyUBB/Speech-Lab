# Raport z laboratorium SpeechLab

## Cel

Porównano gotowe modele Whisper w polskiej transkrypcji. Projekt wykonuje inferencję; nie trenuje ani nie dostraja wag modelu. Konfigurację wybierano na zbiorze rozwojowym, a końcową ocenę wykonano na odłożonym zbiorze testowym.

## Środowisko

- System: Windows 11 Home, 64-bit
- Procesor: AMD Ryzen 5 3600
- Pamięć RAM: 15,9 GB
- Karta graficzna: AMD Radeon RX 5700; nieużywana, inferencja wykonana na CPU
- Python: 3.14.7
- `faster-whisper`: 1.2.1
- `ctranslate2`: 4.9.5
- PyAV: 18.1.1
- Obliczenia: CPU, `int8`

Dokładne wersje pakietów zapisano w `requirements-lock.txt`. Wymaganie `av<19` w `requirements.txt` zapobiega niezgodności dekodera M4A w PyAV 19 z używanym `faster-whisper`.

## Dane i procedura

Użyto 10 nagrań M4A: 7 rozwojowych i 3 testowych. Zbiór rozwojowy zawiera nagrania czyste, szybsze, z pauzami, z łagodnym szumem oraz teksty techniczne i liczbowe. Tekst dla pierwszych czterech próbek był ten sam, nagrany ponownie w różnych warunkach. Zbiór testowy zachowano do oceny wybranej konfiguracji.

Wzorce tekstowe przygotowano na podstawie ustalonych skryptów. Jeśli nagranie różni się od skryptu wskutek pomyłki lub zmiany słów, wzorzec należy poprawić — WER i CER mierzą zgodność z wzorcem, a nie samą jakość brzmienia.
Wszystkie próbki pochodzą od jednego mówcy, więc wyniki nie opisują różnic między osobami.

Porównano modele przy `beam_size=5` i włączonym VAD. Następnie dla najlepszego modelu zmieniano po jednym parametrze: `beam_size=1` przy włączonym VAD oraz wyłączono VAD przy `beam_size=5`. Najniższy zaobserwowany WER na zbiorze rozwojowym wyznaczył konfigurację końcowego testu.

## Wyniki zbioru rozwojowego

Wyniki corpus WER i CER są liczone z łącznej liczby błędów i łącznej długości wzorców, a nie jako średnia z procentów poszczególnych nagrań. RTF to czas przetwarzania podzielony przez czas audio; nie obejmuje ładowania modelu.

| Model | Beam size | VAD | WER | CER | RTF |
|---|---:|:---:|---:|---:|---:|
| tiny | 5 | tak | 30,30% (50/165 słów) | 14,81% (191/1290 znaków) | 0,049 |
| base | 5 | tak | 20,00% (33/165 słów) | 11,16% (144/1290 znaków) | 0,084 |
| small | 5 | tak | **9,09% (15/165 słów)** | **6,98% (90/1290 znaków)** | 0,240 |
| small | 1 | tak | 9,70% (16/165 słów) | 7,36% (95/1290 znaków) | 0,203 |
| small | 5 | nie | 9,70% (16/165 słów) | 7,52% (97/1290 znaków) | 0,251 |

Najlepszy wynik rozwojowy uzyskał `small`, `beam_size=5`, VAD włączony. `beam_size=1` nieznacznie zwiększył WER i CER. Wyłączenie VAD również nieznacznie pogorszyło oba wyniki w tym zbiorze.

## Końcowy test

Wybraną konfigurację — `small`, `beam_size=5`, VAD włączony — oceniono na trzech niewykorzystanych wcześniej nagraniach:

- Corpus WER: **7,81%** (5/64 słów)
- Corpus CER: **0,85%** (4/470 znaków)
- Corpus RTF: **0,355**
- Przetworzone i ocenione nagrania: 3/3

Przykłady rozbieżności: w szybkim nagraniu model zamienił „długie zdanie” na „długie zdania” oraz „kolejność” na „klejność”. W nagraniu z tłem rozpoznał „Mówię” jako „Mówią” i połączył „od głosu” w „odgłosu”. Pierwsze testowe nagranie uzyskało WER 0%.

## Interpretacja i ograniczenia

- Większy model poprawił wyniki na tym zbiorze, ale na CPU miał wyższy RTF: `small` przetwarzał dźwięk wolniej niż `tiny` i `base`. Wszystkie zmierzone RTF były poniżej 1, czyli w tych przebiegach czas przetwarzania był krótszy niż czas nagrania; nie oznacza to obsługi strumienia na żywo.
- Zbiór jest mały: 165 słów referencyjnych w rozwoju i 64 w teście. Wyniki są orientacyjne i nie uzasadniają mocnych wniosków o ogólnej jakości modelu.
- Wykonano po jednym przebiegu na konfigurację, bez serii powtórzeń i formalnej rozgrzewki. Czasy RTF zależą od obciążenia CPU i należy traktować je orientacyjnie.
- Normalizacja nie rozwija liczb zapisanych cyframi. Dlatego rozpoznanie „29”, „9.30” i „25” może różnić się od wzorca zawierającego „dwudziestego dziewiątego”, „dziewiątej trzydzieści” i „dwadzieścia pięć”, mimo podobnej treści wypowiedzi. To wpływa na WER i CER.
- CER liczy odległość edycyjną na znormalizowanym tekście, ze spacjami między słowami. Wskaźnik probability słowa nie jest gwarancją poprawności.
