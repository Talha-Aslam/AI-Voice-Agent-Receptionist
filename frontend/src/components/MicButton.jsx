import React, { useEffect, useMemo, useRef, useState } from 'react';
import Waveform from './Waveform';

export default function MicButton({ listening, setListening, onTranscript, speaking }) {
  const recognitionRef = useRef(null);
  const [supported, setSupported] = useState(true);
  const [status, setStatus] = useState('idle');

  const label = useMemo(() => {
    if (!supported) return 'Mic unavailable';
    if (speaking) return 'Assistant speaking';
    if (status === 'listening') return 'Listening';
    if (status === 'error') return 'Mic error';
    return 'Tap to speak';
  }, [speaking, status, supported]);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setSupported(false);
      return;
    }
    const recog = new SpeechRecognition();
    recog.continuous = true;
    recog.interimResults = false;
    recog.lang = 'en-US';

    recog.onstart = () => {
      setStatus('listening');
      setListening(true);
    };

    recog.onresult = (event) => {
      const transcript = event.results[event.results.length - 1][0].transcript;
      onTranscript(transcript);
      recog.stop();
      setStatus('idle');
    };

    recog.onerror = () => {
      setStatus('error');
      setListening(false);
    };

    recog.onend = () => {
      setListening(false);
      if (!speaking) {
        setStatus('idle');
      }
    };

    recognitionRef.current = recog;
    return () => {
      recog.stop();
    };
  }, [onTranscript, setListening, speaking]);

  // Sync listening state with actual speech recognition start/stop
  useEffect(() => {
    if (!recognitionRef.current || !supported) return;
    try {
      if (listening) {
        setStatus('listening');
        recognitionRef.current.start();
      } else {
        recognitionRef.current.stop();
        if (!speaking) {
          setStatus('idle');
        }
      }
    } catch {
      // Ignore starting if already started, or stopping if already stopped
    }
  }, [listening, speaking, supported]);

  useEffect(() => {
    if (speaking) {
      setListening(false);
      setStatus('idle');
    }
  }, [speaking, setListening]);

  const toggle = () => {
    if (!recognitionRef.current || !supported) {
      setSupported(false);
      return;
    }
    if (speaking) return;
    setListening(!listening);
  };

  return (
    <div className="mic-wrap">
      <button
        className={`mic-btn ${listening ? 'active' : ''} ${speaking ? 'disabled' : ''}`}
        onClick={toggle}
        title={label}
        aria-label={label}
        disabled={!supported || speaking}
      >
        <span className="mic-icon" role="img" aria-label="mic">🎙️</span>
        {listening && <Waveform />}
      </button>
      <span className={`mic-status ${listening ? 'live' : ''}`}>{label}</span>
    </div>
  );
}

