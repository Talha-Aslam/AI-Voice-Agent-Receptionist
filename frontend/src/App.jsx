import React, { useEffect, useRef, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import Chat from './components/Chat';
import MicButton from './components/MicButton';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';
const INITIAL_GREETING = 'Hi, welcome to Aurora Clinic... um, may I have your name first?';

export default function App() {
  const [messages, setMessages] = useState([
    { from: 'bot', text: INITIAL_GREETING },
  ]);
  const [input, setInput] = useState('');
  const [patient, setPatient] = useState(null);
  const [sessionId] = useState(() => crypto.randomUUID());
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  const ttsAudioRef = useRef(null);
  const greetedOnceRef = useRef(false);

  const conversationMutation = useMutation({
    mutationFn: async (text) => {
      const res = await fetch(`${API_BASE}/conversation`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, session_id: sessionId, patient_phone: patient?.phone }),
      });
      if (!res.ok) throw new Error('Conversation failed');
      return res.json();
    },
    onSuccess: async (data) => {
      if (data.patient) setPatient(data.patient);
      if (data.streamed) {
        playStream(data.reply);
      }
    },
  });

  const playStream = (text) => {
    setListening(false);
    setSpeaking(true);
    // Setting src directly streams the audio as it downloads, removing the blob-wait delay!
    if (ttsAudioRef.current) {
      ttsAudioRef.current.src = `${API_BASE}/conversation/stream?text=${encodeURIComponent(text)}`;
      ttsAudioRef.current.play().catch((e) => {
        console.error('Audio play failed:', e);
        setSpeaking(false);
        setListening(true);
      });
    }
  };

  useEffect(() => {
    const audioEl = ttsAudioRef.current;
    if (!audioEl) return;
    const onEnd = () => {
      setSpeaking(false);
      setListening(true); // Automatically listen after AI finishes speaking
    };
    audioEl.addEventListener('ended', onEnd);
    return () => audioEl.removeEventListener('ended', onEnd);
  }, []);

  useEffect(() => {
    if (greetedOnceRef.current) return;
    greetedOnceRef.current = true;
    playStream(INITIAL_GREETING);
  }, []);

  const handleSend = (text) => {
    if (!text.trim()) return;
    const next = [...messages, { from: 'user', text }];
    setMessages(next);
    setInput('');
    conversationMutation.mutate(text, {
      onSuccess: (data) => {
        setMessages((prev) => [...prev, { from: 'bot', text: data.reply }]);
      },
    });
  };

  const handleMicResult = (transcript) => {
    handleSend(transcript);
  };

  return (
    <div className="app-shell">
      <audio ref={ttsAudioRef} />
      <header>
        <div>
          <div style={{ fontWeight: 700 }}>Aurora Clinic</div>
          <div style={{ color: '#94a3b8', fontSize: 14 }}>AI voice receptionist</div>
        </div>
        <div style={{ color: '#94a3b8' }}>Session: {sessionId.slice(0, 8)}</div>
      </header>
      <main>
        <div className="panel">
          <Chat messages={messages} loading={conversationMutation.isPending} onSend={handleSend} input={input} setInput={setInput} />
          <div className="input-row">
            <MicButton listening={listening} setListening={setListening} onTranscript={handleMicResult} speaking={speaking} />
            <button onClick={() => handleSend(input)}>Send</button>
          </div>
        </div>
      </main>
    </div>
  );
}
