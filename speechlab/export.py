"""Eksport tekstu, napisów SRT i danych do dalszej analizy."""
import json


def timestamp(seconds):
    milliseconds = max(0, round(seconds * 1000))
    hours, rest = divmod(milliseconds, 3600000)
    minutes, rest = divmod(rest, 60000)
    seconds, milliseconds = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def save(result, directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "transkrypcja.txt").write_text(result["text"] + "\n", encoding="utf-8")
    subtitles = []
    for i, s in enumerate(result["segments"], 1):
        subtitles.append(f"{i}\n{timestamp(s['start'])} --> {timestamp(s['end'])}\n{s['text']}\n\n")
    (directory / "napisy.srt").write_text("".join(subtitles), encoding="utf-8")
    (directory / "raport.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
