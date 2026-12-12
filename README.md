Mitra 🤖
Mitra is my personal voice assistant app.
Mitra means Friend. It listens, understands, and helps — like a friend sitting next to you.

Earlier this app was called Jarvis. Now it is Mitra.

Made by Sneh / KalaShade

✨ What Mitra Can Do
🎙️ Listen by Voice — Say "Hey Mitra" or tap Mic to talk
⌨️ Type Also — If mic does not hear clearly, you can type
🗣️ Speak Back — Mitra speaks answer using Android TTS (works offline)
📱 Open Apps — Opens apps first, if app not found, opens website
🔍 Search — Searches on web, but asks for confirmation first (voice can mishear)
🔒 Privacy Mode — Session-wise privacy inside Settings
Show Only = Only show on screen, do not speak
Show and Tell = Show + Speak
⏱️ Auto-Off — Mic auto-off after 15 sec silence
🌐 Works Offline + Online — TTS works offline, AI answers need internet
🧠 How Mitra Works
Mitra has 2 Doors, 1 House architecture:

main_app.py -> APK (Android App)
Main_jarvis_app.py -> EXE (Windows App)
Both go to same brain: jarvis_stage_4.py
Stages:

Stage 1 — Speak / Listen
Stage 2 — Remember / Recall
Stage 3 — Privacy (Show Only vs Show and Tell)
Stage 4 — AI Brain + Logging (Gemini + Groq)
Brain Class:

Brain class has API + TTS logic
Inside Brain, there is Hands class
Hands opens apps first, then falls back to website via _open_url
Uses Android Intents via jnius / Kivy
Only Amazon and Flipkart open + search, other apps only open
🔑 API Keys
Mitra uses 2 AI keys:

GEMINI_API_KEY
GROQ_API_KEY
Keys are stored in secrets.json — NOT in .env

In Settings UI, there are 2 separate text boxes, one for Gemini, one for Groq, with info box explaining where to get keys.

For public version, clear your keys before sharing APK.

📁 Project Structure
Code
Python_mitra/
├── main_app.py
├── Main_jarvis_app.py
├── jarvis_stage_4.py
├── mitra_stage_3.py

2 lines hidden
▶️ How To Run (Windows)
Bash
python Main_jarvis_app.py
📱 How To Build APK (WSL - Linux)
Bash
cd /mnt/c/Sneh_Python/Python_mitra
buildozer -v android debug
📲 How To Install APK (PowerShell)
powershell
adb install -r "C:\Sneh_Python\Python_mitra\bin\mitra-0.1-arm64-v8a-debug.apk"
Use WSL for building, PowerShell for adb install. Never both for adb at same time.

🔧 Requirements
Python 3.12
Kivy 2.3.2
pyjnius 1.8.0
Packages: requests, google-genai, groq
Android Permissions: INTERNET, RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, QUERY_ALL_PACKAGES, WRITE_EXTERNAL_STORAGE
🐛 Debug
If app crashes on start, check log with adb logcat

Common fix: Missing module like speech_recognition, edge_tts, pygame
Fix = Use try/except import + guard in speak()

Logs saved in mitra_debug_log.txt in Downloads.

Made with Python, AI, and a lot of fixing bugs by running and reading errors. ❤️
