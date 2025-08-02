import speech_recognition as sr
from textblob import TextBlob
import json
from datetime import datetime
import matplotlib.pyplot as plt
import os

DATA_FILE = "voice_mood_log.json"

def record_voice():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    print("Welcome to VoiceMood Journal – AI-Powered Daily Emotion Tracker")
    print("Please speak about your day... (Listening)")
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    print("Processing your voice...")
    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        print("Sorry, I could not understand your voice.")
        return None
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return None

def analyze_mood(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    mood = "Positive" if polarity > 0.2 else "Negative" if polarity < -0.2 else "Neutral"
    return mood, polarity

def load_existing_data():
    if os.path.exists(DATA_FILE) and os.path.getsize(DATA_FILE) > 0:
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("Warning: JSON file is invalid. Starting with an empty log.")
            return []
    return []

def save_entry(text, mood, polarity):
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "entry": text,
        "mood": mood,
        "score": polarity
    }

    data = load_existing_data()
    data.append(entry)

    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

    print(f"Entry saved successfully: Mood = {entry['mood']}, Score = {entry['score']:.2f}")

def plot_mood_trend():
    data = load_existing_data()
    if not data:
        print("No mood data to plot.")
        return

    dates = [entry['date'].split()[0] for entry in data]
    scores = [entry['score'] for entry in data]

    plt.figure(figsize=(10, 5))
    plt.plot(dates, scores, marker='o', linestyle='-', color='blue')
    plt.title("Mood Trend Over Time")
    plt.xlabel("Date")
    plt.ylabel("Sentiment Score")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# ---- MAIN PROGRAM ----
print("VoiceMood Journal – Daily Mood and Emotion Tracker")

text = record_voice()
if text:
    mood, score = analyze_mood(text)
    save_entry(text, mood, score)
    plot_mood_trend()
else:
    print("No valid input detected. Please try again.")
