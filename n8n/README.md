# Xtickers - Pipeline de contenido para Instagram

Workflow de n8n que automatiza: gancho (hook) + descripción (caption) + prompt de imagen con Gemini, genera la imagen del producto en contexto con **Gemini 2.5 Flash Image ("Nano Banana")**, la sube a un hosting público y publica el post directamente en Instagram (@xtick.ers) vía la Instagram Content Publishing API.

Archivo: `xtickers-ig-content-pipeline.json` — importalo en n8n con **Import from File** (o pegando el JSON en **Import from URL/Clipboard**).

## Qué necesitás antes de correrlo

1. **n8n** corriendo (cloud o self-hosted) — ya lo tenés.
2. **Gemini API key** (Google AI Studio) — ya la tenés.
3. **Cuenta de Cloudinary gratis** (cloudinary.com). Instagram exige que la imagen esté en una URL pública antes de poder publicarla, así que el workflow sube la imagen generada ahí primero.
   - Creá una cuenta free.
   - Andá a Settings → Upload → Upload presets → creá uno en modo **Unsigned** (para poder subir sin firmar la request desde n8n).
   - Anotá tu `Cloud name` y el nombre del preset.
4. **Token de acceso de Meta de larga duración** con permiso `instagram_content_publish` (ver guía abajo — es el mismo que armamos en el chat).

## Configurar el workflow

Abrí el nodo **Config** (el segundo nodo) y completá:

| Campo | Qué poner |
|---|---|
| `ACCESS_TOKEN` | El token de sistema de Meta (con `instagram_content_publish`) |
| `CLOUDINARY_CLOUD_NAME` | Tu cloud name de Cloudinary |
| `CLOUDINARY_UPLOAD_PRESET` | El preset unsigned que creaste |
| `GEMINI_API_KEY` | Tu API key de Gemini |

`IG_USER_ID` ya viene con el ID de @xtick.ers (`17841409219894104`) — no hace falta tocarlo salvo que cambie la cuenta.

> Nota de seguridad: guardar la API key y el token pegados en un nodo Set funciona para arrancar rápido, pero no es lo ideal para producción — en algún momento conviene moverlos a **Credentials** de n8n (tipo "Header Auth" / variables de entorno) para que no queden a la vista de cualquiera con acceso al workflow.

## Cómo correrlo

1. Abrí el nodo **Producto** y completá los datos del producto que querés publicar (nombre, precio, tema, y opcionalmente `reference_image_url` con una foto real del producto para que Nano Banana la use como base).
2. Ejecutá el workflow manualmente ("Execute Workflow").
3. Revisá el resultado del nodo **IG Obtener Permalink** al final — ahí te da el link del post ya publicado.

Si no tenés una foto de referencia, dejá `reference_image_url` vacío y **desactivá** el nodo "Descargar Imagen Referencia" (clic derecho → Deactivate) para que Gemini genere la imagen solo a partir del prompt de texto (texto-a-imagen puro, sin foto base).

## Sacar el token de acceso de Meta (System User, no expira)

1. business.facebook.com → negocio **Xtick.ers** → Configuración del negocio → Usuarios → Usuarios del sistema.
2. Creá un usuario del sistema (rol Admin).
3. Asignale acceso a la página "Infinito Servicios Gráficos - Xtick.ers" y a la cuenta de IG @xtick.ers.
4. Generá un token nuevo para ese usuario del sistema, eligiendo tu app de Meta, con los permisos: `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`, `pages_show_list`, `business_management`.
5. Ese token de usuario del sistema no expira (a diferencia de un token de usuario normal).

## Publicar como carrusel

Esta versión del workflow publica **una sola imagen**. Para carrusel, el cambio en la API de Instagram es:

1. Generar N imágenes (loop del nodo "Gemini Imagen Nano Banana" + "Subir a Cloudinary" por cada variante de `image_prompt`, usando **Split Out** sobre un array de prompts en vez de un solo `image_prompt`).
2. Crear un contenedor por imagen con `is_carousel_item=true` en vez de publicarlo:
   `POST /{ig-user-id}/media?image_url=...&is_carousel_item=true&access_token=...`
3. Juntar todos los `id` de esos contenedores (nodo **Aggregate**) y crear el contenedor padre:
   `POST /{ig-user-id}/media?media_type=CAROUSEL&children=id1,id2,id3&caption=...&access_token=...`
4. Publicar ese contenedor padre igual que en el flujo actual (`/media_publish`).

Si querés, en el próximo paso armamos esa variante como un segundo workflow (`xtickers-ig-carousel-pipeline.json`).

## Notas

- Modelo de texto: `gemini-2.5-flash`. Modelo de imagen: `gemini-2.5-flash-image` (Nano Banana). Se pueden ajustar en el nodo Config si Google cambia los nombres de modelo.
- El prompt del hook/caption ya usa la voz de marca de Xtickers (tono divertido/irónico, rioplatense, sin lenguaje corporativo) — está embebido en el nodo "Construir Prompt Texto"; si la marca cambia de tono, se edita ahí.
- Los nodos HTTP Request fueron armados a mano para esta versión de n8n; si algún parámetro no coincide exactamente con tu versión (los nombres de campos de multipart/JSON cambian entre versiones de n8n), es cuestión de reabrir ese nodo puntual en la UI y reconfirmar el tipo de body — la lógica general del flujo no cambia.
