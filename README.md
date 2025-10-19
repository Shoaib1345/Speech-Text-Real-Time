# Speech-Text-Real-Time

# 🌍 Goplot — Live Speech-to-Text + Translator (Local Whisper)

Goplot is a **real-time speech-to-text and translation app** built with **Streamlit** and **OpenAI Whisper**. It captures microphone audio, transcribes it locally using Whisper, and translates it into multiple languages using Google Translate.

---

## Features

- 🎤 **Live speech transcription** from your microphone
- 🌐 **Real-time translation** into multiple languages (Spanish, French, German, Urdu, Chinese)
- ⚡ **Local processing** using Whisper (no cloud required)
- 🖥️ Interactive web UI powered by Streamlit
- 🧩 Adjustable **chunk size** for faster or smoother transcription
- 💾 Transcript and translation logs in the UI

---

## Demo

- Start the app: see the live transcript and translation appear as you speak.
- Status updates show when audio is being processed.
- Supports multiple Whisper models: `tiny`, `base`, `small`.

---

## Installation

1. **Clone the repository**

```bash
git clone https://github.com/Shoaib1345/Speech-Text-Real-Time.git
cd Speech-Text-Real-Time
````

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

---

## Usage

```bash
streamlit run app.py
```

* Open the Streamlit app in your browser.
* Allow microphone access.
* Use the sidebar to:

  * Select Whisper model (`tiny`, `base`, `small`)
  * Choose the target language for translation
  * Enable or disable live translation
  * Adjust chunk size (2–6 seconds)
* Click the **Start processing audio** checkbox to begin transcription.

---

## Requirements

* Python 3.9+
* 8 GB RAM recommended
* Libraries: `streamlit`, `streamlit-webrtc`, `numpy`, `soundfile`, `pydub`, `whisper`, `googletrans`

---

## Notes / Tips

* **Model choice**: `small` works well for 8GB RAM; `tiny` is faster, `base` is more accurate.
* **Chunk size**: Smaller chunks give more frequent updates but increase CPU usage.
* **Translations**: Google Translate requires internet; transcription is fully local.
* **Stopping**: Uncheck the “Start processing audio” box to stop without reloading.

---

## License

MIT License

---

## Author

Shoaib Ahmed Tech — [GitHub](https://github.com/Shoaib1345)

---

If you want, I can also **add a small section with a diagram showing the audio flow → Whisper → translation → UI**, which makes it look more professional for GitHub.  

Do you want me to do that?
```
