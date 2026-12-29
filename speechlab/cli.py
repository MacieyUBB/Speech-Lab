"""Obsługa jednego nagrania lub katalogu oraz agregacja wyników."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4

from .export import save
from .metrics import evaluate
from .recognizer import Config, Recognizer

EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".mp4", ".webm"}


def main(argv=None):
    parser = argparse.ArgumentParser(description="SpeechLab – rozpoznawanie i ocena mowy")
    parser.add_argument("audio", type=Path, help="Plik lub katalog nagrań (rekurencyjnie)")
    parser.add_argument("--reference", type=Path, help="Plik TXT dla pojedynczego nagrania")
    parser.add_argument("--references", type=Path, help="Katalog wzorców dla katalogu audio")
    parser.add_argument("--output", type=Path, default=Path("wyniki"))
    parser.add_argument("--model", default="base")
    parser.add_argument("--language", default="pl", help="Kod języka lub auto")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--no-vad", action="store_true")
    args = parser.parse_args(argv)
    if not args.audio.exists():
        parser.error("Nie znaleziono pliku lub katalogu audio.")
    if args.beam_size < 1:
        parser.error("beam-size musi być dodatni.")
    batch = args.audio.is_dir()
    if args.reference and (batch or args.references):
        parser.error("--reference jest tylko dla pojedynczego pliku; użyj --references dla katalogu.")
    if args.references and (not batch or not args.references.is_dir()):
        parser.error("--references wymaga katalogu audio i istniejącego katalogu wzorców.")
    if args.reference and not args.reference.is_file():
        parser.error("Nie znaleziono pliku referencyjnego.")
    files = sorted(p for p in args.audio.rglob("*")
                   if p.is_file() and p.suffix.lower() in EXTENSIONS) if batch else [args.audio]
    if not files:
        parser.error("Brak obsługiwanych nagrań w katalogu.")

    config = Config(args.model, args.language, args.device, args.beam_size, not args.no_vad)
    try:
        print(f"Ładowanie modelu {config.model} ({config.device})...")
        recognizer = Recognizer(config)
    except Exception as error:
        print(f"Nie można załadować modelu: {error}", file=sys.stderr)
        print("Sprawdź instalację zależności, dostęp do modelu i konfigurację urządzenia.", file=sys.stderr)
        return 1

    # Każdy eksperyment ma osobny katalog, więc kolejne uruchomienie nie nadpisuje wyników.
    run = args.output / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    rows, errors, evaluations = [], [], []
    for path in files:
        relative = path.relative_to(args.audio) if batch else Path(path.name)
        print(f"Rozpoznawanie: {relative}")
        try:
            result = recognizer.transcribe(path)
            reference = (args.references / relative.with_suffix(".txt")) if args.references else args.reference
            status = "not_requested"
            if reference is not None:
                if reference.is_file():
                    try:
                        score = evaluate(reference.read_text(encoding="utf-8-sig"), result["text"])
                        result["evaluation"] = score
                        status = "ok"
                    except (ValueError, OSError, UnicodeError) as error:
                        status = "invalid_reference"
                        result["evaluation_error"] = str(error)
                else:
                    status = "missing_reference"
            result["evaluation_status"] = status
            # Zachowanie rozszerzenia zapobiega kolizji a.wav z a.mp3.
            save(result, run / "nagrania" / relative)
            if "evaluation" in result:
                evaluations.append(result["evaluation"])
            rows.append(dict(file=str(relative), audio_seconds=result["audio_seconds"],
                             processing_seconds=result["processing_seconds"], rtf=result["rtf"],
                             wer=result.get("evaluation", {}).get("wer", ""),
                             cer=result.get("evaluation", {}).get("cer", ""),
                             evaluation_status=status))
            print(result["text"] or "[Brak rozpoznanej mowy]")
        except Exception as error:
            errors.append({"file": str(relative), "error": str(error)})
            print(f"Błąd pliku {relative}: {error}", file=sys.stderr)

    columns = ["file", "audio_seconds", "processing_seconds", "rtf", "wer", "cer", "evaluation_status"]
    with (run / "wyniki.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    words = sum(e["reference_words"] for e in evaluations)
    edits = sum(e["edits"] for e in evaluations)
    characters = sum(e["reference_characters"] for e in evaluations)
    character_edits = sum(e["character_edits"] for e in evaluations)
    duration = sum(r["audio_seconds"] for r in rows)
    elapsed = sum(r["processing_seconds"] for r in rows)
    summary = dict(requested=len(files), successful=len(rows), failed=len(errors),
                   evaluated=len(evaluations), corpus_wer=edits / words if words else None,
                   total_reference_words=words, total_edits=edits,
                   corpus_cer=character_edits / characters if characters else None,
                   total_reference_characters=characters,
                   total_character_edits=character_edits,
                   corpus_rtf=elapsed / duration if duration > 0 else None,
                   config=vars(config), model_load_seconds=recognizer.load_seconds,
                   errors=errors)
    (run / "podsumowanie.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Zapisano: {run.resolve()}")
    print(f"Przetworzono: {len(rows)}/{len(files)}; oceniono WER/CER: {len(evaluations)}")
    # Brak/nieprawidłowy wzorzec nie jest traktowany jako poprawny wynik oceny.
    incomplete = bool(args.reference or args.references) and len(evaluations) != len(files)
    return 1 if errors or incomplete else 0
