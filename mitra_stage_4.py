import time
import datetime
import webbrowser
import asyncio
import sqlite3
import json
import os
from kivy.utils import platform
from kivy.clock import Clock
import urllib.request

from mitra_stage_3 import speak

IS_ANDROID = (platform == 'android')

try:
    import speech_recognition as sr
except:
    sr = None
try:
    import edge_tts
except:
    edge_tts = None
try:
    import pygame
except:
    pygame = None

class MitraBrain:
    def __init__(self):
        self.secrets = {}
        self.privacy_mode = "show_and_tell"
        self.load_secrets()

        # TTS - Brain voice
        self.tts = None
        self.tts_ready = False
        self.pending_text = None

        # Hands - inside Brain, for opening apps
        self.hands = self.Hands()

        # Start Android TTS only on Android
        if IS_ANDROID:
            self.init_android_tts()

    
    def get_secrets_path(self):
        try:
            from kivy.app import App
            app = App.get_running_app()
            if app:
                return os.path.join(app.user_data_dir, "secrets.json")
        except:
            pass
        return os.path.join(os.getcwd(), "secrets.json")

    def load_secrets(self):
        try:
            path = self.get_secrets_path()
            data = {}
            if os.path.exists(path):
                with open(path, "r") as f:
                    data = json.load(f)
        except:
            data = {}
        g = str(data.get("GEMINI_API_KEY", "") or data.get("gemini_api_key", "") or "").strip()
        gr = str(data.get("GROQ_API_KEY", "") or data.get("groq_api_key", "") or "").strip()
        if g.startswith("YOUR_"):
            g = ""
        if gr.startswith("YOUR_"):
            gr = ""
        self.secrets = {"gemini_api_key": g, "groq_api_key": gr, "GEMINI_API_KEY": g, "GROQ_API_KEY": gr}
        return self.secrets

    def save_api_key(self, gemini_key, groq_key):
        try:
            path = self.get_secrets_path()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            data = {
                "GEMINI_API_KEY": str(gemini_key or "").strip(),
                "gemini_api_key": str(gemini_key or "").strip(),
                "GROQ_API_KEY": str(groq_key or "").strip(),
                "groq_api_key": str(groq_key or "").strip()
            }
            with open(path, "w") as f:
                json.dump(data, f)
            self.secrets = data
            return True
        except Exception as e:
            print("SAVE ERROR:", e)
            return False

    def init_android_tts(self):
        try:
            from jnius import autoclass, PythonJavaClass, java_method
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            Locale = autoclass('java.util.Locale')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity

            class InitListener(PythonJavaClass):
                __javainterfaces__ = ['android.speech.tts.TextToSpeech$OnInitListener']
                def __init__(self, brain):
                    super().__init__()
                    self.brain = brain
                @java_method('(I)V')
                def onInit(self, status):
                    if status == TextToSpeech.SUCCESS:
                        self.brain.tts.setLanguage(Locale("en", "IN"))
                        self.brain.tts_ready = True
                        if self.brain.pending_text:
                            self.brain.speak(self.brain.pending_text)
                            self.brain.pending_text = None

            self.tts_listener = InitListener(self)
            self.tts = TextToSpeech(activity, self.tts_listener)
        except Exception as e:
            print("TTS Init Failed:", e)
            self.tts = None

    def speak(self, text):
        if self.get_privacy_mode() == "show_only":
            return
        print(f"Mitra: {text}")
        if IS_ANDROID:
            Clock.schedule_once(lambda dt: self._speak_android(text))
        else:
            # Laptop - your old edge_tts code here
            try:
                import edge_tts, pygame, asyncio
                async def _speak():
                    filename = "mitra_voice.mp3"
                    communicate = edge_tts.Communicate(text, "en-IN-NeerjaNeural")
                    await communicate.save(filename)
                    pygame.mixer.init()
                    pygame.mixer.music.load(filename)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.wait(100)
                asyncio.run(_speak())
            except Exception as e:
                print(f"Speak failed: {e}")

    def speak(self, text):
        if not text:
            return
        if IS_ANDROID:
            try:
                from jnius import autoclass
                TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                activity = PythonActivity.mActivity
                if self.tts is None:
                    self.save_debug_log("POINTER: TTS is None, creating TTS again")
                    self.tts = TextToSpeech(activity, None)
                self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None)
                self.save_debug_log(f"POINTER: TTS speak OK for: {text}")
            except Exception as e:
                self.save_debug_log(f"POINTER: TTS FAILED | Error: {e} | Text was: {text}")
                print(f"TTS ERROR: {e}")
            return
            
    def save_debug_log(self, message):
    # Pointer log - save in Android/data so 1 click delete in Downloads cannot clear it
        try:
            import os
            log_path = "mitra_debug_log.txt"
            if IS_ANDROID:
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                activity = PythonActivity.mActivity
                # This gives /storage/emulated/0/Android/data/com.kalashade.mitra.mitra/files
                external_dir = activity.getExternalFilesDir(None).getAbsolutePath()
                log_path = os.path.join(external_dir, "mitra_debug_log.txt")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"{message}\n")
        except Exception as e:
            print(f"DEBUG LOG ERROR: {e}")        

    def set_privacy_mode(self, mode):
        if mode in ["show_only", "show_and_tell"]:
            self.privacy_mode = mode
        return self.privacy_mode

    def get_privacy_mode(self):
        return getattr(self, "privacy_mode", "show_and_tell")

    def toggle_privacy(self):
        if self.get_privacy_mode() == "show_only":
            self.privacy_mode = "show_and_tell"
        else:
            self.privacy_mode = "show_only"
        return self.privacy_mode

    def write_log(self, message):
        with open("mitra_log.txt", "a", encoding="utf-8") as f:
            now = datetime.datetime.now().strftime("%d-%m-%Y %H:%M")
            f.write(f"[{now}] {message}\n")

    def ask_ai(self, prompt):
        self.load_secrets()
        gemini_key = self.secrets.get("GEMINI_API_KEY", "") or self.secrets.get("gemini_api_key", "")
        groq_key = self.secrets.get("GROQ_API_KEY", "") or self.secrets.get("groq_api_key", "")
        if not gemini_key and not groq_key:
            return "Mitra is in Offline mode. No API key."

        # Try Gemini first
        try:
            gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={gemini_key}"
            headers = {"Content-Type": "application/json"}
            data = {
                "contents": [{"parts": [{"text": prompt}]}]
            }
            # New - urllib
            req = urllib.request.Request(gemini_url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
            with urllib.request.urlopen(req, timeout=20) as response:
                result = json.loads(response.read().decode('utf-8'))
            reply = result["candidates"][0]["content"]["parts"][0]["text"]
            return reply
        except Exception as e:
            print(f"Gemini failed: {e}")
            pass

        # Try Groq second
        try:
            groq_url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {groq_key}"
            }
            data = {
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}]
            }
            # New - urllib - same pattern
            req = urllib.request.Request(groq_url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
            with urllib.request.urlopen(req, timeout=20) as response:
                result = json.loads(response.read().decode('utf-8'))
            reply = result["choices"][0]["message"]["content"]
            return reply
        except Exception as e:
            print(f"Groq failed: {e}")
            return "Sorry, both AI failed. Please check internet and API keys."
            
    def get_user_name(self):
        try:
            import sqlite3
            conn = sqlite3.connect("mitra_memory.db")
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT)")
            cur.execute("SELECT value FROM memory WHERE key = ?", ("user_name",))
            row = cur.fetchone()
            conn.close()
            if row:
                return row[0]
        except Exception:
            pass
        return None

    def set_user_name(self, name):
        try:
            import sqlite3
            conn = sqlite3.connect("mitra_memory.db")
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT)")
            cur.execute("INSERT OR REPLACE INTO memory VALUES (?, ?)", ("user_name", name))
            conn.commit()
            conn.close()
        except Exception:
            pass

    def handle_command(self, user_text):
        text = (user_text or "").strip()
        low = text.lower()

        if low in ["hello", "hi", "hello mitra", "hey mitra"]:
            user_name = self.get_user_name()
            if not user_name:
                reply = "Hello! I am Mitra. What is your name?"
                self.speak(reply)
                return reply
            reply = f"Hello {user_name}! I am Mitra. How can I help you today?"
            self.speak(reply)
            return reply

        if low.startswith("my name is "):
            name = text[11:].strip().title()
            self.set_user_name(name)
            reply = f"Nice to meet you, {name}! I will remember you."
            self.speak(reply)
            return reply

        if "time" in low:
            reply = f"Bro, time is {datetime.datetime.now().strftime('%H:%M')}"
            self.speak(reply)
            return reply

        if "date" in low:
            reply = f"Bro, today is {datetime.datetime.now().strftime('%d %B %Y')}"
            self.speak(reply)
            return reply

        if low.startswith("remember "):
            try:
                conn = sqlite3.connect("mitra_memory.db")
                cur = conn.cursor()
                cur.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT)")
                cur.execute("INSERT OR REPLACE INTO memory VALUES (?, ?)", ("user_note", text[9:]))
                conn.commit()
                conn.close()
                reply = "Okay, remembered."
            except:
                reply = "Okay, remembered."
            self.speak(reply)
            return reply

        if "recall" in low:
            try:
                conn = sqlite3.connect("mitra_memory.db")
                cur = conn.cursor()
                cur.execute("SELECT value FROM memory WHERE key=?", ("user_note",))
                row = cur.fetchone()
                conn.close()
                if row:
                    reply = f"You said: {row[0]}"
                else:
                    reply = "I don't remember anything yet."
            except:
                reply = "I don't remember anything yet."
            self.speak(reply)
            return reply

        if low.startswith("open "):
            # Brain orders Hands
            if "youtube" in low:
                self.save_debug_log(f"POINTER: User said: {text} | Low: {low} | Calling Hands.open_youtube")
                reply = self.hands.open_youtube()
                self.save_debug_log(f"POINTER: Hands returned: {reply}")
            
            elif "amazon" in low:
                self.save_debug_log(f"POINTER: User said: {text} | Low: {low} | Calling Hands.open_amazon")
                reply = self.hands.open_amazon()
                self.save_debug_log(f"POINTER: Hands returned: {reply}")
            elif "flipkart" in low:
                self.save_debug_log(f"POINTER: User said: {text} | Low: {low} | Calling Hands.open_flipkart")
                reply = self.hands.open_flipkart()
                self.save_debug_log(f"POINTER: Hands returned: {reply}")
            else:
                app_name = low.replace("open", "").strip()
                reply = self.hands.open_app_by_name(app_name)
            self.speak(reply)
            return reply

        reply = self.ask_ai(text)
        self.speak(reply)
        return reply

    def get_user_name(self):
        try:
            conn = sqlite3.connect("mitra_memory.db")
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS user_info (key TEXT PRIMARY KEY, value TEXT)")
            cur.execute("SELECT value FROM user_info WHERE key = 'user_name'")
            row = cur.fetchone()
            conn.close()
            if row:
                return row[0]
            return None
        except:
            return None

    def set_user_name(self, name):
        conn = sqlite3.connect("mitra_memory.db")
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS user_info (key TEXT PRIMARY KEY, value TEXT)")
        cur.execute("INSERT OR REPLACE INTO user_info (key, value) VALUES ('user_name', ?)", (name,))
        conn.commit()
        conn.close()

    def listening_loop(self):
        # First time: ask name, save it, use it later
        user_name = self.get_user_name()
        if not user_name:
            self.speak("Hello! I am Mitra. How can I help you today? What is your name?")
            name_command = self.listen()
            if "my name is" in name_command:
                user_name = name_command.replace("my name is", "").strip().title()
                self.set_user_name(user_name)
                self.speak(f"Nice to meet you, {user_name}!")
            else:
                user_name = "friend"
        else:
            self.speak(f"Hello {user_name}! I am Mitra. How can I help you today?")

        last_heard = time.time()

        while True:
            command = self.listen()
            print(f"DEBUG - Mitra heard: [{command}]")

            # Silent? Check 15 second auto-off
            if command == "":
                if time.time() - last_heard > 15:
                    self.speak(f"I didn't hear you {user_name}, going to sleep.")
                    break
                time.sleep(0.5)
                continue

            # You spoke, reset timer
            last_heard = time.time()

            if self.is_stop(command):
                self.speak(f"Okay {user_name}, stopping now. Bye.")
                break

            if "mitra" in command:
                # Remove "mitra" and "hey", keep rest
                command = command.replace("mitra", "").replace("hey", "").strip()
                if command == "":
                    self.speak(f"Yes {user_name}, I am listening.")
                    last_heard = time.time()
                    command = self.listen()
                    print(f"DEBUG - Mitra heard: [{command}]")
                    if command == "":
                        continue
                    last_heard = time.time()
                    if self.is_stop(command):
                        self.speak(f"Okay {user_name}, stopping now. Bye.")
                        break

            # Save name if user says it in middle
            if "my name is" in command:
                user_name = command.replace("my name is", "").strip().title()
                self.set_user_name(user_name)
                self.speak(f"Okay, I will call you {user_name} from now.")
                last_heard = time.time()
                continue
            # Save name if user says it in middle
            # Here goes your normal command handling
            # Example: self.handle_command(command, user_name)
            # For now, just speak back
            # self.speak(f"You said: {command}")
        
    class Hands:
        # Hands inside Brain - only opens apps
        # Brain orders, Hands opens

        def is_app_installed(self, package_name):
            # Ask Android - "Do you have this app?"
            if not IS_ANDROID:
                return True  # Laptop has no apps, so treat as True
            try:
                from jnius import autoclass, cast
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                current_activity = cast("android.app.Activity", PythonActivity.mActivity)
                package_manager = current_activity.getPackageManager()
                package_manager.getPackageInfo(package_name, 0)
                return True  # Found, app is installed
            except Exception:
                return False  # Not found, app is not installed
        
        def _open_url(self, url, package_name=None):
            # Common helper - try app first, website as backup
            if IS_ANDROID:
                try:
                    from jnius import autoclass, cast
                    PythonActivity = autoclass("org.kivy.android.PythonActivity")
                    Intent = autoclass("android.content.Intent")
                    Uri = autoclass("android.net.Uri")
                    current_activity = cast("android.app.Activity", PythonActivity.mActivity)

                    # 1. Try to open real app first
                    if package_name:
                        try:
                            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                            intent.setPackage(package_name)
                            current_activity.startActivity(intent)
                            return True
                        except Exception:
                            # App not installed, fall back to website
                            pass

                    # 2. Open website in browser
                    fallback = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                    current_activity.startActivity(fallback)
                    return True
                except Exception as e:
                    print(f"Hands open failed: {e}")
                    return False
            else:
                # Laptop - always website
                import webbrowser
                webbrowser.open(url)
                return True

        def open_youtube(self, search_query=None):
            # YouTube - open + search videos
            # 1st - Check if app is installed
            if not self.is_app_installed("com.google.android.youtube"):
                return "This app is not installed."

            # 2nd - If installed, open it
            if search_query:
                url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
            else:
                url = "https://www.youtube.com"
            self._open_url(url, package_name="com.google.android.youtube")
            if search_query:
                return f"Searching {search_query} on YouTube."
            return "Opening YouTube now."

        def open_amazon(self, search_query=None):
            # 【entity-Amazon¦canonical_name=Amazon】 - open + search products
            # 1st - Check if app is installed
            if not self.is_app_installed("com.【entity-amazon¦canonical_name=Amazon】.mShop.android.shopping"):
                return "This app is not installed."

            # 2nd - If installed, open it
            if search_query:
                url = f"https://www.amazon.in/s?k={search_query.replace(' ', '+')}"
            else:
                url = "https://www.amazon.in"
            self._open_url(url, package_name="com.【entity-amazon¦canonical_name=Amazon】.mShop.android.shopping")
            if search_query:
                return f"Searching {search_query} on 【entity-Amazon¦canonical_name=Amazon】."
            return "Opening 【entity-Amazon¦canonical_name=Amazon】 now."

        def open_flipkart(self, search_query=None):
            # 【entity-Flipkart¦canonical_name=Flipkart】 - open + search products
            # 1st - Check if app is installed
            if not self.is_app_installed("com.【entity-flipkart¦canonical_name=Flipkart】.android"):
                return "This app is not installed."

            # 2nd - If installed, open it
            if search_query:
                url = f"https://www.flipkart.com/search?q={search_query.replace(' ', '%20')}"
            else:
                url = "https://www.flipkart.com"
            self._open_url(url, package_name="com.【entity-flipkart¦canonical_name=Flipkart】.android")
            if search_query:
                return f"Searching {search_query} on 【entity-Flipkart¦canonical_name=Flipkart】."
            return "Opening 【entity-Flipkart¦canonical_name=Flipkart】 now."

        def open_app_by_name(self, app_name):
            # Any other app - only open, no search
            # Ask Android - "Do you have this app?"
            if IS_ANDROID:
                try:
                    from jnius import autoclass, cast
                    PythonActivity = autoclass("org.kivy.android.PythonActivity")
                    current_activity = cast("android.app.Activity", PythonActivity.mActivity)
                    package_manager = current_activity.getPackageManager()

                    # Get all installed apps from Android
                    installed_apps = package_manager.getInstalledApplications(0)
                    found_package = None
                    for app in installed_apps:
                        app_label = str(package_manager.getApplicationLabel(app))
                        if app_name.lower() in app_label.lower():
                            found_package = app.packageName
                            break

                    # After loop - check if found
                    if found_package is None:
                        return f"App {app_name} has not been installed."

                    launch_intent = package_manager.getLaunchIntentForPackage(found_package)
                    if launch_intent is not None:
                        current_activity.startActivity(launch_intent)
                        return f"Opening {app_name} now."
                    else:
                        return f"Cannot open {app_name}."
                except Exception as e:
                    print(f"Open app failed: {e}")
                    return f"Cannot open {app_name}."
            else:
                # Laptop - open Google search for app
                import webbrowser
                webbrowser.open(f"https://www.google.com/search?q={app_name}")
                return f"Opening {app_name} in browser."