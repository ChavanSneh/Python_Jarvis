# jarvis_stage4.py
# Stage 1 = Mouth (speak + listen)
# Stage 2 = Memory (DB)
# Stage 3 = Privacy (show vs show and tell)
# Stage 4 = AI Brain (Gemini + Groq)

# jarvis_stage_4.py
# Stage 1 = Mouth (edge_tts + pygame)
# Stage 2 = Memory (DB)
# Stage 3 = Privacy (session-wise, only for that one question)
# Stage 4 = AI Brain (Gemini + Groq)

import speech_recognition as sr
import time
import datetime
import webbrowser
import asyncio
import edge_tts
import pygame
import sqlite3
import json
from google import genai
from groq import Groq
import os

# ---------- SECRET FILE ----------
with open("secrets.json", "r") as f:
    secrets = json.load(f)

# ---------- STAGE 4: AI BRAINS - Only one time, no duplicate ----------
try:
    gemini_client = genai.Client(api_key=secrets["GEMINI_API_KEY"])
except Exception as e:
    gemini_client = None
    print("Gemini not ready:", e)

try:
    groq_client = Groq(api_key=secrets["GROQ_API_KEY"])
except Exception as e:
    groq_client = None
    print("Groq not ready:", e)

# ---------- STAGE 1: MOUTH - edge_tts + pygame only ----------
def speak(text):
    print(f"Jarvis: {text}")

    async def _speak():
        filename = "jarvis_voice.mp3"

        # Step 1: Free the old file first
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            pygame.mixer.quit()
        except:
            pass

        # Step 2: Wait a little, then delete old file if it exists
        time.sleep(0.2)
        try:
            if os.path.exists(filename):
                os.remove(filename)
        except:
            pass

        # Step 3: Save new voice on same file
        communicate = edge_tts.Communicate(text, "en-IN-NeerjaNeural")
        await communicate.save(filename)

        # Step 4: Play it
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)

        # Step 5: Free it again for next time
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            pygame.mixer.quit()
        except:
            pass

    asyncio.run(_speak())

def write_log(message):
    # writes error in file, no voice, no keys
    with open("jarvis_log.txt", "a", encoding="utf-8") as f:
        now = datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")
        f.write(f"[{now}] {message}\n")

def report_problem():
    # user taps Report Problem button
    write_log("User pressed Report Problem")
    return "Bro, log is ready in jarvis_log.txt. Please send this file to KalaShade on WhatsApp."

# ---------- NEW: ask_ai - boss function ----------
def ask_ai(prompt):
    try:
        # Try fast first - Groq
        if groq_client:
            chat = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.1-8b-instant"
            )
            return chat.choices[0].message.content

        # If Groq not ready, try Gemini
        if gemini_client:
            response = gemini_client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt
            )
            return response.text

        return "Bro, both AI brains are off. Check secrets.json."

    except Exception as e:
        error = str(e)
        write_log(f"AI Error: {error}")

        if "429" in error or "quota" in error.lower() or "rate" in error.lower():
            wait_till = datetime.datetime.now() + datetime.timedelta(hours=1)
            time_str = wait_till.strftime("%I:%M %p")
            return f"Bro, free API limit is over. Please wait for 1 hour. Try again at {time_str}."
        else:
            return f"Bro, some error came: {error}"

def listen():
    r = sr.Recognizer()
    # Near-only settings
    r.energy_threshold = 8000  # high = only loud + near voice passes, far noise ignored
    r.pause_threshold = 0.6
    r.dynamic_energy_threshold = False  # keep it fixed, don't auto-lower for far noise
    r.phrase_threshold = 0.3

    with sr.Microphone() as source:
        print("Listening...")
        # Listen to room noise for 1 sec, then ignore it
        r.adjust_for_ambient_noise(source, duration=1.0)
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

# ---------- STAGE 4: AI FUNCTIONS ----------
def ask_groq(user_text, memory_text):
    prompt = f"You are Jarvis. Answer in simple English. Keep it short.\nMemory:\n{memory_text}\nUser: {user_text}"
    res = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content

def ask_gemini(user_text, memory_text):
    prompt = f"You are Jarvis. Answer in simple English with one real-life example.\nMemory:\n{memory_text}\nUser: {user_text}"
    res = gemini_client.models.generate_content(
        model="gemini-3.8-flash",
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
    privacy_mode = "show_and_tell"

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

            # Quit / Stop inside also - after Hey Jarvis
            if "quit" in user_text or "stop" in user_text:
                speak("Okay, closing Jarvis.")
                break

            # Session-wise check - only for THIS question
            is_privacy = "privacy" in user_text

            # Remember command from Stage 2
            if "remember" in user_text:
                save_memory("user_note", user_text)
                answer = "Okay, I remembered it."
            elif "what is my name" in user_text or "who am i" in user_text:
                rows = get_memory()
                answer = f"From my memory: {rows}" if rows else "I don't have your name saved yet."
            else:
                answer = ask_jarvis_ai(user_text)

            # STAGE 3: Session-wise Privacy output
            if is_privacy:
                # Only this one answer - show only, no speak
                print(f"Jarvis (privacy, show only): {answer}")
            else:
                # Normal - show and tell, speak() already prints once
                speak(answer)

if __name__ == "__main__":
    main()