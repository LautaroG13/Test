export async function getCompany() {
  const res = await fetch('/api/company')
  return res.json()
}

export async function setSector(sectorId, userId) {
  const res = await fetch('/api/company/sector', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sectorId, userId }),
  })
  return res.json()
}

export async function getChannels(userId) {
  const res = await fetch(`/api/channels?userId=${encodeURIComponent(userId)}`)
  return res.json()
}

export async function getMessages(channelId, userId) {
  const res = await fetch(`/api/channels/${encodeURIComponent(channelId)}/messages?userId=${encodeURIComponent(userId)}`)
  return res.json()
}

export function connectSocket(userId) {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return new WebSocket(`${protocol}://${window.location.host}/ws?userId=${encodeURIComponent(userId)}`)
}
