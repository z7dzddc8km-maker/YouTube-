"""Fetch a YouTube video's transcript into transcript.txt. Usage: LINK=<link> python3 tools/transcript.py"""
import os, re, sys
from youtube_transcript_api import YouTubeTranscriptApi

link = os.environ.get("LINK", "").strip()
m = re.search(r"(?:v=|youtu\.be/|shorts/|live/|embed/|^)([\w-]{11})(?![\w-])", link)
if not m:
    sys.exit("That does not look like a YouTube link.")
vid = m.group(1)
try:
    found = list(YouTubeTranscriptApi().list(vid))
    if not found:
        sys.exit("This video has no captions.")
    best = sorted(found, key=lambda t: (not t.language_code.startswith("en"), t.is_generated))[0]
    text = " ".join(s.text.replace("\n", " ") for s in best.fetch())
except Exception as e:
    sys.exit(f"YouTube would not give the transcript ({type(e).__name__}).")
with open("transcript.txt", "w", encoding="utf-8") as f:
    f.write(f"https://youtu.be/{vid}\nLanguage: {best.language_code}\n\n{text}\n")
print(f"Saved {len(text.split())} words.")
