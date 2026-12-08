import mitra_stage_4 as brain

def main():
    brain.init_db()
    brain.speak("Hi bro, Mitra is ready. Say Hey Mitra.")
    print("Mitra is ready. Say Hey Mitra.")

    while True:
        try:
            # Stage 1 - Ear, from SAME brain
            command = brain.listen()
            if not command:
                continue

            print(f"You said: {command}")
            command = command.lower()

            # Quit
            if "quit" in command or "stop" in command:
                brain.speak("Okay bro, bye. Mitra is sleeping.")
                break

            # Report button
            if "report" in command or "problem" in command:
                msg = brain.report_problem()
                brain.speak(msg)
                continue

            # Stage 3 - Privacy session-wise, only for THIS question
            is_privacy = "privacy" in command

            # Stage 2 + 4 - Memory + Brain, ONE ENTRY
            # handle_command does: Offline (Remember, Time, Date, Open App) -> AI (Gemini/Groq)
            answer = brain.handle_command(command)

            # Stage 3 - Output
            if is_privacy:
                print(f"Mitra (privacy, show only): {answer}")
            else:
                # Respects global PRIVACY_MODE from Settings
                if brain.get_privacy_mode() == "show_only":
                    print(f"Mitra (show only): {answer}")
                else:
                    brain.speak(answer)

        except Exception as e:
            brain.write_log(f"Main Error: {e}")
            brain.speak("Bro, some error came. Check mitra_log.txt.")

if __name__ == "__main__":
    main()