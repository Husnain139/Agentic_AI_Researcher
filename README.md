# 📡 AirWave – AI Real-Time Information Engine

> An agentic AI system that gathers live data from the internet, synthesizes it with LLMs, and delivers audio broadcasts on any topic — instantly.

---

## 🚀 Features

- **Live Web Scraping** — Pulls real-time data from Google News & Reddit
- **AI Synthesis** — Uses Groq / Claude (Anthropic) to generate broadcast-quality scripts
- **Voice Narration** — ElevenLabs TTS converts scripts to human-like MP3 audio (falls back to gTTS)
- **Agentic Pipeline** — LangChain + LangGraph orchestrates the full flow autonomously
- **Downloadable Output** — Export both the MP3 audio and the written script

---

## 🏗️ Architecture

```
User Input (Topic)
      │
      ▼
FastAPI Backend (/generate-news-audio)
      │
      ├─── NewsScraper (BrightData + Google News)
      └─── RedditScraper (Reddit API)
              │
              ▼
        Groq / Claude LLM  ──► Broadcast Script
              │
              ▼
       ElevenLabs TTS  ──► MP3 Audio
              │
              ▼
     Streamlit Frontend (AirWave UI)
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM | Groq + Anthropic Claude |
| Agents | LangChain / LangGraph |
| Scraping | BrightData, Reddit API |
| TTS | ElevenLabs SDK, gTTS (fallback) |

---

## ⚙️ Setup

### 1. Clone the repository
```bash
git clone https://github.com/Husnain139/Agentic_AI_Researcher.git
cd Agentic_AI_Researcher
```

### 2. Install dependencies
```bash
pip install pipenv
pipenv install
```

### 3. Configure environment variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
BRIGHTDATA_API_KEY=your_brightdata_api_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=your_user_agent
```

### 4. Run the backend
```bash
pipenv run python backend.py
```

### 5. Run the frontend (new terminal)
```bash
pipenv run streamlit run frontend.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📖 Usage

1. Open the AirWave UI
2. Select a data source: **News**, **Reddit**, or **Both**
3. Type any topic (e.g., *"Latest AI Tools"*, *"Climate Change"*, *"Crypto Market"*)
4. Click **🎙️ Generate Audio Broadcast**
5. Listen to your broadcast or download the MP3 / script

---

## 📁 Project Structure

```
├── backend.py          # FastAPI server & orchestration logic
├── frontend.py         # Streamlit UI (AirWave interface)
├── utils.py            # Core utilities: scraping, LLM calls, TTS
├── news_scraper.py     # Google News scraping via BrightData
├── reddit_scraper.py   # Reddit data retrieval
├── model.py            # Pydantic request models
├── Pipfile             # Dependency management
├── presentation.html   # Project presentation slides
└── .env                # API keys (not committed)
```

---

## 📜 License

MIT License — feel free to use and modify.
