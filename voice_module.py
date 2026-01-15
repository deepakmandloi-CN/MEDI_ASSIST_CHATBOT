# voice_module.py
# Simple helpers: microphone capture via SpeechRecognition and TTS via pyttsx3
import speech_recognition as sr
import pyttsx3

def voice_to_text(timeout: int = 8) -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.7)
        audio = r.listen(source, timeout=timeout)
    try:
        return r.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except Exception:
        return ""

def speak_text(text: str) -> None:
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
