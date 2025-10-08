import speech_recognition as sr
import pyttsx3
import threading

class SpeechHandler:
    def __init__(self, rate=180, volume=0.9):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', rate)
        self.tts_engine.setProperty('volume', volume)
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)

    def listen(self):
        """Listen for speech and convert to text"""
        print("Listening... Please speak now.")
        try:
            with self.microphone as source:
                # Set a timeout for listening
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=15)
            print("Processing speech...")
            text = self.recognizer.recognize_google(audio)
            print(f"Recognized: {text}")
            return text
        except sr.WaitTimeoutError:
            print("Timeout: No speech detected within 10 seconds")
            return None
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Error with speech recognition service: {e}")
            return None

    def speak(self, text):
        """Convert text to speech and play it"""
        print(f"Speaking: {text}")
        
        def run_tts():
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        
        # Run TTS in a separate thread to avoid blocking
        thread = threading.Thread(target=run_tts)
        thread.start()
        thread.join()