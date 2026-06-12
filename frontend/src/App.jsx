import { useState, useEffect } from 'react';
import confetti from 'canvas-confetti';
import { getCharacters, sendMessage } from './api.js';
import CharacterSelectCard from './components/CharacterSelectCard.jsx';
import CharacterCard from './components/CharacterCard.jsx';
import ChatInterface from './components/ChatInterface.jsx';
import ConvictionBar from './components/ConvictionBar.jsx';

const STRATEGY_EMOJIS = { flattery: '🌸', humor: '😄', logic: '🧠', pressure: '⚡', casual: '💬' };
const STRATEGY_LABELS = { flattery: 'Schmeichelei', humor: 'Humor', logic: 'Logik', pressure: 'Druck', casual: 'Casual' };
const EMPTY_COUNTS = { casual: 0, flattery: 0, humor: 0, logic: 0, pressure: 0 };

function generateSessionId() {
  return crypto.randomUUID();
}

function ConfettiOnMount({ fire }) {
  useEffect(() => {
    if (!fire) return;
    confetti({ particleCount: 150, spread: 80, origin: { y: 0.6 }, colors: ['#ec4899', '#8b5cf6', '#f9a8d4', '#c4b5fd', '#fde68a'] });
  }, []);
  return null;
}

export default function App() {
  const [screen, setScreen] = useState('select');
  const [characters, setCharacters] = useState([]);
  const [selected, setSelected] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [mood, setMood] = useState('neutral');
  const [score, setScore] = useState(50);
  const [gameResult, setGameResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [strategyCounts, setStrategyCounts] = useState(EMPTY_COUNTS);

  useEffect(() => {
    getCharacters()
      .then(setCharacters)
      .catch(() => setError('Charaktere konnten nicht geladen werden.'));
  }, []);

  function startGame(character) {
    setSelected(character);
    setSessionId(generateSessionId());
    setMessages([]);
    setMood('neutral');
    setScore(50);
    setGameResult(null);
    setError(null);
    setStrategyCounts(EMPTY_COUNTS);
    setScreen('game');
  }

  async function handleSend(message) {
    if (message === '!win') {
      setScore(100);
      setGameResult('won');
      setScreen('end');
      return;
    }
    if (message === '!lose') {
      setScore(-1);
      setGameResult('lost');
      setScreen('end');
      return;
    }
    setLoading(true);
    setError(null);
    setMessages(prev => [...prev, { role: 'user', content: message }]);
    try {
      const data = await sendMessage(sessionId, selected.id, message);
      setMessages(prev => [...prev, { role: 'assistant', content: data.text }]);
      setMood(data.mood);
      setScore(data.conviction_score);
      if (data.persuasion_strategy) {
        setStrategyCounts(prev => ({
          ...prev,
          [data.persuasion_strategy]: (prev[data.persuasion_strategy] ?? 0) + 1,
        }));
      }
      if (data.game_over) {
        setGameResult(data.game_over);
        setScreen('end');
      }
    } catch {
      setError('Verbindung zum Server fehlgeschlagen.');
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setLoading(false);
    }
  }

  function resetGame() {
    setScreen('select');
    setSelected(null);
    setError(null);
  }

  // ── SELECT SCREEN ──────────────────────────────────────────────
  if (screen === 'select') {
    return (
      <div style={{ minHeight: '100vh', background: 'linear-gradient(160deg, #fdf4f7 0%, #f0f4ff 100%)' }}>
        <div style={{ maxWidth: 900, margin: '0 auto', padding: '56px 24px 48px' }}>
          <div style={{ textAlign: 'center', marginBottom: 52 }}>
            <h1 style={{
              fontSize: 40, fontWeight: 800, margin: 0,
              background: 'linear-gradient(135deg, #ec4899, #8b5cf6)',
              WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', backgroundClip: 'text',
            }}>Dating Simulator</h1>
            <p style={{ color: '#9ca3af', marginTop: 10, fontSize: 15 }}>
              Wähle einen Charakter und überzeuge ihn von einem Date.
            </p>
          </div>
          {error && <p style={{ color: '#ef4444', textAlign: 'center', marginBottom: 24, fontSize: 14 }}>{error}</p>}
          <div style={{ display: 'flex', gap: 28, justifyContent: 'center', flexWrap: 'wrap' }}>
            {characters.map(char => <CharacterSelectCard key={char.id} character={char} onSelect={startGame} />)}
          </div>
          <p style={{ textAlign: 'center', color: '#d1d5db', fontSize: 12, marginTop: 40 }}>
            Hover über eine Karte für Tipps ✨
          </p>
        </div>
      </div>
    );
  }

  // ── END SCREEN ─────────────────────────────────────────────────
  if (screen === 'end') {
    const won = gameResult === 'won';
    const topEntry = Object.entries(strategyCounts).reduce(
      (best, curr) => (curr[1] > best[1] ? curr : best),
      ['casual', 0]
    );
    const topStrategy = topEntry[0];
    const hasStrategies = topEntry[1] > 0;
    const wonImage = selected?.asset_paths?.won || selected?.asset_paths?.begeistert;

    const endScreenStyles = (
      <style>{`
        @keyframes fade-in-overlay { from { opacity: 0; } to { opacity: 1; } }
        @keyframes pop-in { from { transform: scale(0.88); opacity: 0; } to { transform: scale(1); opacity: 1; } }
        @media (max-width: 600px) { .won-image-panel { display: none !important; } }
      `}</style>
    );

    const resultCard = (
      <div style={{
        textAlign: 'center', padding: '28px 32px',
        background: 'white',
        border: `2px solid ${won ? 'rgba(34,197,94,0.35)' : 'rgba(239,68,68,0.35)'}`,
        borderRadius: 28,
        boxShadow: won
          ? '0 0 40px rgba(34,197,94,0.15), 0 8px 40px rgba(0,0,0,0.1)'
          : '0 0 40px rgba(239,68,68,0.15), 0 8px 40px rgba(0,0,0,0.25)',
        maxWidth: 400, width: '90%',
        animation: 'pop-in 0.35s ease forwards',
      }}>
        <div style={{ fontSize: 52, marginBottom: 8 }}>{won ? '🎉' : '💔'}</div>
        <h1 style={{ fontSize: 22, fontWeight: 800, margin: 0, color: won ? '#22c55e' : '#ef4444' }}>
          {won ? 'Date akzeptiert!' : 'Spiel verloren'}
        </h1>
        <p style={{ color: '#6b7280', margin: '6px 0 0', fontSize: 14 }}>
          {won ? `${selected.name} freut sich auf das Date!` : `${selected.name} möchte lieber alleine sein.`}
        </p>

        <div style={{
          margin: '12px 0 6px', padding: '8px 16px',
          background: won ? 'rgba(34,197,94,0.07)' : 'rgba(239,68,68,0.07)',
          borderRadius: 12,
        }}>
          <span style={{ fontSize: 12, color: '#9ca3af' }}>Finaler Score</span>
          <div style={{ fontSize: 22, fontWeight: 800, color: won ? '#22c55e' : '#ef4444', marginTop: 2 }}>
            {score} Punkte
          </div>
        </div>

        {hasStrategies && (
          <p style={{ color: '#6b7280', fontSize: 13, margin: '8px 0 10px' }}>
            Deine stärkste Strategie:{' '}
            <strong style={{ color: '#374151' }}>
              {STRATEGY_LABELS[topStrategy]} {STRATEGY_EMOJIS[topStrategy]}
            </strong>
          </p>
        )}

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, justifyContent: 'center', marginBottom: 16 }}>
          {Object.entries(strategyCounts).map(([label, count]) => {
            const isTop = label === topStrategy && hasStrategies;
            return (
              <span key={label} style={{
                padding: '4px 10px', borderRadius: 20, fontSize: 12,
                background: isTop ? (won ? 'rgba(34,197,94,0.12)' : 'rgba(239,68,68,0.12)') : '#f3f4f6',
                color: isTop ? (won ? '#16a34a' : '#dc2626') : '#6b7280',
                fontWeight: isTop ? 700 : 400,
                border: `1px solid ${isTop ? (won ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.3)') : 'rgba(0,0,0,0.07)'}`,
              }}>
                {STRATEGY_EMOJIS[label]} {STRATEGY_LABELS[label]} {count}×
              </span>
            );
          })}
        </div>

        <button
          onClick={resetGame}
          style={{
            padding: '10px 28px', borderRadius: 12, border: 'none',
            background: 'linear-gradient(135deg, #ec4899, #8b5cf6)',
            color: 'white', fontWeight: 700, fontSize: 15, cursor: 'pointer',
            boxShadow: '0 4px 16px rgba(236,72,153,0.35)',
          }}
        >
          Nochmal spielen
        </button>
      </div>
    );

    if (won) {
      return (
        <>
          {endScreenStyles}
          <ConfettiOnMount fire={true} />
          <div style={{
            height: '100vh',
            display: 'flex',
            background: 'linear-gradient(160deg, #fdf4f7 0%, #f0f4ff 100%)',
            overflow: 'hidden',
          }}>
            <div className="won-image-panel" style={{
              flex: '0 0 45%',
              overflow: 'hidden',
              position: 'relative',
            }}>
              <img
                src={wonImage}
                alt={selected?.name}
                style={{
                  width: '100%', height: '100%',
                  objectFit: 'cover',
                  objectPosition: 'top center',
                  animation: 'fade-in-overlay 0.6s ease forwards',
                }}
              />
            </div>
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '40px 32px',
            }}>
              {resultCard}
            </div>
          </div>
        </>
      );
    }

    return (
      <>
        {endScreenStyles}
        <div style={{
          position: 'fixed', inset: 0,
          background: 'rgba(15,10,20,0.65)',
          animation: 'fade-in-overlay 0.5s ease forwards',
          zIndex: 0,
        }} />
        <div style={{
          minHeight: '100vh',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          position: 'relative', zIndex: 1,
        }}>
          {resultCard}
        </div>
      </>
    );
  }

  // ── GAME SCREEN ────────────────────────────────────────────────
  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(160deg, #fdf4f7 0%, #f0f4ff 100%)' }}>
      <div style={{ maxWidth: 680, margin: '0 auto', padding: '16px 20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', marginBottom: 20, gap: 12 }}>
          <button
            onClick={resetGame}
            style={{
              padding: '8px 16px', borderRadius: 10,
              border: '1px solid rgba(0,0,0,0.1)',
              background: 'white', color: '#374151',
              cursor: 'pointer', fontSize: 14, fontWeight: 500,
              boxShadow: '0 1px 4px rgba(0,0,0,0.06)',
            }}
          >
            ← Zurück
          </button>
          <span style={{ color: '#9ca3af', fontSize: 14 }}>Charakter: {selected?.name}</span>
        </div>
        {error && <p style={{ color: '#ef4444', marginBottom: 12, fontSize: 13 }}>{error}</p>}
        <CharacterCard character={selected} mood={mood} />
        <ConvictionBar score={score} />
        <ChatInterface messages={messages} onSend={handleSend} disabled={loading} />
      </div>
    </div>
  );
}
