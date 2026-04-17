import tkinter as tk
from tkinter import ttk, filedialog
from deep_translator import GoogleTranslator
from gtts import gTTS
import pygame
import os
import uuid
import threading
import pyttsx3

# Initialize
pygame.mixer.init()
engine = pyttsx3.init()

# 🌍 Updated Languages (safe + fallback handled)
language_codes = {
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Bengali": "bn",

    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",

    # fallback languages
    "Chinese": "zh-CN",
    "Arabic": "ar",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa"
}

last_audio_file = None
history = []

# Chatbot
def chatbot_response(text):
    text = text.lower()
    if "hello" in text:
        return "Hello! How can I help you?"
    elif "bye" in text:
        return "Goodbye! Have a nice day!"
    else:
        return text

# Play audio
def play_audio(file):
    pygame.mixer.music.load(file)
    pygame.mixer.music.set_volume(volume_scale.get())
    pygame.mixer.music.play()

# ✅ Safe gTTS generator
def generate_audio(text, lang_code, filename):
    try:
        tts = gTTS(text=text, lang=lang_code)
        tts.save(filename)
        return True
    except Exception as e:
        print("gTTS failed:", e)
        return False

# ✅ Fallback TTS (offline)
def fallback_tts(text, filename):
    engine.save_to_file(text, filename)
    engine.runAndWait()

# Main function
def translate_and_speak():
    global last_audio_file

    user_text = input_text.get("1.0", tk.END).strip()
    if not user_text:
        return

    selected_language = language_choice.get()
    lang_code = language_codes[selected_language]

    bot_text = chatbot_response(user_text)

    translated_text = GoogleTranslator(
        source="auto",
        target=lang_code
    ).translate(bot_text)

    # Display output
    output_text.config(state="normal")
    output_text.delete("1.0", tk.END)
    output_text.insert("1.0", f"You: {user_text}\n\nBot: {translated_text}")
    output_text.config(state="disabled")

    # Save history
    history.append(f"{user_text} → {translated_text}")
    update_history()

    # Generate audio file
    filename = f"speech_{uuid.uuid4().hex}.mp3"
    last_audio_file = filename

    # ✅ Try gTTS first
    success = generate_audio(translated_text, lang_code, filename)

    # ❗ If failed → fallback
    if not success:
        fallback_tts(translated_text, filename)

    threading.Thread(target=play_audio, args=(filename,)).start()

# 📄 File Input
def load_file():
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            input_text.delete("1.0", tk.END)
            input_text.insert(tk.END, content)

# 🕓 History Update
def update_history():
    history_box.config(state="normal")
    history_box.delete("1.0", tk.END)
    for item in history[-10:]:
        history_box.insert(tk.END, item + "\n\n")
    history_box.config(state="disabled")

# 🔊 Audio Controls
def pause_audio():
    pygame.mixer.music.pause()

def resume_audio():
    pygame.mixer.music.unpause()

def stop_audio():
    pygame.mixer.music.stop()

# Save audio
def save_audio():
    global last_audio_file
    if last_audio_file and os.path.exists(last_audio_file):
        path = filedialog.asksaveasfilename(defaultextension=".mp3")
        if path:
            os.replace(last_audio_file, path)

# Clear chat
def clear_chat():
    input_text.delete("1.0", tk.END)
    output_text.config(state="normal")
    output_text.delete("1.0", tk.END)
    output_text.config(state="disabled")

# ================= GUI =================
root = tk.Tk()
root.title("Multilingual Voice Chatbot")
root.geometry("750x780")
root.configure(bg="#1e1e2f")

# Title
tk.Label(root, text="🌍 Multilingual Voice Chatbot",
         font=("Segoe UI", 18, "bold"),
         bg="#1e1e2f", fg="white").pack(pady=10)

# Input Frame
frame1 = tk.Frame(root, bg="#2b2b3c")
frame1.pack(padx=10, pady=5, fill="x")

tk.Label(frame1, text="Enter Text", bg="#2b2b3c", fg="white").pack(anchor="w")
input_text = tk.Text(frame1, height=4, bg="#1e1e2f", fg="white")
input_text.pack(fill="x", pady=5)

tk.Button(frame1, text="📄 Load File", command=load_file,
          bg="#9C27B0", fg="white").pack(anchor="e", pady=5)

# Settings
frame2 = tk.Frame(root, bg="#2b2b3c")
frame2.pack(padx=10, pady=5, fill="x")

tk.Label(frame2, text="Language", bg="#2b2b3c", fg="white").grid(row=0, column=0, padx=5)
language_choice = ttk.Combobox(frame2, values=list(language_codes.keys()), state="readonly")
language_choice.set("English")
language_choice.grid(row=0, column=1, padx=5)

tk.Label(frame2, text="Volume", bg="#2b2b3c", fg="white").grid(row=0, column=2)
volume_scale = tk.Scale(frame2, from_=0, to=1, resolution=0.1,
                        orient="horizontal", bg="#2b2b3c", fg="white")
volume_scale.set(1)
volume_scale.grid(row=0, column=3)

# Buttons
frame3 = tk.Frame(root, bg="#1e1e2f")
frame3.pack(pady=10)

tk.Button(frame3, text="▶ Translate & Speak",
          command=translate_and_speak,
          bg="#4CAF50", fg="white").grid(row=0, column=0, padx=10)

tk.Button(frame3, text="💾 Save Audio",
          command=save_audio,
          bg="#2196F3", fg="white").grid(row=0, column=1, padx=10)

tk.Button(frame3, text="🧹 Clear",
          command=clear_chat,
          bg="#f44336", fg="white").grid(row=0, column=2, padx=10)

# 🔊 Audio Controls
frame4 = tk.Frame(root, bg="#1e1e2f")
frame4.pack(pady=5)

tk.Button(frame4, text="⏸ Pause", command=pause_audio, bg="#ff9800", fg="white").grid(row=0, column=0, padx=10)
tk.Button(frame4, text="▶ Resume", command=resume_audio, bg="#4CAF50", fg="white").grid(row=0, column=1, padx=10)
tk.Button(frame4, text="⏹ Stop", command=stop_audio, bg="#f44336", fg="white").grid(row=0, column=2, padx=10)

# Output
frame5 = tk.Frame(root, bg="#2b2b3c")
frame5.pack(padx=10, pady=5, fill="both", expand=True)

tk.Label(frame5, text="Output", bg="#2b2b3c", fg="white").pack(anchor="w")
output_text = tk.Text(frame5, height=8, state="disabled", bg="#1e1e2f", fg="white")
output_text.pack(fill="both", expand=True)

# History Panel
frame6 = tk.Frame(root, bg="#2b2b3c")
frame6.pack(padx=10, pady=5, fill="both", expand=True)

tk.Label(frame6, text="History", bg="#2b2b3c", fg="white").pack(anchor="w")
history_box = tk.Text(frame6, height=6, state="disabled", bg="#1e1e2f", fg="white")
history_box.pack(fill="both", expand=True)

root.mainloop()