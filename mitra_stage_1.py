# MITRA STAGE 1 - STAND - Base, No AI
# Made by KalaShade - Laptop + Mobile, Same Code

import webbrowser
import datetime
import os

    # 1. HELLO
def talk(command):
    if "hello" in command:
        return "Mitra: Hello bro! I am here. Stand mode ON."
    
    # 2. HOW ARE YOU
    elif "how are you" in command:
        return "Mitra: I am doing great! How about you?"

    # 3. TIME
    elif "time" in command:
        now = datetime.datetime.now()
        return f"Mitra: Time is {now.strftime('%I:%M %p')}"

    # 4. DATE
    elif "date" in command:
        today = datetime.date.today()
        return f"Mitra: Today is {today}"
    
    #5. MONTH
    elif "month" in command:
        now = datetime.datetime.now()
        return f"Mitra: Month is {now.strftime('%B')}"

    #6. DAY
    elif "day" in command:
        now = datetime.datetime.now()
        return f"Mitra: Today is {now.strftime('%A')}, {now.day}"
    
    #7. YEAR
    elif "year" in command:
        now = datetime.datetime.now()
        return f"Mitra: Year is {now.year}"

    # 8. WHO ARE YOU
    elif "who are you" in command:
        return "Mitra: I am Mitra, Stage 1 Base. Created by KalaShade. No AI yet."

    # 9. HELP - Shows all commands
    elif "help" in command:
        return "Mitra: I can do:\n- hello, time, date, who are you\n- open youtube, open amazon\n- search for X, incognito search for X\n- bye"

    # 10. OPEN YOUTUBE - Laptop + Mobile
    elif "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube..."

    # 11. OPEN AMAZON - Your book page
    elif "open amazon" in command:
        webbrowser.open("https://www.amazon.in/dp/B0HS9617FD")
        return "Mitra: Opening your Twisted Tales book..."
    
    # 12. INCOGNITO SEARCH - Show only, No Tell, No History
    elif "incognito search for " in command:
        topic = command.replace("incognito search for ", "")
        webbrowser.open(f"https://www.bing.com/search?q={topic}")
        return f"Mitra: Incognito mode. Showing only, no tell, no history."

    # 13. SEARCH - Normal, Show + Tell
    elif "search for " in command:
        topic = command.replace("search for ", "")
        webbrowser.open(f"https://www.bing.com/search?q={topic}")
        return f"Mitra: Showing results for {topic}"
    
    # 14. BYE - Stop Mitra
    elif "bye" in command:
      return "Mitra: Bye bro. Tap somewhere else to quit. See you again, pakka Bhaiyaa."
        

    # 15. IF MITRA DOESN'T KNOW
    else:
        return "Mitra: I don't know that yet. This is only Stage 1. We will add it in Stage 2."