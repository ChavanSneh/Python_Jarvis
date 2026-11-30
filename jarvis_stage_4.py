# jarvis_stage4.py
# Stage 1 = Mouth (speak + listen)
# Stage 2 = Memory (DB)
# Stage 3 = Privacy (show vs show and tell)
# Stage 4 = AI Brain (Gemini + Groq)

import os
import sqlite3
import speech_recognition as sr
import pyttsx3
import json
from google import genai
from groq import Groq

def load_secrets():
    try:
        with open("secrets.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("secrets.json not found. Make it first.")
        return {}

secrets = load_secrets()
GEMINI_KEY = secrets.get("GEMINI_API_KEY")
GROQ_KEY = secrets.get("GROQ_API_KEY")



# ---------- STAGE 1: MOUTH ----------
engine = pyttsx3.init()
engine.setProperty('rate', 170)

def speak(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    r.energy_threshold = 4000
    r.pause_threshold = 0.8
    r.dynamic_energy_threshold = True
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            print("No voice heard, waiting again...")
            return ""
        except:
            return ""
    try:
        text = r.recognize_google(audio)
        print(f"You: {text}")
        return text.lower()
    except:
        print("Did not hear clearly.")
        return ""

# ---------- STAGE 2: MEMORY (DB) ----------
DB_NAME = "jarvis_memory.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT)")
    conn.commit()
    conn.close()

def save_memory(key, value):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO memory VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def get_memory(key=""):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if key == "":
        cursor.execute("SELECT key, value FROM memory")
        rows = cursor.fetchall()
    else:
        cursor.execute("SELECT value FROM memory WHERE key=?", (key,))
        rows = cursor.fetchall()
    conn.close()
    return rows

def get_all_memory_text():
    rows = get_memory()
    text = ""
    for k, v in rows:
        text += f"{k}: {v}\n"
    return text

# ---------- STAGE 4: AI BRAINS ----------
try:
    import google.generativeai as genai
    gemini_client = genai.Client(api_key=secrets["GEMINI_API_KEY"])
    gemini_model = genai.GenerativeModel("gemini-1.5-flash")
except Exception as e:
    gemini_model = None
    print("Gemini not ready:", e)

try:
    from groq import Groq
    groq_client = Groq(api_key=secrets["GROQ_API_KEY"])
except Exception as e:
    groq_client = None
    print("Groq not ready:", e)

def ask_groq(user_text, memory_text):
    prompt = f"You are Jarvis. Answer in simple English. Keep it short.\nMemory:\n{memory_text}\nUser: {user_text}"
    res = groq_client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content

def ask_gemini(user_text, memory_text):
    prompt = f"You are Jarvis. Answer in simple English with one real-life example.\nMemory:\n{memory_text}\nUser: {user_text}"
    res = gemini_client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )
    return res.text

def choose_brain(user_text):
    text = user_text.lower()
    quick = ["time", "date", "open", "hi", "hello", "play"]
    if any(w in text for w in quick) or len(text.split()) < 8:
        return "groq"
    return "gemini"

def ask_jarvis_ai(user_text):
    memory_text = get_all_memory_text()
    brain = choose_brain(user_text)
    print(f"Jarvis chose brain: {brain}")
    try:
        if brain == "groq":
            return ask_groq(user_text, memory_text)
        else:
            return ask_gemini(user_text, memory_text)
    except Exception as e:
        print(f"{brain} failed, switching brain. Error: {e}")
        if brain == "groq":
            return ask_gemini(user_text, memory_text)
        else:
            return ask_groq(user_text, memory_text)

# ---------- STAGE 3 + 4: MAIN LOOP ----------
def main():
    init_db()
    # Your old memory - already saved
    # save_memory("name", "KalaShade") -> run this once if DB is empty

    # STAGE 3: Privacy setting - change this one line only
    privacy_mode = "show_and_tell"  # change to "show" for show-only

    speak("Jarvis Stage 4 ready. Say Hey Jarvis to start.")
    while True:
        print("\nSay 'Hey Jarvis' or tap Enter to talk...")
        command = listen()

        # Tap-elsewhere-to-quit rule: if you say quit, Jarvis stops
        if "quit" in command or "stop" in command:
            speak("Okay, closing Jarvis.")
            break

        if "hey jarvis" in command or "jarvis" in command:
            speak("Yes, I am listening.")
            user_text = listen()

            if user_text == "":
                continue

            # Remember command from Stage 2
            if "remember" in user_text:
                # Example: "remember my name is KalaShade"
                save_memory("user_note", user_text)
                answer = "Okay, I remembered it."
            elif "what is my name" in user_text or "who am i" in user_text:
                rows = get_memory()
                answer = f"From my memory: {rows}" if rows else "I don't have your name saved yet."
            else:
                # Normal AI answer
                answer = ask_jarvis_ai(user_text)

            # STAGE 3: Privacy output
            if privacy_mode == "show_and_tell":
                speak(answer)
            else:
                print(f"Jarvis (show only): {answer}")

if __name__ == "__main__":
    main()