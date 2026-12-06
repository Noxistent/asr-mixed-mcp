# asr-local

Локальное распознавание речи (ASR) в текст: MCP-сервер и CLI на базе
[faster-whisper](https://github.com/SYSTRAN/faster-whisper).

Всё работает полностью локально — аудио никуда не отправляется.
Язык распознавания по умолчанию — русский.

## Что внутри

| Файл | Назначение |
|---|---|
| `server.py` | MCP-сервер с инструментами `transcribe_audio` и `transcribe_folder` |
| `asr_batch.py` | CLI-утилита: пакетное распознавание папки |
| `asr_core.py` | Ядро: загрузка модели и распознавание |
| `flake.nix` | Nix-упаковка (`asr-local-server`, `asr-local-batch`) |
| `run.sh` | Запуск MCP-сервера из `.venv` (или системного `python3`) |

Поддерживаемые форматы аудио/видео: `.aac`, `.flac`, `.m4a`, `.mkv`,
`.mov`, `.mp3`, `.mp4`, `.ogg`, `.opus`, `.wav`, `.webm`, `.wma`.

## Использование

### MCP-сервер

Инструменты сервера:

- `transcribe_audio(audio_path, language)` — распознать один файл;
- `transcribe_folder(src_dir, out_dir, language)` — распознать папку,
  записав по `.txt` рядом с каждым файлом (возвращает только краткую сводку).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh            # или: .venv/bin/python server.py
```

Подключение к OpenCode (пример MCP-конфигурации):

```json
{
  "mcp": {
    "asr-local": {
      "command": "/home/noxist/works/asr-local/run.sh",
      "type": "local"
    }
  }
}
```

### CLI

```bash
.venv/bin/python asr_batch.py /путь/к/аудио /путь/куда/txt -l ru
# -l/--language — язык (по умолчанию ru), -m/--model — модель
```

### Nix

```bash
nix run .#server    # MCP-сервер
nix run .#batch     # CLI-распознавание папки
nix develop         # окружение с uv и python312
```

## Настройки (переменные окружения)

| Переменная | По умолчанию | Описание |
|---|---|---|
| `ASR_MODEL` | `large-v3` | Модель Whisper (faster-whisper) |
| `ASR_LANGUAGE` | `ru` | Язык; `auto` — определение языка |
| `ASR_DEVICE` | `cpu` | `cpu` или `cuda` |
| `ASR_COMPUTE_TYPE` | `int8` | Точность вычислений |
| `ASR_CPU_THREADS` | `8` | Число потоков CPU |

## Статус кода

**Код этого проекта полностью написан нейросетью (AI-агентом), а не
человеком.** При этом результат проверен: сервер запускается,
инструменты распознают отдельные файлы и целые папки, пакетная CLI
работает, сборка через Nix проверялась. То есть код сгенерирован
нейросетью, но его работоспособность подтверждена практикой.

## Лицензия

GPL-3.0 — см. [LICENSE](LICENSE).
