from fastapi import FastAPI, Query, HTTPException
from yt_dlp import YoutubeDL
from fastapi.responses import FileResponse
import tempfile
import os
import logging

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="YouTube Audio API", description="Get MP3 from YouTube URL")

@app.get("/audio")
async def download_audio(url: str = Query(..., description="YouTube video URL")):
    if not url or "youtube.com" not in url and "youtu.be" not in url:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL")

    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, "audio")
        ydl_opts = {
            'format': 'bestaudio[ext=m4a]/bestaudio/best',
            'outtmpl': output_path,
            'quiet': False,
            'noplaylist': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '128',
            }],
            'postprocessor_args': ['-ar', '16000'],
        }
        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            mp3_file = output_path + ".mp3"
            if os.path.exists(mp3_file):
                return FileResponse(
                    mp3_file,
                    media_type="audio/mpeg",
                    filename="track.mp3"
                )
            else:
                raise HTTPException(status_code=500, detail="Failed to extract audio")
        except Exception as e:
            logging.error(f"Error: {e}")
            raise HTTPException(status_code=500, detail=str(e))