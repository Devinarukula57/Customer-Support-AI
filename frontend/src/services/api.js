const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export async function sendChatMessage(message) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })

  if (!response.ok) {
    throw new Error('The support service is unavailable right now.')
  }

  return response.json()
}

export async function getStats() {
  const response = await fetch(`${API_URL}/api/stats`)
  if (!response.ok) throw new Error('Unable to load support statistics.')
  return response.json()
}
