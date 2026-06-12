import { useState } from 'react';

const STARS = (n) => '★'.repeat(n) + '☆'.repeat(4 - n);

const face = {
  position: 'absolute', inset: 0,
  backfaceVisibility: 'hidden',
  WebkitBackfaceVisibility: 'hidden',
  borderRadius: 22,
  overflow: 'hidden',
  display: 'flex',
  flexDirection: 'column',
};

export default function CharacterSelectCard({ character, onSelect }) {
  const [flipped, setFlipped] = useState(false);
  const locked = character.locked === true;

  return (
    <div
      onMouseEnter={() => setFlipped(true)}
      onMouseLeave={() => setFlipped(false)}
      style={{ perspective: '1200px', width: 260, height: 390, flexShrink: 0 }}
    >
      <div style={{
        position: 'relative', width: '100%', height: '100%',
        transformStyle: 'preserve-3d',
        transition: 'transform 0.65s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: flipped ? 'rotateY(180deg)' : 'none',
      }}>

        {/* FRONT */}
        <div style={{
          ...face,
          background: 'white',
          boxShadow: '0 4px 24px rgba(0,0,0,0.09)',
          border: '1px solid rgba(0,0,0,0.06)',
        }}>
          <img
            src={character.asset_paths?.neutral}
            alt={character.name}
            style={{ width: '100%', height: 210, objectFit: 'contain', objectPosition: 'center', background: '#f0eaf3' }}
            onError={e => { e.target.style.background = '#f0e4ea'; e.target.style.display = 'block'; }}
          />
          <div style={{ padding: '16px 18px', flex: 1, display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', alignItems: 'baseline', gap: 6 }}>
              <h3 style={{ margin: 0, color: '#1f2937', fontSize: 18, fontWeight: 700 }}>{character.name}</h3>
              <span style={{ color: '#9ca3af', fontSize: 14 }}>{character.age}</span>
              {locked && (
                <span style={{
                  fontSize: 10, color: '#ec4899', marginLeft: 'auto',
                  fontWeight: 700, letterSpacing: 1, background: '#fce7f3',
                  padding: '2px 7px', borderRadius: 20,
                }}>BALD</span>
              )}
            </div>
            <p style={{ fontSize: 13, color: '#6b7280', margin: '8px 0 0', lineHeight: 1.6, flex: 1 }}>
              {character.teaser}
            </p>
            <div style={{ marginTop: 12, color: '#f59e0b', fontSize: 15, letterSpacing: 2 }}>
              {STARS(character.difficulty_stars ?? 2)}
            </div>
          </div>
          {locked && (
            <div style={{
              position: 'absolute', inset: 0, background: 'rgba(255,255,255,0.65)',
              borderRadius: 22, display: 'flex', alignItems: 'center', justifyContent: 'center',
              backdropFilter: 'blur(2px)',
            }}>
              <span style={{ fontSize: 42 }}>🔒</span>
            </div>
          )}
        </div>

        {/* BACK */}
        <div style={{
          ...face,
          background: 'linear-gradient(160deg, #fce7f3 0%, #ede9fe 100%)',
          border: '1px solid rgba(236,72,153,0.15)',
          boxShadow: '0 4px 24px rgba(236,72,153,0.12)',
          transform: 'rotateY(180deg)',
          padding: '24px 20px',
          justifyContent: 'flex-start',
          gap: 14,
        }}>
          <p style={{
            color: '#ec4899', fontWeight: 700, fontSize: 12,
            letterSpacing: 1.5, textTransform: 'uppercase', margin: 0,
          }}>
            Tipps ✨
          </p>
          {(character.tips ?? []).map((tip, i) => (
            <p key={i} style={{ fontSize: 14, color: '#374151', lineHeight: 1.6, margin: 0 }}>
              {tip}
            </p>
          ))}
          {!locked && (
            <button
              onClick={(e) => { e.stopPropagation(); onSelect(character); }}
              style={{
                marginTop: 'auto',
                padding: '13px 0',
                borderRadius: 14,
                border: 'none',
                background: 'linear-gradient(135deg, #ec4899, #8b5cf6)',
                color: 'white',
                fontWeight: 700,
                fontSize: 15,
                cursor: 'pointer',
                boxShadow: '0 4px 16px rgba(236,72,153,0.35)',
              }}
            >
              Spielen →
            </button>
          )}
          {locked && (
            <p style={{ marginTop: 'auto', color: '#9ca3af', fontSize: 12, textAlign: 'center' }}>
              Kommt bald in Phase 2
            </p>
          )}
        </div>

      </div>
    </div>
  );
}
