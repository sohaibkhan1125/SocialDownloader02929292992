import os
import json
import uuid
from flask import Flask, render_template, request, jsonify, send_file
from pathlib import Path
import yt_dlp
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key')

DOWNLOAD_FOLDER = Path('downloads')
DOWNLOAD_FOLDER.mkdir(exist_ok=True)

download_status = {}

def get_format_string(quality, format_type):
    if quality == 'mp3' or format_type == 'mp3':
        return 'bestaudio/best'
    
    quality_map = {
        'original': 'bestvideo+bestaudio/best',
        'auto': 'bestvideo+bestaudio/best',
        '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
        '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
        '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
        '360p': 'bestvideo[height<=360]+bestaudio/best[height<=360]',
        '240p': 'bestvideo[height<=240]+bestaudio/best[height<=240]'
    }
    
    return quality_map.get(quality, 'bestvideo+bestaudio/best')

def download_video(url, quality, format_type, download_id):
    try:
        download_status[download_id] = {'status': 'processing', 'progress': 0, 'message': 'Starting download...'}
        
        output_path = str(DOWNLOAD_FOLDER / f'{download_id}')
        
        ydl_opts = {
            'format': get_format_string(quality, format_type),
            'outtmpl': output_path + '.%(ext)s',
            'progress_hooks': [lambda d: update_progress(d, download_id)],
            'quiet': True,
            'no_warnings': True,
        }
        
        if quality == 'mp3' or format_type == 'mp3':
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        elif format_type != 'default':
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': format_type,
            }]
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if not info:
                raise Exception("Failed to extract video information")
            
            filename = ydl.prepare_filename(info)
            
            if quality == 'mp3' or format_type == 'mp3':
                filename = Path(filename).with_suffix('.mp3')
            elif format_type != 'default':
                filename = Path(filename).with_suffix(f'.{format_type}')
            
            download_status[download_id] = {
                'status': 'completed',
                'progress': 100,
                'message': 'Download completed successfully!',
                'filename': str(filename),
                'title': info.get('title', 'video')
            }
    
    except Exception as e:
        download_status[download_id] = {
            'status': 'error',
            'progress': 0,
            'message': f'Error: {str(e)}'
        }

def update_progress(d, download_id):
    if d['status'] == 'downloading':
        try:
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            downloaded = d.get('downloaded_bytes', 0)
            if total > 0:
                percent = (downloaded / total) * 100
                download_status[download_id] = {
                    'status': 'downloading',
                    'progress': int(percent),
                    'message': f'Downloading... {int(percent)}%'
                }
        except:
            pass
    elif d['status'] == 'finished':
        download_status[download_id] = {
            'status': 'processing',
            'progress': 90,
            'message': 'Processing video...'
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    urls = data.get('urls', [])
    quality = data.get('quality', 'auto')
    format_type = data.get('format', 'default')
    
    if not urls:
        return jsonify({'error': 'No URLs provided'}), 400
    
    download_ids = []
    
    for url in urls:
        url = url.strip()
        if not url:
            continue
            
        download_id = str(uuid.uuid4())
        download_ids.append(download_id)
        
        thread = threading.Thread(target=download_video, args=(url, quality, format_type, download_id))
        thread.daemon = True
        thread.start()
    
    return jsonify({'download_ids': download_ids})

@app.route('/status/<download_id>')
def get_status(download_id):
    status = download_status.get(download_id, {'status': 'not_found', 'message': 'Download not found'})
    return jsonify(status)

@app.route('/download-file/<download_id>')
def download_file(download_id):
    status = download_status.get(download_id)
    if not status or status['status'] != 'completed':
        return jsonify({'error': 'File not ready'}), 404
    
    filename = status.get('filename')
    if not filename or not os.path.exists(filename):
        return jsonify({'error': 'File not found'}), 404
    
    title = status.get('title', 'video')
    download_name = f"{title}{Path(filename).suffix}"
    
    return send_file(filename, as_attachment=True, download_name=download_name)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
