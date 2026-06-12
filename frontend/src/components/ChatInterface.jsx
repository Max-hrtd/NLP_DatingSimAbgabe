import { useState, useRef, useEffect } from 'react';

export default function ChatInterface({ messages, onSend, disabled }) {
  const [input, setInput] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, disabled]);

  function handleSubmit(e) {
    e.preventDefault();
    if (!input.trim() || disabled) return;
    onSend(input.trim());
    setInput('');
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', marginTop: 14 }}>
      <style>{`
        @keyframes typing-bounce {
          0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
          30% { transform: translateY(-5px); opacity: 1; }
        }
      `}</style>

      <div style={{
        height: 250, overflowY: 'auto', padding: '12px 14px',
        background: '#f9fafb',
        border: '1px solid rgba(0,0,0,0.07)',
        borderRadius: 16,
        display: 'flex', flexDirection: 'column', gap: 10,
      }}>
        {messages.length === 0 && !disabled && (
          <p style={{ color: '#d1d5db', textAlign: 'center', margin: 'auto', fontSize: 14 }}>
            Schreib etwas, um das Gespräch zu starten...
          </p>
        )}
        {messages.map((msg, i) => (
          <div key={i} style={{ display: 'flex', justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
            <span style={{
              display: 'inline-block', padding: '10px 15px', borderRadius: 18,
              background: msg.role === 'user'
                ? 'linear-gradient(135deg, #ec4899, #8b5cf6)'
                : 'white',
              color: msg.role === 'user' ? 'white' : '#1f2937',
              boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
              border: msg.role === 'user' ? 'none' : '1px solid rgba(0,0,0,0.07)',
              maxWidth: '78%', lineHeight: 1.5, fontSize: 14,
            }}>
              {msg.content}
            </span>
          </div>
        ))}

        {disabled && (
          <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
            <span style={{
              display: 'inline-flex', alignItems: 'center', gap: 5,
              padding: '12px 16px', borderRadius: 18,
              background: 'white',
              boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
              border: '1px solid rgba(0,0,0,0.07)',
            }}>
              {[0, 1, 2].map(i => (
                <span key={i} style={{
                  width: 7, height: 7, borderRadius: '50%',
                  background: '#d1d5db',
                  display: 'inline-block',
                  animation: 'typing-bounce 1.2s infinite',
                  animationDelay: `${i * 0.2}s`,
                }} />
              ))}
            </span>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} style={{ display: 'flex', gap: 10, marginTop: 10 }}>
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          disabled={disabled}
          placeholder={disabled ? 'Warte auf Antwort...' : 'Schreib etwas...'}
          style={{
            flex: 1, padding: '12px 16px', borderRadius: 12,
            border: '1px solid rgba(0,0,0,0.12)',
            fontSize: 14, outline: 'none',
            background: disabled ? '#f9fafb' : 'white',
            color: '#1f2937',
          }}
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          style={{
            padding: '12px 22px', borderRadius: 12, border: 'none',
            background: disabled || !input.trim()
              ? '#e5e7eb'
              : 'linear-gradient(135deg, #ec4899, #8b5cf6)',
            color: disabled || !input.trim() ? '#9ca3af' : 'white',
            cursor: disabled ? 'not-allowed' : 'pointer',
            fontSize: 14, fontWeight: 600,
            transition: 'background 0.2s',
            boxShadow: disabled || !input.trim() ? 'none' : '0 2px 10px rgba(236,72,153,0.3)',
          }}
        >
          Senden
        </button>
      </form>
    </div>
  );
}
