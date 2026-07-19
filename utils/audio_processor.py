import os
import yt_dlp
import imageio_ffmpeg

# ----------------------------
# Configuration
# ----------------------------

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# imageio-ffmpeg gives the full path to ffmpeg.exe
FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()
FFMPEG_DIR = os.path.dirname(FFMPEG_PATH)

print("Using FFmpeg:", FFMPEG_PATH)


# ----------------------------
# Download + Convert to WAV
# ----------------------------

def download_youtube_audio(url: str) -> str:
    output_template = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "ffmpeg_location": FFMPEG_DIR,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)

    wav_file = os.path.splitext(filename)[0] + ".wav"

    if not os.path.exists(wav_file):
        raise FileNotFoundError(f"WAV file not created:\n{wav_file}")

    return wav_file


# ----------------------------
# Split into Chunks
# ----------------------------

from pydub import AudioSegment

AudioSegment.converter = FFMPEG_PATH


def chunk_audio(wav_path: str, chunk_minutes: int = 10):
    audio = AudioSegment.from_wav(wav_path)

    chunk_ms = chunk_minutes * 60 * 1000

    chunks = []

    base = os.path.splitext(os.path.basename(wav_path))[0]

    for i, start in enumerate(range(0, len(audio), chunk_ms), start=1):
        chunk = audio[start:start + chunk_ms]

        chunk_file = os.path.join(
            DOWNLOAD_DIR,
            f"{base}_chunk_{i}.wav"
        )

        chunk.export(chunk_file, format="wav")
        chunks.append(chunk_file)

    return chunks


# ----------------------------
# Main
# ----------------------------

def process_input(source):
    if source.startswith(("http://", "https://")):
        print("Downloading YouTube audio...")
        wav = download_youtube_audio(source)
    else:
        wav = source

    print("Chunking...")
    chunks = chunk_audio(wav)

    print(f"\nCreated {len(chunks)} chunk(s):")

    for c in chunks:
        print(c)

    return chunks


if __name__ == "__main__":
    url = input("Enter YouTube URL:\n")
    process_input(url)