from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.clock import Clock
import threading, time, datetime, json
from mitra_stage_4 import MitraBrain
brain = MitraBrain()

try:
    from android.permissions import request_permissions, Permission
    request_permissions([Permission.RECORD_AUDIO])
except:
    pass

class MitraUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        top_bar = BoxLayout(orientation="horizontal", size_hint_y=0.1)
        title_label = Label(text="Mitra", halign="left", valign="middle")
        gear_btn = Button(text="⚙️", size_hint_x=0.15)
        gear_btn.bind(on_press=self.open_settings)
        top_bar.add_widget(title_label)
        top_bar.add_widget(gear_btn)
        self.add_widget(top_bar)

        self.chat_label = Label(text="Hi, I'm Mitra", size_hint_y=None, halign="left", valign="top")
        self.chat_label.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
        self.chat_label.bind(texture_size=self.update_height)
        scroll = ScrollView()
        scroll.add_widget(self.chat_label)
        self.add_widget(scroll)

        type_bar = BoxLayout(orientation="horizontal", size_hint_y=0.1)
        self.type_input = TextInput(hint_text="Type here if MIC didn't hear...", multiline=False)
        send_btn = Button(text="Send", size_hint_x=0.2)
        send_btn.bind(on_press=self.on_send_typed)
        type_bar.add_widget(self.type_input)
        type_bar.add_widget(send_btn)
        self.add_widget(type_bar)

        self.mic_btn = Button(text="🎤 TAP TO SPEAK", size_hint_y=0.2, background_color=(0.2, 0.5, 1, 1))
        self.mic_btn.bind(on_press=self.on_mic)
        self.add_widget(self.mic_btn)
                # Don't let Android result binding crash UI
        try:
            self.bind_android_result()
        except Exception as e:
            print("bind_android_result failed, ignoring:", e)

    def update_height(self, instance, value):
        instance.height = value[1]

    def get_time(self):
        return time.strftime("%H:%M")

    def bind_android_result(self):
        try:
            from android import activity
            activity.bind(on_activity_result=self.on_activity_result)
            print("Android result bind OK")
        except Exception as e:
            print(f"bind failed: {e}")

    def on_activity_result(self, request_code, result_code, intent):
        if request_code == 1234 and intent is not None:
            try:
                import importlib
                jnius = importlib.import_module("jnius")
                autoclass = jnius.autoclass
                RecognizerIntent = autoclass('android.speech.RecognizerIntent')
                results = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                if results:
                    user_text = str(results.get(0))
                    Clock.schedule_once(lambda dt: self.after_listen(user_text))
            except Exception as e:
                print(f"result failed: {e}")
                Clock.schedule_once(lambda dt: self.after_listen(""))

    def on_mic(self, instance):
        self.mic_btn.background_color = (0.2, 0.8, 0.2, 1)
        self.mic_btn.text = "🎤 LISTENING..."
        threading.Thread(target=self.do_listen, daemon=True).start()

    def do_listen(self):
        try:
            import importlib
            jnius = importlib.import_module("jnius")
            autoclass = jnius.autoclass
            Intent = autoclass('android.content.Intent')
            RecognizerIntent = autoclass('android.speech.RecognizerIntent')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak now...")
            activity.startActivityForResult(intent, 1234)
            return
        except Exception as e:
            print(f"Android listen failed: {e}")
            Clock.schedule_once(lambda dt: self.after_listen(""))

    def after_listen(self, user_text):
        if not user_text:
            t = self.get_time()
            self.chat_label.text += f"\n[{t}] Mitra: Did not hear clearly. Please type below."
            self.mic_btn.background_color = (0.2, 0.5, 1, 1)
            self.mic_btn.text = "🎤 TAP TO SPEAK"
            return
        t = self.get_time()
        self.chat_label.text += f"\n[{t}] You: {user_text}"
        # Reload keys fresh every time, so Save works without restart
        try:
            brain.load_secrets()
        except:
            pass
        # Show thinking, so you know it is trying internet
        self.chat_label.text += f"\n[{t}] Mitra: Thinking..."
        answer = brain.handle_command(user_text)
        # Remove the Thinking line and show real answer
        # Simple way: just add answer below
        t = self.get_time()
        self.chat_label.text += f"\n[{t}] Mitra: {answer}"
        self.mic_btn.background_color = (0.2, 0.5, 1, 1)
        self.mic_btn.text = "🎤 TAP TO SPEAK"

    def on_send_typed(self, instance):
        _ = instance
        user_text = self.type_input.text.strip()
        if not user_text:
            return
        t = self.get_time()
        self.chat_label.text += f"\n[{t}] You: {user_text}"
        self.type_input.text = ""
        # Reload keys fresh every time, so Save works without restart
        try:
            brain.load_secrets()
        except:
            pass
        answer = brain.handle_command(user_text)
        t = self.get_time()
        self.chat_label.text += f"\n[{t}] Mitra: {answer}"

    def open_settings(self, instance):
        _ = instance
    # Use ScrollView so popup never overflows on small phone screen
        from kivy.uix.scrollview import ScrollView

        layout = GridLayout(cols=1, spacing=8, padding=10, size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))

    # Headings - white on dark, fixed height
        gemini_heading = Label(text="GEMINI", halign="left", valign="middle", size_hint_y=None, height=30, bold=True, color=(1, 1, 1, 1))
        gemini_heading.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))

    # Inputs - BLACK text on WHITE box, fixed height 50, so no overlap
        self.gemini_input = TextInput(
            hint_text="Enter Gemini API Key",
            multiline=False, password=True,
            foreground_color=(0, 0, 0, 1),
            background_color=(1, 1, 1, 1),
            cursor_color=(0, 0, 0, 1),
            size_hint_y=None, height=50
        )

        groq_heading = Label(text="GROQ", halign="left", valign="middle", size_hint_y=None, height=30, bold=True, color=(1, 1, 1, 1))
        groq_heading.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))

        self.groq_input = TextInput(
            hint_text="Enter Groq API Key",
            multiline=False, password=True,
            foreground_color=(0, 0, 0, 1),
            background_color=(1, 1, 1, 1),
            cursor_color=(0, 0, 0, 1),
            size_hint_y=None, height=50
        )

        # Info box - LIGHT GREY on dark, not white on white
        info_box = Label(
            text="Where to get keys:\nGemini: Go to Google AI Studio - aistudio.google.com - Create API Key\nGroq: Go to Groq Console - console.groq.com - Create API Key\nPaste key above and tap Save. Keys stay only on your phone.",
            halign="left", valign="top",
            size_hint_y=None, height=100,
            font_size="12sp",
            color=(0.85, 0.85, 0.85, 1)
        )
        info_box.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))

        # Buttons - all fixed height 50, so they don't stretch
        save_btn = Button(text="Save API Keys", size_hint_y=None, height=50)
        save_btn.bind(on_press=self.save_api_key)

        privacy_btn = Button(text=f"Privacy: {brain.get_privacy_mode()} - Tap to Toggle", size_hint_y=None, height=50)
        privacy_btn.bind(on_press=self.toggle_privacy)

        errors_btn = Button(text="View Errors", size_hint_y=None, height=50)
        errors_btn.bind(on_press=self.view_errors)

        clear_btn = Button(text="Clear Chat", size_hint_y=None, height=50)
        clear_btn.bind(on_press=self.clear_chat)

        about_btn = Button(text="About Mitra", size_hint_y=None, height=50)
        about_btn.bind(on_press=self.show_about)

        layout.add_widget(gemini_heading)
        layout.add_widget(self.gemini_input)
        layout.add_widget(groq_heading)
        layout.add_widget(self.groq_input)
        layout.add_widget(info_box)
        layout.add_widget(save_btn)
        layout.add_widget(privacy_btn)
        layout.add_widget(errors_btn)
        layout.add_widget(clear_btn)
        layout.add_widget(about_btn)

        # ScrollView wraps layout
        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        scroll.add_widget(layout)

        popup = Popup(title="Settings", content=scroll, size_hint=(0.9, 0.85))
        popup.open()
        self.settings_popup = popup    

    def save_api_key(self, _instance):
        _ = _instance  # Kivy passes button, we don't need it
        try:
            gemini_key = self.gemini_input.text.strip() if hasattr(self, "gemini_input") else ""
            groq_key = self.groq_input.text.strip() if hasattr(self, "groq_input") else ""
            ok = brain.save_api_key(gemini_key, groq_key)
            t = self.get_time()
            if ok:
                self.chat_label.text += f"\n[{t}] Mitra: Both API Keys saved. Now Online."
                try:
                    self.settings_popup.dismiss()
                except:
                    pass
            else:
                self.chat_label.text += f"\n[{t}] Mitra: Save failed, try again."
        except Exception as e:
            print("SAVE BUTTON ERROR:", e)
            try:
                self.chat_label.text += f"\n[{self.get_time()}] Mitra: Save error, but app still running."
            except:
                pass
                    
    def toggle_privacy(self, instance):
        _ = instance  # Button passed by Kivy, not needed
        current = brain.get_privacy_mode()
        new = "show_only" if current == "show_and_tell" else "show_and_tell"
        brain.set_privacy_mode(new)
        self.chat_label.text += f"\n[{self.get_time()}] Mitra: Privacy is now {new}."
        self.settings_popup.dismiss()

    def view_errors(self, instance):
        _ = instance  # Button passed by Kivy, not needed
        try:
            with open("errors.txt", "r", encoding="utf-8") as f:
                errors = f.read()
        except:
            errors = "No errors yet."
        self.chat_label.text += f"\n[{self.get_time()}] Errors:\n{errors}"
        self.settings_popup.dismiss()

    def clear_chat(self, instance):
        _ = instance  # Button passed by Kivy, not needed
        lines = self.chat_label.text.split("\n")
        error_lines = [l for l in lines if "Error" in l or "error" in l]
        if error_lines:
            with open("errors.txt", "a", encoding="utf-8") as f:
                for l in error_lines:
                    f.write(f"[{datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}] {l}\n")
        self.chat_label.text = "Hi, I'm Mitra"
        self.settings_popup.dismiss()

    def show_about(self, instance):
        _ = instance  # Button passed by Kivy, not needed
        self.chat_label.text += f"\n[{self.get_time()}] Mitra: Mitra by KalaShade. Offline + Online. 1 person, 1 AI, 2026."
        self.settings_popup.dismiss()

class MitraApp(App):
    def build(self):
        return MitraUI()

if __name__ == "__main__":
    MitraApp().run()