const MOOD_COLOR = {
  happy: '#22c55e',
  begeistert: '#f59e0b',
  neutral: '#94a3b8',
  skeptisch: '#fb923c',
  genervt: '#ef4444',
};

const MOOD_LABEL = {
  happy: 'Glücklich',
  begeistert: 'Begeistert',
  neutral: 'Neutral',
  skeptisch: 'Skeptisch',
  genervt: 'Genervt',
};

export default function CharacterCard({ character, mood }) {
  const src = character.asset_paths?.[mood] ?? character.asset_paths?.neutral;
  const dot = MOOD_COLOR[mood] ?? '#94a3b8';

  return (
    <div style={{
      background: 'white',
      border: '1px solid rgba(0,0,0,0.07)',
      borderRadius: 20,
      boxShadow: '0 2px 16px rgba(0,0,0,0.07)',
      overflow: 'hidden',
    }}>
      <img
        src={src}
        alt={`${character.name} — ${mood}`}
        style={{
          width: '100%',
          height: 270,
          objectFit: 'contain',
          objectPosition: 'center',
          display: 'block',
          background: '#f0eaf3',
        }}
        onError={e => { e.target.style.visibility = 'hidden'; }}
      />
      <div style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '14px 20px',
      }}>
        <div>
          <h2 style={{ margin: 0, color: '#1f2937', fontSize: 18, fontWeight: 700 }}>
            {character.name}, {character.age}
          </h2>
          {character.teaser && (
            <p style={{ margin: '3px 0 0', fontSize: 12, color: '#9ca3af', lineHeight: 1.4 }}>
              {character.teaser}
            </p>
          )}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
          <div style={{
            width: 10, height: 10, borderRadius: 5,
            background: dot, boxShadow: `0 0 8px ${dot}88`,
          }} />
          <span style={{ fontSize: 13, color: '#6b7280', fontWeight: 500 }}>
            {MOOD_LABEL[mood] ?? mood}
          </span>
        </div>
      </div>
    </div>
  );
}
