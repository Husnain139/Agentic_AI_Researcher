from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
import os
import base64
from pathlib import Path
from dotenv import load_dotenv

from model import NewsRequest
from utils import generate_broadcast_news, text_to_audio_elevenlabs_sdk, tts_to_audio
from news_scraper import NewsScraper
from reddit_scraper import scrape_reddit_topics

app = FastAPI()
load_dotenv()


@app.post("/generate-news-audio")
async def generate_news_audio(request: NewsRequest):
    try:
        results = {}

        if request.source_type in ["news", "both"]:
            news_scraper = NewsScraper()
            results["news"] = await news_scraper.scrape_news(request.topics)

        if request.source_type in ["reddit", "both"]:
            results["reddit"] = await scrape_reddit_topics(request.topics)

        news_data = results.get("news", {})
        reddit_data = results.get("reddit", {})

        # Generate the broadcast script (plain text)
        news_summary = generate_broadcast_news(
            api_key=os.getenv("GROQ_API_KEY"),
            news_data=news_data,
            reddit_data=reddit_data,
            topics=request.topics
        )

        # Convert script to audio — try ElevenLabs first, fall back to gTTS
        audio_path = None
        tts_engine = "none"

        try:
            audio_path = text_to_audio_elevenlabs_sdk(
                text=news_summary,
                voice_id="JBFqnCBsd6RMkjVDRZzb",
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128",
                output_dir="audio"
            )
            tts_engine = "elevenlabs"
        except Exception as eleven_err:
            print(f"[WARN] ElevenLabs TTS failed ({eleven_err}), falling back to gTTS …")
            try:
                audio_path = tts_to_audio(text=news_summary, language="en")
                tts_engine = "gtts"
            except Exception as gtts_err:
                print(f"[WARN] gTTS also failed: {gtts_err}")

        # Build response: always include the script; include audio if available
        audio_b64 = None
        if audio_path and Path(audio_path).exists():
            with open(audio_path, "rb") as f:
                audio_b64 = base64.b64encode(f.read()).decode("utf-8")

        return JSONResponse(content={
            "script": news_summary,
            "audio_base64": audio_b64,      # None only if both TTS engines failed
            "tts_engine": tts_engine,        # useful for debugging
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False   # reload=True spawns multiple child processes that pile up on the same port
    )