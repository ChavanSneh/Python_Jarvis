import pyttsx3
engine = pyttsx3.init()
engine.setProperty('rate', 170)
print("Testing voice...")
engine.say("Hello bro, can you hear me?")
engine.runAndWait()
print("Done.")