import { useEffect, useMemo, useRef, useState } from 'react'
import { getCompany, getChannels, getMessages, setSector, connectSocket } from './api.js'

const SPACES = [
  { key: 'internal', label: 'Interno', hint: 'Equipo de la empresa' },
  { key: 'providers', label: 'Proveedores', hint: 'Un canal privado por proveedor' },
  { key: 'clients', label: 'Clientes', hint: 'Un canal privado por cliente' },
  { key: 'dm', label: 'Directos', hint: '1 a 1 con el equipo interno' },
]

function getPreferredTheme() {
  const saved = localStorage.getItem('theme')
  if (saved === 'light' || saved === 'dark') return saved
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

function initials(name) {
  return name.slice(0, 2).toUpperCase()
}

function avatarColor(id) {
  let hash = 0
  for (let i = 0; i < id.length; i++) hash = id.charCodeAt(i) + ((hash << 5) - hash)
  const hue = Math.abs(hash) % 360
  return `hsl(${hue}, 60%, 45%)`
}

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' })
}

export default function App() {
  const [company, setCompany] = useState(null)
  const [sectors, setSectors] = useState([])
  const [users, setUsers] = useState([])
  const [currentUserId, setCurrentUserId] = useState('u-admin')
  const [theme, setTheme] = useState(getPreferredTheme)
  const [channels, setChannels] = useState({ internal: [], providers: [], clients: [], dm: [] })
  const [selectedChannelId, setSelectedChannelId] = useState(null)
  const [messages, setMessages] = useState([])
  const [draft, setDraft] = useState('')
  const socketRef = useRef(null)
  const messagesEndRef = useRef(null)

  const currentUser = useMemo(() => users.find((u) => u.id === currentUserId), [users, currentUserId])
  const usersById = useMemo(() => Object.fromEntries(users.map((u) => [u.id, u])), [users])

  const selectedChannel = useMemo(() => {
    for (const space of Object.values(channels)) {
      const found = space.find((c) => c.id === selectedChannelId)
      if (found) return found
    }
    return null
  }, [channels, selectedChannelId])

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  // Carga inicial de la empresa/usuarios (una sola vez).
  useEffect(() => {
    getCompany().then(({ company, sectors, users }) => {
      setCompany(company)
      setSectors(sectors)
      setUsers(users)
    })
  }, [])

  // Cada vez que cambia el usuario "logueado", pedimos solo lo que ese
  // usuario puede ver y abrimos un socket propio.
  useEffect(() => {
    if (!currentUserId) return
    let cancelled = false

    getChannels(currentUserId).then(({ channels }) => {
      if (cancelled) return
      setChannels(channels)
      const firstAvailable = channels.internal[0] || channels.providers[0] || channels.clients[0] || channels.dm[0]
      setSelectedChannelId(firstAvailable ? firstAvailable.id : null)
    })

    const socket = connectSocket(currentUserId)
    socketRef.current = socket
    socket.onmessage = (event) => {
      const payload = JSON.parse(event.data)
      if (payload.type === 'message') {
        setMessages((prev) => {
          if (payload.channelId !== selectedChannelIdRef.current) return prev
          return [...prev, payload.message]
        })
      }
      if (payload.type === 'sector-changed') {
        getChannels(currentUserId).then(({ channels }) => setChannels(channels))
      }
    }

    return () => {
      cancelled = true
      socket.close()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentUserId])

  // Ref espejo para poder leer el canal seleccionado dentro del handler del socket
  // sin tener que recrear la conexión cada vez que el usuario cambia de canal.
  const selectedChannelIdRef = useRef(null)
  useEffect(() => {
    selectedChannelIdRef.current = selectedChannelId
  }, [selectedChannelId])

  useEffect(() => {
    if (!selectedChannelId || !currentUserId) {
      setMessages([])
      return
    }
    getMessages(selectedChannelId, currentUserId).then(({ messages }) => setMessages(messages || []))
  }, [selectedChannelId, currentUserId])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function handleSend(e) {
    e.preventDefault()
    const text = draft.trim()
    if (!text || !selectedChannelId || !socketRef.current) return
    socketRef.current.send(JSON.stringify({ type: 'message', channelId: selectedChannelId, text }))
    setDraft('')
  }

  async function handleSectorChange(sectorId) {
    await setSector(sectorId, currentUserId)
    setCompany((c) => ({ ...c, sectorId }))
    const { channels } = await getChannels(currentUserId)
    setChannels(channels)
  }

  if (!company || !currentUser) {
    return <div className="loading">Cargando…</div>
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="brand-dot" />
          NexusChat
        </div>
        <div className="company-info">
          <span className="company-name">{company.name}</span>
          {currentUser.role === 'admin' ? (
            <select
              className="sector-select"
              value={company.sectorId}
              onChange={(e) => handleSectorChange(e.target.value)}
            >
              {sectors.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          ) : (
            <span className="sector-badge">{sectors.find((s) => s.id === company.sectorId)?.name}</span>
          )}
        </div>
        <div className="user-switcher">
          <label>Ver como</label>
          <select value={currentUserId} onChange={(e) => setCurrentUserId(e.target.value)}>
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name} — {u.title} ({u.role})
              </option>
            ))}
          </select>
        </div>
        <button
          type="button"
          className="theme-toggle"
          onClick={() => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))}
          title="Cambiar tema"
        >
          {theme === 'dark' ? '☀️' : '🌙'}
        </button>
      </header>

      <div className="body">
        <aside className="sidebar">
          {SPACES.map((space) => {
            const list = channels[space.key] || []
            return (
              <div className="space-group" key={space.key}>
                <div className="space-title">
                  {space.label}
                  <span className="space-hint">{space.hint}</span>
                </div>
                {list.length === 0 && <div className="space-empty">Sin acceso a este espacio</div>}
                {list.map((c) => (
                  <button
                    key={c.id}
                    className={`channel-item ${c.id === selectedChannelId ? 'active' : ''}`}
                    onClick={() => setSelectedChannelId(c.id)}
                  >
                    # {c.name}
                  </button>
                ))}
              </div>
            )
          })}
        </aside>

        <main className="chat">
          {selectedChannel ? (
            <>
              <div className="chat-header">
                <span className="chat-title"># {selectedChannel.name}</span>
                <span className={`chat-space-badge ${selectedChannel.space}`}>
                  {SPACES.find((s) => s.key === selectedChannel.space)?.label}
                </span>
              </div>
              <div className="messages">
                {messages.map((m) => {
                  const author = usersById[m.userId]
                  const mine = m.userId === currentUserId
                  return (
                    <div className={`message ${mine ? 'mine' : ''}`} key={m.id}>
                      <div className="avatar" style={{ background: avatarColor(m.userId) }}>
                        {author ? initials(author.name) : '?'}
                      </div>
                      <div className="message-body">
                        <div className="message-meta">
                          <span className="message-author">{author ? author.name : 'Desconocido'}</span>
                          <span className="message-time">{formatTime(m.ts)}</span>
                        </div>
                        <div className="message-text">{m.text}</div>
                      </div>
                    </div>
                  )
                })}
                <div ref={messagesEndRef} />
              </div>
              <form className="composer" onSubmit={handleSend}>
                <input
                  value={draft}
                  onChange={(e) => setDraft(e.target.value)}
                  placeholder={`Escribir en #${selectedChannel.name}`}
                />
                <button type="submit">Enviar</button>
              </form>
            </>
          ) : (
            <div className="no-channel">Este usuario no tiene canales visibles.</div>
          )}
        </main>
      </div>
    </div>
  )
}
