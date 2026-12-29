"""Ocena transkrypcji niezależna od modelu rozpoznawania."""
import re
import unicodedata


def normalize(text):
    text = unicodedata.normalize("NFC", text).lower()
    return re.sub(r"[^\w\s]|_", " ", text).split()


def _edit_distance(reference, hypothesis):
    previous = list(range(len(hypothesis) + 1))
    for i, item in enumerate(reference, 1):
        current = [i]
        for j, candidate in enumerate(hypothesis, 1):
            current.append(min(previous[j] + 1,
                               current[j - 1] + 1,
                               previous[j - 1] + int(item != candidate)))
        previous = current
    return previous[-1]


def evaluate(reference, hypothesis):
    """WER, CER i składowe WER po wspólnej normalizacji tekstu.

    Każda komórka przechowuje (koszt, zamiany, usunięcia, wstawienia).
    Przy remisie preferowana jest ścieżka diagonalna, następnie usunięcie.
    Różne optymalne dopasowania mogą mieć inne S/D/I, ale ten sam WER.
    CER liczy edycje znaków w znormalizowanym tekście ze spacjami między
    słowami. Pamięć O(M), czas O(N*M). Pusty wzorzec jest nieprawidłowy.
    """
    ref, hyp = normalize(reference), normalize(hypothesis)
    if not ref:
        raise ValueError("Wzorzec nie zawiera słów po normalizacji.")
    previous = [(j, 0, 0, j) for j in range(len(hyp) + 1)]
    for i, word in enumerate(ref, 1):
        current = [(i, 0, i, 0)]
        for j, candidate in enumerate(hyp, 1):
            cost, s, d, ins = previous[j - 1]
            delta = int(word != candidate)
            diagonal = (cost + delta, s + delta, d, ins)
            cost, s, d, ins = previous[j]
            deletion = (cost + 1, s, d + 1, ins)
            cost, s, d, ins = current[j - 1]
            insertion = (cost + 1, s, d, ins + 1)
            current.append(min((diagonal, deletion, insertion), key=lambda x: x[0]))
        previous = current
    edits, substitutions, deletions, insertions = previous[-1]
    ref_chars, hyp_chars = " ".join(ref), " ".join(hyp)
    character_edits = _edit_distance(ref_chars, hyp_chars)
    return dict(wer=edits / len(ref), edits=edits,
                substitutions=substitutions, deletions=deletions,
                insertions=insertions, reference_words=len(ref),
                recognized_words=len(hyp),
                cer=character_edits / len(ref_chars),
                character_edits=character_edits,
                reference_characters=len(ref_chars),
                recognized_characters=len(hyp_chars))
