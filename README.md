<div align="center">
  <h1>⚡ Flux Assistant</h1>
  <p><em>Fully Responsive Intelligent Digital Assistant for You</em></p>
  
  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

Welcome to **Flux**, a highly configurable, real-time voice assistant built with an LLM core layer and augmented natively with powerful **Model Context Protocol (MCP)** tools.

Flux allows you to jump into a live voice dialogue where the underlying agent can fetch live knowledge, calculate arithmetic natively, search the web, and map out daily schedules!

---

## 🏗️ Architecture: How It Works

Flux operates by splitting into two cooperative parts that communicate seamlessly:

1. **The FastMCP Server**: A highly optimized background service that executes function calls—like fetching weather or checking news—and passes structured data back.
2. **The Voice Agent (LiveKit)**: The audio pipeline that listens to your microphone, reasons with Gemini Flash dynamically, speaks back with an OpenAI TTS, and pulls data iteratively from the MCP Server tools.

```mermaid
graph TD
    User([Microphone]) -->|Speaks| STT[STT: Sarvam Saaras v3]
    STT -->|Transcribes text| LLM
    LLM <-->|Requests Tool Actions| MCP[FastMCP / SSE Server]
    MCP -.-> Web[Live Search & World News]
    MCP -.-> Weather[Global Real-Time Weather]
    MCP -.-> Calc[Smart Math Evaluator]
    LLM -->|Generates response| TTS[TTS: OpenAI nova]
    TTS -->|Speaks out loud| Speaker[Speaker / LiveKit Room]
```

---

## ✨ Features and Capabilities

By default, the Flux MCP Server is fully loaded with a suite of dynamic capabilities directly out of the box:

- 🌤️ **Live Global Weather Tracking**: Integrates cleanly with Open-Meteo to pinpoint city coordinates and return detailed live location forecasts. Ask: *"Should I go outside in Rome today?"*
- 🧮 **High-Precision Calculator**: Avoids LLM-math hallucinations by parsing arithmetic questions through a secure python-eval environment. Ask: *"What is 4220 divided by 1.6?"*
- 🌐 **Web & World Monitor**: Read current top world news headlines instantly, or scrape specific website endpoints to digest articles directly. 
- 📝 **Productivity & Task Management**: A complete built-in task list manager (`tasks.json`). You can add tasks, complete them, or ask: *"Brief my day for me!"*

---

## 🚀 Quick Start Guide

### 1. Prerequisites

- **Python** `3.11+`
- **`uv` Package Manager**: Install via `pip install uv` or `curl -Lsf https://astral.sh/uv/install.sh | sh`
- **LiveKit Account**: A free [LiveKit Cloud](https://cloud.livekit.io) project.

### 2. Set Up the Project

Pull down the repository and sync the environment:
```bash
git clone https://github.com/your-username/flux-assistant.git
cd flux-assistant
uv sync  # Creates a `.venv` automatically and installs all core dependencies
```

### 3. Configure API Keys

We need to provide access keys to the language models and real-time audio channels.
```bash
cp .env.example .env
```
Open up your `.env` file and supply:
- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- `GOOGLE_API_KEY` (Gemini)
- `OPENAI_API_KEY` (TTS capabilities)
- `SARVAM_API_KEY` (STT capabilities natively tweaked for Indian-English)

### 4. Boot Up the Application

> **Note:** Both components must be running at the exact same time in split terminal windows!

**Terminal 1 — Boot the Backend Server:**
```bash
uv run flux
```
*This powers the brain. It waits silently at `http://127.0.0.1:8000/sse` ready to evaluate LLM actions securely.*

**Terminal 2 — Start the Voice Engine:**
```bash
uv run flux_voice
```
*This places the audio listener active inside a LiveKit cloud room immediately. Open your [LiveKit Playground](https://agents-playground.livekit.io) to connect and start speaking back!*

---

## 🛠️ Modifying the Server (Adding Custom Tools)

It is incredibly simple to expand the assistant's brain with new utilities:

1. Create a straightforward python file inside `flux/tools/`
2. Define a standard function with python syntax and wrap it in `@mcp.tool()`
3. Ensure it is registered inside `flux/tools/__init__.py`

*Note: Once you reload the main MCP script (Terminal 1), the LLM will instantly become aware of the new function capability!*

---

## 📜 Technology Stack Breakdown

- **MCP Protocol**: [FastMCP](https://github.com/jlowin/fastmcp)
- **Voice Pipeline**: [LiveKit Agents](https://github.com/livekit/agents)
- **Speech-To-Text**: Sarvam Saaras v3
- **Large Language Model**: Google Gemini 2.5 Flash
- **Text-To-Speech**: OpenAI Nova Voice

## 📄 License

This software is continuously licensed underneath the **[MIT License](LICENSE)**. Feel free to modify, distribute, and enhance it locally!
