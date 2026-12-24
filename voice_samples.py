"""Makes a short sample of each narrator voice."""
import asyncio, os
import edge_tts

VOICES = ["en-US-AndrewNeural", "en-US-BrianNeural", "en-US-ChristopherNeural",
          "en-US-GuyNeural", "en-US-AvaNeural", "en-US-AriaNeural"]
LINE = "Everyone in my town has one rule. Never look behind you after dark."


async def main():
    os.makedirs("samples", exist_ok=True)
    for v in VOICES:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(LINE, v, rate="+10%").save(f"samples/{v}.mp3")
                break
            except Exception as e:
                print(f"{v}: {type(e).__name__}", flush=True)
                if os.path.exists(f"samples/{v}.mp3"):
                    os.remove(f"samples/{v}.mp3")
                await asyncio.sleep(5)


asyncio.run(main())
