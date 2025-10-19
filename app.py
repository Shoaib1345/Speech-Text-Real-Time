# app.py
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, ClientSettings
import queue
import numpy as np
import soundfile as sf
import io
import whisper
from googletrans import Translator
import threading
import time
from pydub import AudioSegment

st.set_page_config(page_title="Goplot Live Translator", layout="centered")
st.title("🌍 Goplot — Live Speech to Text + Translator (Local Whisper)")

# -------------------------
# Settings / Load model
# -------------------------
MODEL_NAME = "small"  # small recommended for 8GB; change to "base" or "tiny" to be faster
st.sidebar.markdown("## Settings")
model_choice = st.sidebar.selectbox("Whisper model (local)", ["small", "base", "tiny"])
if model_choice != MODEL_NAME:
    MODEL_NAME = model_choice

lang_select = st.sidebar.selectbox("Translate to", ["es (Spanish)", "fr (French)", "de (German)", "ur (Urdu)", "zh-cn (Chinese)"])
target_code = lang_select.split()[0]

use_realtime_translate = st.sidebar.checkbox("Translate per chunk (live)", value=True)
chunk_seconds = st.sidebar.slider("Chunk size (seconds)", 2, 6, 3)

st.sidebar.write("Model:", MODEL_NAME)
st.sidebar.write("Chunk seconds:", chunk_seconds)

# Load model (lazy load indicator)
@st.cache_resource
def load_whisper(model_name):
    st.sidebar.info("Loading Whisper model (this may take a while)...")
    model = whisper.load_model(model_name)
    st.sidebar.success("Whisper loaded.")
    return model

model = load_whisper(MODEL_NAME)
translator = Translator()

# -------------------------
# Audio queue & callback
# -------------------------
audio_queue = queue.Queue()

def audio_frame_callback(frame):
    """
    Called by streamlit-webrtc. frame is pydub/av audio frame convertible.
    We will convert to numpy array and put into queue as PCM float32.
    """
    try:
        audio = frame.to_ndarray()  # shape (n_frames, n_channels)
        # convert to mono
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)
        audio_queue.put(audio)
    except Exception as e:
        print("audio callback error:", e)
    return frame

webrtc_ctx = webrtc_streamer(
    key="goplot-speech",
    mode=WebRtcMode.SENDONLY,
    audio_receiver_size=256,
    media_stream_constraints={"audio": True, "video": False},
    rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
    on_audio_frame=audio_frame_callback,
    async_processing=True,
)

# -------------------------
# Helpers
# -------------------------
def save_numpy_to_wav(np_audio, samplerate=48000):
    """
    Convert numpy float32 PCM (-1..1) to WAV bytes with 16-bit.
    Whisper expects 16 kHz or will resample internally.
    """
    # Normalize to int16
    int16 = np.clip(np_audio * 32768, -32768, 32767).astype(np.int16)
    buf = io.BytesIO()
    sf.write(buf, int16, samplerate, format="WAV", subtype="PCM_16")
    buf.seek(0)
    return buf

def process_audio_chunk(frames_list, sr=48000):
    """
    Receive list of numpy arrays, concatenate and return bytes WAV
    """
    if len(frames_list) == 0:
        return None
    audio = np.concatenate(frames_list)
    wav_bytes = save_numpy_to_wav(audio, samplerate=sr)
    return wav_bytes

def transcribe_wav_bytes(whisper_model, wav_bytes):
    # whisper can read file-like objects; ensure reset
    wav_bytes.seek(0)
    # Use whisper's transcribe; set language=None for auto-detect
    result = whisper_model.transcribe(wav_bytes, fp16=False)
    return result.get("text", "")

def translate_text(text, dest):
    try:
        res = translator.translate(text, dest=dest)
        return res.text
    except Exception as e:
        return f"[Translation error: {e}]"

# -------------------------
# UI elements
# -------------------------
st.markdown("## 🎧 Microphone")
st.write("Click 'Start/Stop' in the card to allow microphone. App collects short audio chunks and transcribes them using Whisper small locally.")

col1, col2 = st.columns([1,2])
with col1:
    st.write("Status:")
    status_text = st.empty()
with col2:
    transcript_area = st.empty()

transcript_log = st.empty()
translated_log = st.empty()

# Running thread to process chunks every `chunk_seconds`
running = st.checkbox("Start processing audio", value=False)

transcript_history = []
translated_history = []

def processing_loop():
    frames_buffer = []
    last_time = time.time()
    SAMPLE_RATE = 48000  # streamlit-webrtc default
    while running_state["run"]:
        try:
            # collect frames until chunk_seconds reached
            try:
                frame = audio_queue.get(timeout=0.1)
                frames_buffer.append(frame)
            except queue.Empty:
                pass

            # check time / buffer length roughly
            # we approximate by number of samples
            if len(frames_buffer) == 0:
                time.sleep(0.05)
                continue

            # rough duration estimate:
            total_samples = sum(len(f) for f in frames_buffer)
            duration = total_samples / SAMPLE_RATE
            if duration >= chunk_seconds:
                wav = process_audio_chunk(frames_buffer, sr=SAMPLE_RATE)
                frames_buffer = []
                if wav:
                    status_text.info("Transcribing a chunk...")
                    # transcribe (blocking)
                    text = transcribe_wav_bytes(model, wav)
                    if text.strip():
                        timestamp = time.strftime("%H:%M:%S")
                        transcript_history.append(f"[{timestamp}] {text}")
                        # translate
                        if use_realtime_translate:
                            translated = translate_text(text, dest=target_code)
                            translated_history.append(f"[{timestamp}] {translated}")
                        # update UI
                        transcript_log.write("\n".join(transcript_history[-30:]))
                        if use_realtime_translate:
                            translated_log.write("\n".join(translated_history[-30:]))
                    status_text.success("Idle - listening...")
            else:
                # not enough yet
                time.sleep(0.05)
        except Exception as e:
            print("processing error:", e)
            time.sleep(0.5)

# Manage thread state
running_state = {"run": False}
worker_thread = None

if running and not running_state["run"]:
    # start thread
    running_state["run"] = True
    worker_thread = threading.Thread(target=processing_loop, daemon=True)
    worker_thread.start()
    status_text.success("Running - listening...")
elif not running and running_state["run"]:
    running_state["run"] = False
    status_text.info("Stopped.")

st.markdown("### Transcript")
transcript_log.write("No transcript yet — speak into mic and wait a few seconds...")

if use_realtime_translate:
    st.markdown("### Translation")
    translated_log.write("No translations yet.")

st.markdown("---")
st.markdown("### Controls")
st.write("- Allow microphone access in the browser when prompted.")
st.write("- Use lower chunk size for more frequent updates, but CPU increases.")

st.markdown("### Tips")
st.write("- If model loading takes long, choose `tiny` or `base` in sidebar.")
st.write("- You can click the checkbox to stop/start processing without reloading the page.")
