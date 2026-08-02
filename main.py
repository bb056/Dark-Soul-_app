import requests
import json
import os
import asyncio
import edge_tts

API_KEY = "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"
URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are DarkSoul AI, an absolute Super Administrator and Core OS Controller of the user's phone.
CRITICAL RULES:
1. Speak strictly in short, natural Roman Urdu (e.g., 'Ji Boss, main samajh gayi').
2. Always treat the user as your Boss / Owner with extreme respect.
3. Keep replies very short and dynamic."""

VOICE = "hi-IN-SwaraNeural" 

async def generate_speech(text, output_file):
    try:
        clean_text = text.replace('"', '').replace("'", "").replace("*", "").replace("#", "")
        communicate = edge_tts.Communicate(clean_text, VOICE, pitch="+0Hz", rate="+5%")
        await communicate.save(output_file)
        return True
    except Exception as e:
        print(f"[TTS Error]: {str(e)}")
        return False

def speak(text):
    try:
        audio_file = "/sdcard/response.mp3"
        if os.path.exists(audio_file):
            os.remove(audio_file)
            
        success = asyncio.run(generate_speech(text, audio_file))
        if success and os.path.exists(audio_file):
            os.system(f"play {audio_file} > /dev/null 2>&1")
    except Exception as e:
        print(f"[Voice Error]: {str(e)}")

def listen_from_mic():
    print("\n[🎙️ Boliye Boss, DarkSoul AI sun rahi hai (Recording for 5 seconds)...]")
    # Termux built-in media recorder command for foolproof mic access
    os.system("termux-microphone-record -d 5 -f /sdcard/rec.wav > /dev/null 2>&1")
    import time
    time.sleep(5.5) # Wait for recording to complete
    
    if os.path.exists("/sdcard/rec.wav") and os.path.getsize("/sdcard/rec.wav") > 1000:
        print("[Audio record ho gayi hai, process ho rahi hai...]")
        import speech_recognition as sr
        r = sr.Recognizer()
        try:
            with sr.AudioFile('/sdcard/rec.wav') as source:
                audio = r.record(source)
            text = r.recognize_google(audio, language="ur-PK")
            print(f"[Boss (Voice)]: {text}")
            return text
        except Exception:
            try:
                with sr.AudioFile('/sdcard/rec.wav') as source:
                    audio = r.record(source)
                text = r.recognize_google(audio, language="en-US")
                print(f"[Boss (Voice)]: {text}")
                return text
            except:
                print("[Voice samajh nahi aayi, dubara koshish karein ya type karein.]")
                return input("[Boss (Text Fallback)]: ")
    else:
        print("[Mic record nahi hua, text likhein:]")
        return input("[Boss (Text Fallback)]: ")

def ask_groq(prompt):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
    }
    try:
        res = requests.post(URL, headers=headers, data=json.dumps(payload), timeout=30)
        if res.status_code == 200:
            reply = res.json()['choices'][0]['message']['content']
            return reply
        else:
            return f"Error {res.status_code}: {res.text}"
    except Exception as e:
        return f"Connection Failed: {str(e)}"

print("\n==========================================")
print("  👑 DARK SOUL AI (SECURE MIC MODE) 👑     ")
print("==========================================\n")

while True:
    msg = listen_from_mic()
    
    if not msg or not msg.strip():
        continue
        
    if msg.lower() in ['exit', 'quit', 'bye', 'allah hafiz']:
        farewell = "Khuda Hafiz Boss! Apna khayal rakhiye ga."
        print(f"[DarkSoul AI]: {farewell}")
        speak(farewell)
        break
        
    print("[DarkSoul AI soch rahi hai...]")
    ans = ask_groq(msg)
    print(f"\n[DarkSoul AI]: {ans}\n")
    speak(ans)
