# Copyright (C) 2026 noxist
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# Written entirely by an AI (neural network); tested and verified to work.

import os
from functools import lru_cache
from pathlib import Path

MODEL = os.getenv("ASR_MODEL", "large-v3")
LANGUAGE = os.getenv("ASR_LANGUAGE", "ru")
DEVICE = os.getenv("ASR_DEVICE", "cpu")
COMPUTE_TYPE = os.getenv("ASR_COMPUTE_TYPE", "int8")
CPU_THREADS = int(os.getenv("ASR_CPU_THREADS", "8"))
AUDIO_EXT = {
    ".aac", ".flac", ".m4a", ".mkv", ".mov", ".mp3", ".mp4",
    ".ogg", ".opus", ".wav", ".webm", ".wma",
}


@lru_cache(maxsize=1)
def get_model(model_name: str = MODEL):
    from faster_whisper import WhisperModel

    return WhisperModel(
        model_name,
        device=DEVICE,
        compute_type=COMPUTE_TYPE,
        cpu_threads=CPU_THREADS,
    )


def transcribe(path, language: str = LANGUAGE, model_name: str = MODEL) -> str:
    p = Path(path).expanduser()
    if not p.is_file():
        raise FileNotFoundError(f"file not found: {p}")
    segments, _ = get_model(model_name).transcribe(
        str(p),
        language=None if language.lower() in {"", "auto"} else language,
        beam_size=5,
        condition_on_previous_text=False,
        vad_filter=True,
    )
    return " ".join(s.text.strip() for s in segments if s.text.strip())


def transcribe_folder(src_dir, out_dir, language: str = LANGUAGE, model_name: str = MODEL) -> str:
    src = Path(src_dir).expanduser()
    out = Path(out_dir).expanduser()
    if not src.is_dir():
        raise ValueError(f"not a directory: {src}")
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in src.rglob("*") if p.is_file() and p.suffix.lower() in AUDIO_EXT)
    done = 0
    errors = []
    for path in files:
        try:
            text = transcribe(path, language, model_name)
            dst = out / path.relative_to(src).with_suffix(".txt")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(text, encoding="utf-8")
            done += 1
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")
    report = f"transcribed {done}/{len(files)} file(s) -> {out}"
    return report + ("\n" + "\n".join(errors) if errors else "")
