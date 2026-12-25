"""Natural voices for Chloe (runs on GitHub, needs internet). Writes chloe/voice/NN.mp3 and words.json."""
import asyncio, json, os
import edge_tts
VOICES = {"N": ("en-US-AndrewMultilingualNeural", "+2%", "+2Hz"),   # narrator the owner liked
          "C": ("en-US-AnaNeural", "+0%", "+4Hz"),                  # Chloe
          "U": ("en-US-AvaMultilingualNeural", "-6%", "+8Hz")}      # Pip the unicorn

async def main():
    os.makedirs("chloe/voice", exist_ok=True)
    words = []
    for i, (_, who, text) in enumerate(json.load(open("chloe/script.json"))):
        v, rate, pitch = VOICES[who]
        for attempt in range(6):                      # the service sometimes drops a request
            marks = []
            try:
                with open(f"chloe/voice/{i:02d}.mp3", "wb") as out:
                    async for c in edge_tts.Communicate(text, v, rate=rate, pitch=pitch, boundary="WordBoundary").stream():
                        if c["type"] == "audio":
                            out.write(c["data"])
                        elif c["type"] == "WordBoundary":
                            marks.append([c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7, c["text"]])
                if marks:
                    break
            except Exception as e:
                print("line", i, "attempt", attempt, type(e).__name__, flush=True)
            await asyncio.sleep(3 * (attempt + 1))
        else:
            raise SystemExit(f"no voice for line {i}")
        words.append(marks)
    json.dump(words, open("chloe/voice/words.json", "w"))

asyncio.run(main())
