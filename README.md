# Voice Assistant

A voice-activated assistant for Windows that responds to wake phrases and executes commands using speech recognition.

## Features

- **Wake Word Detection**: Activates when you say "hi rid", "hey rid", or "hello rid"
- **Speech Recognition**: Uses Vosk offline speech recognition (no internet required for recognition)
- **Voice Feedback**: Speaks responses using text-to-speech
- **Smart Command Handling**: Pattern-based intent recognition
- **Auto-Setup**: Automatically downloads the speech recognition model on first run

## Supported Commands

- **Open Applications**: "open notepad", "open calculator"
- **Web Search**: "search for [query]" or just say anything unrecognized
- **Open Websites**: "open youtube", "open google"
- **Time & Date**: "what's the time", "what's the date"
- **Exit**: "exit", "quit", or "stop"
- **Open Files**: "open [filepath]"

## Requirements

- Python 3.7+
- Windows OS (uses `os.startfile` for opening files)
- Microphone
- ~40MB disk space for speech model (auto-downloaded)

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ridwannisath/voice-assistant.git
   cd voice-assistant
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the assistant:
```bash
python -m app.main
```

The first run will download the Vosk speech model (~40MB). After "Assistant ready" is spoken, say one of the wake phrases:
- "Hi rid"
- "Hey rid"
- "Hello rid"

Then speak your command within 6 seconds.

## Project Structure

```
voice-assistant/
├── app/
│   ├── __init__.py           # Package marker
│   ├── main.py              # Entry point
│   ├── assistant.py         # Core voice assistant logic
│   └── commands.py          # Intent routing & command handlers
├── .models/                 # Auto-downloaded speech model (gitignored)
├── .venv/                   # Virtual environment (gitignored)
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## How It Works

1. **Listening**: Continuously captures audio and processes it through Vosk
2. **Wake Detection**: Listens for configured wake phrases in idle state
3. **Command Collection**: After wake phrase, collects speech for 6 seconds
4. **Intent Matching**: Uses regex patterns to match commands
5. **Execution**: Executes the matched command and speaks response
6. **Return to Idle**: Goes back to listening for wake phrase

## Dependencies

- **vosk** (0.3.45): Offline speech recognition
- **sounddevice** (0.4.6): Audio capture from microphone
- **pyttsx3** (2.90): Text-to-speech engine
- **requests** (2.32.3): HTTP client for downloading models

## Customization

### Change Wake Phrases
Edit `app/main.py`:
```python
wake_phrases=["your", "custom", "phrases"]
```

### Add New Commands
Edit `app/commands.py` and add patterns to the `IntentRouter.__init__` method:
```python
(re.compile(r"your pattern"), self.your_handler),
```

### Adjust Command Timeout
Edit `app/assistant.py`:
```python
self.command_window_seconds = 10.0  # Change from 6.0 to 10.0
```

## Troubleshooting

**Microphone not detected**: Make sure your microphone is set as the default recording device in Windows.

**Model download fails**: Check your internet connection. The model is downloaded from alphacephei.com.

**Speech not recognized**: Speak clearly and ensure there's minimal background noise. The small model has limited vocabulary.

**"Assistant ready" not spoken**: Check that your audio output is working and pyttsx3 is installed correctly.

## License

MIT

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.
