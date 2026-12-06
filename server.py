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

import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server.mcpserver import MCPServer
from asr_core import LANGUAGE, MODEL, transcribe, transcribe_folder as run_folder

server = MCPServer(
    "asr-local",
    instructions=(
        "Local speech-to-text via faster-whisper.\n"
        "Use transcribe_audio(audio_path, language) for one audio file.\n"
        "Use transcribe_folder(src_dir, out_dir, language) for a folder; "
        "it writes one .txt per audio file and returns only a short summary.\n"
        "Default language is Russian. Pass language='auto' to detect it."
    ),
)

# Whisper/ctranslate2 model calls are serialized to avoid CPU spikes and
# concurrent decoder state issues.
_lock = threading.Lock()


@server.tool(description="Transcribe one audio file to text. Russian by default.")
def transcribe_audio(audio_path: str, language: str = LANGUAGE) -> str:
    try:
        with _lock:
            return transcribe(audio_path, language)
    except Exception as exc:
        return f"Error: {exc}"


@server.tool(description="Transcribe audio files in a folder, writing one .txt per file.")
def transcribe_folder(src_dir: str, out_dir: str, language: str = LANGUAGE) -> str:
    try:
        with _lock:
            return run_folder(src_dir, out_dir, language)
    except Exception as exc:
        return f"Error: {exc}"


if __name__ == "__main__":
    server.run()
