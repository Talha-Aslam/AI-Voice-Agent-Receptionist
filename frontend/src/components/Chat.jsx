import React from 'react';

export default function Chat({ messages, loading, onSend, input, setInput }) {
  return (
    <div>
      <div className="chat-history">
        {messages.map((m, idx) => (
          <div key={idx} className={`bubble ${m.from}`}>
            {m.text}
          </div>
        ))}
        {loading && <div className="typing">...thinking</div>}
      </div>
      <div className="input-row">
        <input
          placeholder="Type or speak your question"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') onSend(input);
          }}
        />
      </div>
    </div>
  );
}
