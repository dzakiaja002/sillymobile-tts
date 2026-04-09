import asyncio
import edge_tts
from flask import Flask, request, send_file
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

SAVE_PATH = "temp_voice.mp3"

async def generate_voice(text, voice, rate, pitch):
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await communicate.save(SAVE_PATH)

# FUNGSI PEMBERSIH KHUSUS
def bersihkan_param(val, default_val):
    if not val: return default_val
    # Hapus spasi di depan/belakang, ganti spasi jadi +
    hasil = val.strip().replace(' ', '+')
    # Jika tidak ada tanda + atau - di depan, tambahkan +
    if not hasil.startswith(('+', '-')):
        hasil = '+' + hasil
    return hasil

@app.route('/tts', methods=['GET'])
def tts_engine():
    text = request.args.get('text', '')
    voice = request.args.get('voice', 'id-ID-GadisNeural') 
    
    # Gunakan pembersih otomatis
    rate = bersihkan_param(request.args.get('rate'), '+0%')
    pitch = bersihkan_param(request.args.get('pitch'), '+0Hz')

    # Cetak di CMD buat mastiin gak ada spasi lagi
    print(f"DEBUG -> Text: {text[:20]}... | Rate: '{rate}' | Pitch: '{pitch}'")

    if not text:
        return "Teks kosong!", 400

    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(generate_voice(text, voice, rate, pitch))
        return send_file(SAVE_PATH, mimetype="audio/mpeg")
    except Exception as e:
        print(f"ERROR: {e}")
        return f"Gagal: {str(e)}", 500

if __name__ == '__main__':
    print("Pabrik Suara Edge-TTS Aktif di Port 50030...")
    app.run(host='0.0.0.0', port=50030)
