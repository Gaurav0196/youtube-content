import asyncio, json, edge_tts
VOICE = "hi-IN-MadhurNeural"
scenes = json.load(open("scenes.json"))
async def one(s):
    com = edge_tts.Communicate(s["text"], VOICE)
    words = []
    with open(f'{s["id"]}.mp3', "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] in ("WordBoundary","SentenceBoundary"):
                words.append({"o": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "w": ch["text"]})
    json.dump(words, open(f'{s["id"]}.words.json', "w"), ensure_ascii=False)
async def main():
    import os
    for s in scenes:
        for k in range(6):
            try: await one(s); print("ok", s["id"], flush=True); break
            except Exception as e: print("retry", s["id"], type(e).__name__, flush=True); await asyncio.sleep(3*(k+1))
        await asyncio.sleep(1)
asyncio.run(main())
