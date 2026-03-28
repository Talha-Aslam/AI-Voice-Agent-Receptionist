# AI Voice Receptionist 🤖🗣️

<div align="center">
  <img src="page.png" alt="AI Voice Receptionist Main Interface" width="800"/>
</div>

A cutting-edge, low-latency conversational AI Receptionist application built with **FastAPI**, **React**, **Groq (via LLaMa 3.3)**, and **ElevenLabs TTS**. It seamlessly manages real-time voice interactions, clinic appointments, scheduling, and dynamic patient inquiries.

## ✨ Features

- **Genuine Conversational AI:** Powered by the **Groq API** (`llama-3.3-70b-versatile`) for ultra-low latency inference, providing natural, human-like responses with tailored personalities (including "umm" and "uh" speech fillers).
- **Zero-Latency TTS Streaming:** Integrated with **ElevenLabs** (`eleven_turbo_v2_5`, Sarah voice profile) and configured for maximum streaming latency optimizations (`optimize_streaming_latency=4`). Audio streams instantly into the browser via native `<audio>` elements.
- **Dynamic Tool Calling:** The LLM integrates directly with a SQLite database using JSON schemas, granting the AI the autonomous ability to check doctor availability, validate slots, and book appointments accurately.
- **Modern Voice/Chat UI:** A beautifully aligned, single-panel React interface featuring real-time mic state tracking (idle, listening, processing) and sleek breathing waveform animations.
- **Automated Interaction Flow:** Automatically triggers a spoken greeting as soon as the patient opens the app to initiate the clinical workflow intuitively.
- **Automated Speech Recognition (STT):** Leverages the native browser `SpeechRecognition` API (Web Speech API) for instantaneous, free voice-to-text conversion. 

## 🏗️ Tech Stack

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** SQLModel / SQLite
- **LLM Engine:** Groq API natively linked with conversational states and tool (function) calling.
- **Text-to-Speech:** ElevenLabs API

### Frontend
- **Framework:** React + Vite
- **Styling:** Custom CSS with centered flex-layout bindings for waveform rendering.
- **STT/Audio:** Built-in Browser `SpeechRecognition` combined with direct streaming HTML5 `<audio>` attributes.

---

## 🚀 Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Groq API Key**
- **ElevenLabs API Key**

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Backend Setup
Navigate to the `backend` directory, create a virtual environment, and install dependencies.
```bash
cd backend
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory containing your keys:
```env
GROQ_API_KEY=your_groq_api_key_here
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
```

Start the backend server (with live reloading):
```bash
uvicorn app.main:app --reload --port 8000
```

*Optional but Recommended:* Seed the SQLite database with sample doctors and available time slots before interacting with the bot.
```bash
curl -X POST http://localhost:8000/seed
```

### 3. Frontend Setup
Open a new terminal, navigate to the `frontend` directory, and install npm packages.
```bash
cd frontend
npm install
```

Start the Vite development server:
```bash
npm run dev
```

*Note: If your backend is running on a port other than 8000, you can override the target API by creating a `.env` in the `frontend` directory:*
```env
VITE_API_BASE=http://localhost:8000
```

---

## 📖 Usage

1. Open your browser to `http://localhost:5173` (default Vite port).
2. Ensure you have given your browser microphone permissions.
3. Upon loading, the Receptionist will **automatically voice a greeting** and ask for your name. (Note: Some browsers block auto-play until you click anywhere on the page first).
4. Click the central **Microphone Button** to speak. The button will animate to indicate it's actively listening.
5. You can ask for doctor availability (e.g., `"What times does Dr. Smith have open tomorrow?"`) or book appointments directly (`"I need to book at 10 AM with Dr. Smith"`). 
6. The AI will query the database, book the valid slot, and vocally confirm your appointment!

---

## 📂 Project Structure

```text
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI Application & Endpoints
│   │   ├── models/                # SQLModel DB Schemas (Appointments, Doctors, Slots)
│   │   ├── services/
│   │   │   └── conversation.py    # Core Groq LLM logic & Tool/Function Calling
│   │   └── tts/
│   │       └── elevenlabs.py      # Ultra-low latency ElevenLabs TTS Streaming logic
│   ├── requirements.txt
│   └── .env
│
└── frontend/
    ├── src/
    │   ├── App.jsx                # Single-page orchestrator & Audio Auto-Play mechanics
    │   ├── components/
    │   │   └── MicButton.jsx      # Advanced STT State Machine (Idle/Listening/Error)
    │   └── styles.css             # Centered UI, Waveform animations, and Theming
    └── package.json
```

---

## 🤝 Contributing
Contributions, issues, and feature requests are welcome!

1. Fork the Project.
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`).
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the Branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

*Built with precision to provide the most fluid, realistic AI clinic receptionist experience possible.*
