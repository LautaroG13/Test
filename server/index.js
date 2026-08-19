import express from 'express'
import cors from 'cors'
import { createServer } from 'node:http'
import { WebSocketServer } from 'ws'
import { randomUUID } from 'node:crypto'
import { SECTORS, PROVIDER_ORGS, CLIENT_ORGS, USERS, COMPANY, MESSAGES } from './data.js'

const PORT = process.env.PORT || 4000

function getSector() {
  return SECTORS.find((s) => s.id === COMPANY.sectorId)
}

// Los canales de "internal" dependen del sector elegido por la empresa.
// Los de "providers"/"clients" son un canal 1:1 por organización externa,
// y no cambian con el sector: la separación por audiencia es el núcleo
// genérico de la plataforma; el sector solo modela cómo se organiza puertas adentro.
function buildChannels() {
  const sector = getSector()
  return {
    internal: sector.internal.map((c) => ({
      id: `internal:${c.key}`,
      space: 'internal',
      name: c.name,
    })),
    providers: PROVIDER_ORGS.map((o) => ({
      id: `providers:${o.id}`,
      space: 'providers',
      name: o.name,
      orgId: o.id,
    })),
    clients: CLIENT_ORGS.map((o) => ({
      id: `clients:${o.id}`,
      space: 'clients',
      name: o.name,
      orgId: o.id,
    })),
  }
}

function findUser(userId) {
  return USERS.find((u) => u.id === userId)
}

const isInternal = (user) => user && (user.role === 'admin' || user.role === 'employee')

// Los chats 1:1 son, por ahora, solo entre gente interna (admin/empleados).
// Un proveedor o cliente ya tiene su línea directa con la empresa en su
// canal de espacio (providers/clients); sumarle DMs libres con cualquier
// interno es una decisión de producto aparte (a quién le puede escribir),
// así que lo dejamos afuera del prototipo hasta definirlo.
function dmChannelId(userIdA, userIdB) {
  return `dm:${[userIdA, userIdB].sort().join(':')}`
}

function findChannel(channelId) {
  if (channelId.startsWith('dm:')) {
    const parts = channelId.slice(3).split(':')
    if (parts.length !== 2) return null
    const [a, b] = parts
    const userA = findUser(a)
    const userB = findUser(b)
    if (!isInternal(userA) || !isInternal(userB)) return null
    return { id: channelId, space: 'dm', participantIds: [a, b] }
  }
  const all = buildChannels()
  return [...all.internal, ...all.providers, ...all.clients].find((c) => c.id === channelId)
}

function canAccess(user, channel) {
  if (!user) return false
  if (channel.space === 'dm') return channel.participantIds.includes(user.id)
  if (user.role === 'admin' || user.role === 'employee') return true
  if (user.role === 'provider') return channel.space === 'providers' && channel.orgId === user.orgId
  if (user.role === 'client') return channel.space === 'clients' && channel.orgId === user.orgId
  return false
}

function dmChannelsFor(user) {
  if (!isInternal(user)) return []
  return USERS.filter((u) => u.id !== user.id && isInternal(u)).map((u) => ({
    id: dmChannelId(user.id, u.id),
    space: 'dm',
    name: `${u.name} — ${u.title}`,
    participantIds: [user.id, u.id],
  }))
}

function visibleChannelsFor(user) {
  const all = buildChannels()
  return {
    internal: all.internal.filter((c) => canAccess(user, c)),
    providers: all.providers.filter((c) => canAccess(user, c)),
    clients: all.clients.filter((c) => canAccess(user, c)),
    dm: dmChannelsFor(user),
  }
}

const app = express()
app.use(cors())
app.use(express.json())

app.get('/api/company', (req, res) => {
  res.json({
    company: COMPANY,
    sectors: SECTORS.map((s) => ({ id: s.id, name: s.name })),
    users: USERS,
  })
})

app.post('/api/company/sector', (req, res) => {
  const { sectorId, userId } = req.body
  const user = findUser(userId)
  if (!user || user.role !== 'admin') {
    return res.status(403).json({ error: 'Solo un admin puede cambiar el sector.' })
  }
  const sector = SECTORS.find((s) => s.id === sectorId)
  if (!sector) return res.status(400).json({ error: 'Sector inválido.' })
  COMPANY.sectorId = sectorId
  broadcastAll({ type: 'sector-changed', sectorId })
  res.json({ company: COMPANY })
})

app.get('/api/channels', (req, res) => {
  const user = findUser(req.query.userId)
  if (!user) return res.status(401).json({ error: 'Usuario inválido.' })
  res.json({ channels: visibleChannelsFor(user) })
})

app.get('/api/channels/:id/messages', (req, res) => {
  const user = findUser(req.query.userId)
  const channel = findChannel(req.params.id)
  if (!user || !channel) return res.status(404).json({ error: 'No encontrado.' })
  if (!canAccess(user, channel)) return res.status(403).json({ error: 'Sin acceso a este canal.' })
  res.json({ messages: MESSAGES.get(channel.id) || [] })
})

const server = createServer(app)
const wss = new WebSocketServer({ server, path: '/ws' })

// socket -> { userId }
const sockets = new Map()

wss.on('connection', (socket, req) => {
  const url = new URL(req.url, 'http://localhost')
  const userId = url.searchParams.get('userId')
  const user = findUser(userId)
  if (!user) {
    socket.close(4001, 'Usuario inválido')
    return
  }
  sockets.set(socket, { userId })

  socket.on('message', (raw) => {
    let payload
    try {
      payload = JSON.parse(raw.toString())
    } catch {
      return
    }
    if (payload.type !== 'message') return
    const channel = findChannel(payload.channelId)
    if (!channel || !canAccess(user, channel)) return
    const text = String(payload.text || '').trim().slice(0, 2000)
    if (!text) return

    const message = { id: randomUUID(), userId: user.id, text, ts: Date.now() }
    if (!MESSAGES.has(channel.id)) MESSAGES.set(channel.id, [])
    MESSAGES.get(channel.id).push(message)

    broadcastToChannel(channel, { type: 'message', channelId: channel.id, message })
  })

  socket.on('close', () => sockets.delete(socket))
})

function broadcastToChannel(channel, payload) {
  const data = JSON.stringify(payload)
  for (const [socket, meta] of sockets) {
    const user = findUser(meta.userId)
    if (canAccess(user, channel) && socket.readyState === socket.OPEN) {
      socket.send(data)
    }
  }
}

function broadcastAll(payload) {
  const data = JSON.stringify(payload)
  for (const [socket] of sockets) {
    if (socket.readyState === socket.OPEN) socket.send(data)
  }
}

server.listen(PORT, () => {
  console.log(`Server listening on http://localhost:${PORT}`)
})
