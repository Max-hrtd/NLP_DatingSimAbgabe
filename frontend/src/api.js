const BASE_URL = 'http://localhost:8000';

export async function getCharacters() {
  const res = await fetch(`${BASE_URL}/characters`);
  if (!res.ok) throw new Error('Charaktere konnten nicht geladen werden.');
  return res.json();
}

export async function sendMessage(sessionId, characterId, message) {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      character_id: characterId,
      message,
    }),
  });
  if (!res.ok) throw new Error('Verbindung zum Server fehlgeschlagen.');
  return res.json();
}
