import sys
from pathlib import Path
from .assistant import VoiceAssistant


def run():
    base_dir = Path(__file__).resolve().parent.parent
    models_dir = base_dir / ".models"
    assistant = VoiceAssistant(
        wake_phrases=["hi rid", "hey rid", "hello rid"],
        model_name="vosk-model-small-en-us-0.15",
        models_dir=models_dir,
    )
    assistant.start()


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        sys.exit(0)
