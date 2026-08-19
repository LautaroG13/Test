// Datos de demo en memoria. En un producto real esto viviría en una base de datos
// multi-tenant (una fila de "company" por cliente de la plataforma).

export const SECTORS = [
  {
    id: 'retail',
    name: 'Retail',
    internal: [
      { key: 'general', name: 'General' },
      { key: 'tienda', name: 'Tienda' },
      { key: 'inventario', name: 'Inventario' },
      { key: 'marketing', name: 'Marketing' },
    ],
  },
  {
    id: 'logistica',
    name: 'Logística y Transporte',
    internal: [
      { key: 'general', name: 'General' },
      { key: 'operaciones', name: 'Operaciones' },
      { key: 'flota', name: 'Flota' },
      { key: 'despachos', name: 'Despachos' },
    ],
  },
  {
    id: 'salud',
    name: 'Salud',
    internal: [
      { key: 'general', name: 'General' },
      { key: 'administracion', name: 'Administración' },
      { key: 'turnos', name: 'Turnos' },
      { key: 'farmacia', name: 'Farmacia' },
    ],
  },
  {
    id: 'construccion',
    name: 'Construcción',
    internal: [
      { key: 'general', name: 'General' },
      { key: 'obras', name: 'Obras' },
      { key: 'compras', name: 'Compras' },
      { key: 'seguridad', name: 'Seguridad e higiene' },
    ],
  },
]

export const PROVIDER_ORGS = [
  { id: 'prov-sur', name: 'Proveedor Sur SRL' },
  { id: 'prov-norte', name: 'Insumos Norte SA' },
]

export const CLIENT_ORGS = [
  { id: 'cli-acme', name: 'Comercial Acme' },
  { id: 'cli-beta', name: 'Beta Distribuciones' },
]

export const USERS = [
  { id: 'u-admin', name: 'Valentina', title: 'Admin', role: 'admin' },
  { id: 'u-emp1', name: 'Martín', title: 'Ventas', role: 'employee' },
  { id: 'u-emp2', name: 'Sofía', title: 'Compras', role: 'employee' },
  { id: 'u-prov1', name: 'Carlos', title: 'Proveedor Sur SRL', role: 'provider', orgId: 'prov-sur' },
  { id: 'u-prov2', name: 'Lucía', title: 'Insumos Norte SA', role: 'provider', orgId: 'prov-norte' },
  { id: 'u-cli1', name: 'Diego', title: 'Comercial Acme', role: 'client', orgId: 'cli-acme' },
  { id: 'u-cli2', name: 'Romina', title: 'Beta Distribuciones', role: 'client', orgId: 'cli-beta' },
]

export const COMPANY = {
  name: 'Acme Corp',
  sectorId: 'retail',
}

const now = Date.now()
function ts(minutesAgo) {
  return now - minutesAgo * 60 * 1000
}

// messages: Map<channelId, Array<{id, userId, text, ts}>>
export const MESSAGES = new Map([
  [
    'internal:general',
    [
      { id: 'm1', userId: 'u-admin', text: 'Bienvenidos al canal general 👋', ts: ts(120) },
      { id: 'm2', userId: 'u-emp1', text: 'Listo, ya cargué los pedidos de hoy.', ts: ts(90) },
    ],
  ],
  [
    'providers:prov-sur',
    [
      { id: 'm3', userId: 'u-prov1', text: 'Hola! Les confirmo el envío para mañana a las 9am.', ts: ts(60) },
      { id: 'm4', userId: 'u-emp2', text: 'Perfecto, gracias Carlos. Quedamos atentos.', ts: ts(55) },
    ],
  ],
  [
    'clients:cli-acme',
    [
      { id: 'm5', userId: 'u-cli1', text: 'Hola, ¿cómo va el estado de mi pedido #1042?', ts: ts(30) },
      { id: 'm6', userId: 'u-emp1', text: 'Hola Diego! Sale hoy, te paso el tracking en un rato.', ts: ts(28) },
    ],
  ],
])
