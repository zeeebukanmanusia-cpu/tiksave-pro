from flask import Flask, render_template, request, jsonify, send_file
import requests
import io

app = Flask(__name__)

# --- Konfigurasi Helper ---
def get_tiktok_data(url):
    api_url = "https://www.tikwm.com/api/"
    try:
        print(f"[API] Mencari data untuk: {url}")
        resp = requests.post(api_url, data={'url': url}, timeout=15).json()
        return resp
    except Exception as e:
        print(f"[ERROR] Masalah API: {e}")
        return None

# --- Routes Utama ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_info', methods=['POST'])
def get_info():
    url = request.json.get('url')
    if not url:
        return jsonify({'error': 'URL tidak boleh kosong'}), 400
        
    data = get_tiktok_data(url)
    if data and data.get('code') == 0:
        print(f"[SUCCESS] Video ditemukan: {data['data'].get('title')[:30]}...")
        return jsonify(data['data'])
    
    print("[FAILED] Video tidak ditemukan atau link salah.")
    return jsonify({'error': 'Video tidak ditemukan atau link salah'}), 400

@app.route('/proxy_download')
def proxy_download():
    target_url = request.args.get('url')
    file_type = request.args.get('type', 'video')
    title = request.args.get('title', 'tiksave_file')
    
    print(f"[DOWNLOAD] Memulai pengunduhan {file_type}: {title}")
    
    if not target_url:
        return "URL Download tidak ditemukan", 404

    if not target_url.startswith('http'):
        target_url = "https://www.tikwm.com" + target_url
        
    try:
        resp = requests.get(target_url, timeout=30)
        ext = 'mp4' if file_type == 'video' else 'mp3'
        mimetype = 'video/mp4' if file_type == 'video' else 'audio/mpeg'
        
        file_io = io.BytesIO(resp.content)
        print(f"[DONE] File {title}.{ext} terkirim ke user.")
        return send_file(file_io, mimetype=mimetype, as_attachment=True, download_name=f"{title}.{ext}")
    except Exception as e:
        print(f"[ERROR] Download gagal: {e}")
        return "Gagal mengunduh file dari server TikTok", 500

# --- Routes Legalitas (Dibuat Ganda Agar Tidak Error 404) ---

@app.route('/privacy')
@app.route('/privacy-policy')
def privacy():
    # Pastikan file templates/privacy.html SUDAH ADA
    return render_template('privacy.html')

@app.route('/terms')
@app.route('/terms-of-service')
def terms():
    # Pastikan file templates/terms.html SUDAH ADA
    return render_template('terms.html')

@app.route('/contact')
def contact():
    # Pastikan file templates/contact.html SUDAH ADA
    return render_template('contact.html')

# --- Error Handling ---
# Jika user nyasar ke link yang salah, mereka akan dikembalikan ke Home
@app.errorhandler(404)
def page_not_found(e):
    print(f"[404] Ada yang nyasar ke: {request.path}")
    return render_template('index.html'), 404

if __name__ == '__main__':
    print("--- Server TikSave Pro Aktif di http://127.0.0.1:5000 ---")
    app.run(debug=True, host='0.0.0.0', port=5000)