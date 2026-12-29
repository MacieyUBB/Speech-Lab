"""Adapter modelu: oddziela inferencję od CLI, metryk i eksportu."""
from dataclasses import dataclass, asdict
from importlib.metadata import version
import platform
import time


@dataclass(frozen=True)
class Config:
    model: str = "base"
    language: str = "pl"
    device: str = "cpu"
    beam_size: int = 5
    vad: bool = True

    @property
    def compute_type(self):
        return "int8" if self.device == "cpu" else "float16"


class Recognizer:
    def __init__(self, config):
        # Import opóźniony: pomoc CLI i testy metryk działają bez modelu.
        from faster_whisper import WhisperModel
        self.config = config
        start = time.perf_counter()
        self.model = WhisperModel(config.model, device=config.device,
                                  compute_type=config.compute_type)
        self.load_seconds = time.perf_counter() - start

    def transcribe(self, path):
        start = time.perf_counter()
        iterator, info = self.model.transcribe(
            str(path), language=None if self.config.language == "auto" else self.config.language,
            task="transcribe", beam_size=self.config.beam_size,
            word_timestamps=True, vad_filter=self.config.vad,
            vad_parameters={"min_silence_duration_ms": 500})
        # Generator jest leniwy: pomiar musi obejmować całą iterację.
        segments = []
        for segment in iterator:
            segments.append(dict(
                start=segment.start, end=segment.end, text=segment.text.strip(),
                avg_logprob=segment.avg_logprob, no_speech_prob=segment.no_speech_prob,
                words=[dict(start=w.start, end=w.end, word=w.word,
                            probability=w.probability) for w in (segment.words or [])]))
        elapsed = time.perf_counter() - start
        return dict(
            audio_file=str(path.resolve()),
            config={**asdict(self.config), "compute_type": self.config.compute_type},
            environment={"python": platform.python_version(),
                         "faster-whisper": version("faster-whisper"),
                         "ctranslate2": version("ctranslate2")},
            language=info.language, audio_seconds=info.duration,
            audio_seconds_after_vad=info.duration_after_vad,
            model_load_seconds=self.load_seconds, processing_seconds=elapsed,
            rtf=elapsed / info.duration if info.duration > 0 else None,
            text=" ".join(s["text"] for s in segments).strip(), segments=segments)
