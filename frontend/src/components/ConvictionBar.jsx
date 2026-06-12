export default function ConvictionBar({ score }) {
  const pct = Math.max(0, Math.min(100, score));
  const gradient = pct < 20
    ? 'linear-gradient(90deg, #fca5a5, #ef4444)'
    : pct > 70
    ? 'linear-gradient(90deg, #86efac, #22c55e)'
    : 'linear-gradient(90deg, #fcd34d, #f59e0b)';

  return (
    <div style={{ margin: '14px 0' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, fontSize: 13 }}>
        <span style={{ color: '#6b7280', fontWeight: 500 }}>Überzeugung</span>
        <span style={{ color: '#1f2937', fontWeight: 600 }}>{score} / 100</span>
      </div>
      <div style={{ height: 8, background: '#f3f4f6', borderRadius: 4, overflow: 'hidden' }}>
        <div style={{
          width: `${pct}%`, height: '100%',
          background: gradient, borderRadius: 4,
          transition: 'width 0.5s ease, background 0.5s ease',
        }} />
      </div>
    </div>
  );
}
