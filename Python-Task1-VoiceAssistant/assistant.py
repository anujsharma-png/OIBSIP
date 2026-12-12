import datetime
import json
import os
import re
import smtplib
import threading
import time
import urllib.parse
import webbrowser
import requests
import pyttsx3
import speech_recognition as sr
from email.message import EmailMessage

# ================= CONFIGURATION =================
WEATHER_API_KEY = "42d47a1ca0008e6e9af44eff51e27a8a"  # Get from openweathermap.org
EMAIL_ADDRESS = "adminemail@gmail.com"
EMAIL_PASSWORD = "Admin"
CUSTOM_COMMANDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_commands.json")
# =================================================

class AdvancedVoiceAssistant:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)
        self.speak_lock = threading.Lock()
        self.recognizer = sr.Recognizer()
        self.custom_commands = self._load_custom_commands()

        self.speak("Advanced systems initialized. I am ready for your commands.")

    def _load_custom_commands(self):
        if os.path.exists(CUSTOM_COMMANDS_FILE):
            try:
                with open(CUSTOM_COMMANDS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        # Create a default custom command file if it doesn't exist
        default_cmds = {"who is your creator": "I was developed by Anuj as a highly advanced virtual assistant."}
        with open(CUSTOM_COMMANDS_FILE, "w", encoding="utf-8") as f:
            json.dump(default_cmds, f)
        return default_cmds

    def speak(self, text):
        with self.speak_lock:
            print(f"\n[Assistant]: {text}")
            self.engine.say(text)
            self.engine.runAndWait()

    def listen(self):
        with sr.Microphone() as source:
            print("\nListening for intent...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
                query = self.recognizer.recognize_google(audio).lower().strip()
                print(f"[You]: {query}")
                return query
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                return ""
            except sr.RequestError:
                self.speak("My speech recognition connection is currently down.")
                return ""

    # ----- ADVANCED CAPABILITIES -----

    def get_weather(self, city):
        if not city:
            self.speak("Please specify a city name.")
            return
        if not WEATHER_API_KEY or WEATHER_API_KEY == "YOUR_API_KEY_HERE":
            self.speak("Weather API key is missing. Please configure it in the script.")
            return
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": WEATHER_API_KEY, "units": "metric"}
        try:
            res = requests.get(url, params=params, timeout=5).json()
            if str(res.get("cod")) == "200":
                temp = res["main"]["temp"]
                desc = res["weather"][0]["description"]
                self.speak(f"The current temperature in {city} is {temp} degrees Celsius with {desc}.")
            else:
                self.speak(f"I could not retrieve weather for {city}.")
        except Exception:
            self.speak("I encountered a network error while fetching the weather.")

    def send_email(self, subject, body, to_email):
        if not EMAIL_ADDRESS or not EMAIL_PASSWORD or EMAIL_ADDRESS in ("your_dummy_email@gmail.com", "adminemail@gmail.com"):
            self.speak("Email credentials are not configured.")
            return
        try:
            msg = EmailMessage()
            msg.set_content(body)
            msg['Subject'] = subject
            msg['From'] = EMAIL_ADDRESS
            msg['To'] = to_email

            with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=10) as server:
                server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                server.send_message(msg)
            self.speak("Email has been sent successfully.")
        except Exception:
            self.speak("Failed to send email. Please check your credentials and network.")

    def set_reminder(self, minutes, message):
        def reminder_thread():
            time.sleep(minutes * 60)
            self.speak(f"Reminder Alert: {message}")

        threading.Thread(target=reminder_thread, daemon=True).start()
        self.speak(f"Reminder set for {minutes} minutes from now.")

    # ----- INTENT PARSER -----

    def process_intent(self, command):
        if not command:
            return True

        # 1. Custom Commands Parsing
        for trigger, response in self.custom_commands.items():
            if trigger in command:
                self.speak(response)
                return True

        # 2. Advanced NLP/Intent Routing
        if any(w in command for w in ["hello", "hi", "wake up"]):
            self.speak("Hello! Systems are online. What is your objective today?")

        elif "time" in command:
            self.speak(f"It is currently {datetime.datetime.now().strftime('%I:%M %p')}.")

        elif "weather in" in command:
            city = command.split("weather in")[-1].strip()
            self.get_weather(city)

        elif "remind me to" in command:
            match = re.search(r"remind me to\s+(.+?)\s+in\s+(\d+)\s+minutes?", command)
            if match:
                task = match.group(1).strip()
                minutes = int(match.group(2))
                if minutes > 0:
                    self.set_reminder(minutes, task)
                else:
                    self.speak("Please specify a positive number of minutes.")
            else:
                self.speak("I didn't catch the exact time. Please say something like: remind me to check code in 5 minutes.")

        elif "send email" in command:
            self.speak("This is a demo trigger. Attempting to send a test email to the configured address.")
            # In a real scenario, you'd voice-prompt for the recipient and body.
            self.send_email("Test from Voice Assistant", "This is an automated message.", "recipient@example.com")

        elif "search for" in command:
            topic = command.split("search for")[-1].strip()
            if not topic:
                self.speak("Please specify what you want me to search for.")
            else:
                self.speak(f"Initiating web search for {topic}.")
                webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(topic)}")

        elif any(w in command for w in ["exit", "sleep", "terminate", "quit"]):
            self.speak("Shutting down core systems. Goodbye!")
            return False

        else:
            self.speak("Command not recognized. Please try rephrasing.")

        return True

    def run(self):
        while True:
            command = self.listen()
            if not self.process_intent(command):
                break

if __name__ == "__main__":
    assistant = AdvancedVoiceAssistant()
    assistant.run()