# NexusChat — prototipo de chat B2B multisector

Prototipo funcional (no una demo estática) de un chat empresarial pensado
para conectar **empleados internos, proveedores y clientes** en una misma
plataforma, con separación de acceso por audiencia y una capa de
"plantillas de sector" que solo ajusta cómo se organiza el espacio interno.

## Idea central

- **3 espacios fijos, iguales para cualquier empresa:**
  - `Interno`: canales de equipo, visibles solo para admins/empleados.
  - `Proveedores`: un canal privado por proveedor (1:1 empresa↔proveedor).
  - `Clientes`: un canal privado por cliente (1:1 empresa↔cliente).
- **Control de acceso real:** un usuario "proveedor" o "cliente" solo ve
  su propio canal, nunca el de otro proveedor/cliente ni los canales
  internos. Empleados y admins ven todo.
- **Sector configurable:** al elegir el sector de la empresa (Retail,
  Logística, Salud, Construcción, ...) se precargan los canales internos
  típicos de ese rubro (ej. Logística → Flota, Despachos). Proveedores y
  Clientes no cambian: son el núcleo genérico de la plataforma.
- **Chats 1 a 1 ("Directos"):** además de los canales grupales, cualquier
  admin/empleado puede tener una conversación privada con otro miembro del
  equipo interno. (Los DMs con proveedores/clientes quedan fuera del
  prototipo a propósito: requieren definir antes a qué empleado le puede
  escribir cada contacto externo.)
- **Modo oscuro/claro**, con preferencia guardada en el navegador.
- **Mensajería en tiempo real** vía WebSocket.

Este prototipo usa datos en memoria (sin base de datos ni login real) para
poder probar el concepto rápido: hay un selector "Ver como" que simula
iniciar sesión con distintos usuarios (admin, empleados, proveedores,
clientes) y así ver cómo cambia la vista según el rol.

## Estructura

```
server/   API REST + WebSocket (Express + ws), datos en memoria
client/   Frontend (React + Vite)
```

## Cómo correrlo

Requiere Node.js 18+.

```bash
npm install
npm run dev
```

Esto levanta el backend en `http://localhost:4000` y el frontend en
`http://localhost:5173` (con proxy de `/api` y `/ws` hacia el backend).

Abrí `http://localhost:5173` y probá:

1. Con el usuario por defecto (Valentina, admin) vas a ver los 3 espacios
   completos. Cambiá el sector desde el selector de arriba y mirá cómo
   cambian los canales de "Interno".
2. Cambiá "Ver como" a un proveedor (ej. Carlos) o un cliente (ej. Diego):
   vas a ver que solo aparece su propio canal privado, y los otros
   espacios quedan marcados como "Sin acceso a este espacio".
3. Mandá un mensaje: llega en tiempo real por WebSocket y queda guardado
   en el canal.

## Qué no incluye (a propósito)

Es un prototipo para validar el modelo, no un producto. Falta lo que
haría falta para producción: autenticación real, persistencia en base de
datos, multi-tenant real (varias empresas), notificaciones, archivos
adjuntos, roles más granulares, y las integraciones específicas por
sector (ERP, tickets, tracking de pedidos, etc.).
