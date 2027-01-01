# PLAN — Álbumes: volver al listado desde el detalle

> Estado: **completado**. Tarea 1 completada el 01/01/2027.
> Fecha: 01/01/2027.

- **Objetivo:** sustituir las migas de pan del detalle del álbum por un enlace claro para volver al
  listado de álbumes.
- **Alcance:** frontend (`retro-app`). Plantilla, estilos y prueba del detalle; sin backend ni
  dependencias.
- **Criterio de aceptación:** la barra superior del detalle muestra el enlace «← Volver a Álbumes»
  apuntando a `/albums`; los botones «Editar álbum» y «Gestionar juegos» siguen igual; tests y build
  en verde.
- **Origen:** petición directa del humano del 01/01/2027.
- **Rama de trabajo:** `feat/T06-animaciones-albumes` (misma rama, por indicación del humano;
  PR #10).
- **Riesgos:** que el nuevo enlace descoloque la barra en móvil; se mantiene el `flex-wrap` actual.

## Decisiones

1. **Sustituir el breadcrumb:** se quita «Álbumes › [nombre]»; el nombre del álbum ya está en la
   cabecera.
2. **Enlace semántico:** `<a routerLink="/albums">` con texto visible; la flecha decorativa queda
   oculta a lectores de pantalla.
3. **Acciones intactas:** «Editar álbum» y «Gestionar juegos» se mantienen a la derecha.
4. **Tests:** se añade una comprobación del enlace en `detail.component.spec.ts`.

## Tareas

- [x] **1. Sustituir las migas por «Volver a Álbumes»** — barra superior del detalle. · repo: `retro-app`
  ✅ Completada el 01/01/2027 — doc: `retro-app/docs/history/2027-01-01-albumes-volver-listado.md`

---

# Listado anterior — Álbumes: animaciones de entrada

> Estado: **completado**. Tarea 1 completada el 01/01/2027.
> Fecha: 01/01/2027.

- **Objetivo:** que el listado de álbumes, la cabecera y los juegos de cada álbum aparezcan con una
  animación de entrada en cascada, en lugar de aparecer de golpe.
- **Alcance:** frontend (`retro-app`). Estilos SCSS y bindings de índice/retardo en la plantilla
  del detalle para la cascada; sin backend, TS nuevo ni dependencias.
- **Criterio de aceptación:** las tarjetas del listado y del detalle, la caja superior y la barra
  de filtros entran con la animación `fadeInUp` reutilizada del tema, con retardos en cascada y sin
  romper hover ni layout; se comportan como el resto de la app (que no consulta
  `prefers-reduced-motion`); tests y build en verde.
- **Origen:** petición directa del humano del 01/01/2027.
- **Rama de trabajo:** `feat/T06-animaciones-albumes` (PR #10).
- **Riesgos:** que la animación oculte contenido si se rompe el CSS o impida el hover al terminar;
  se usa `animation-fill-mode: backwards`. Las animaciones siguen el patrón actual de la app y no se
  desactivan con `prefers-reduced-motion`.

## Decisiones

1. **Reutilizar `fadeInUp`:** ya existe en `styles.scss` y es la animación que usan las páginas de
   categoría; se aplica con `animation-fill-mode: backwards` para no bloquear los `transform` de
   hover al terminar.
2. **Cascada con CSS:** las tarjetas del listado usan retardos por `:nth-child`; en el detalle, la
   cabecera, la barra y las fichas comparten la clase `.enter`, y los retardos van inline para no
   superar el presupuesto de 6 kB del SCSS del componente.
3. **Skeleton:** no se anima; solo el contenido real.
4. **Consistencia:** las animaciones nuevas no se condicionan a `prefers-reduced-motion`, igual que
   el resto de animaciones de la app; el humano lo pidió así tras comprobar ese comportamiento.
5. **Filtros:** las fichas que entren al cambiar de filtro también se animan.
6. **Tests:** se añade una comprobación del índice de cascada en el spec del detalle; el resto del
   cambio es CSS y se verifica con la suite completa y el build.

## Tareas

- [x] **1. Añadir animaciones de entrada en Álbumes** — tarjetas del listado, caja superior, barra
  de filtros y fichas de juego. · repo: `retro-app`
  ✅ Completada el 01/01/2027 — doc: `retro-app/docs/history/2027-01-01-albumes-animaciones.md`

---

# Listado anterior — Álbumes: borrar desde el listado y volver al álbum de origen

> Estado: **completado**. Tareas 1 y 2 completadas el 31/12/2026.
> Fecha: 31/12/2026.

- **Objetivo:** eliminar un álbum desde el listado de la pestaña Álbumes y devolver al álbum de
  origen cuando se abra un juego desde él.
- **Alcance:** frontend (`retro-app`). Sin cambios de backend, API, modelo ni migraciones.
- **Criterio de aceptación:** cada tarjeta del listado permite eliminar su álbum con confirmación,
  desaparece de la lista al terminar y muestra un error si falla; el detalle del juego vuelve al
  álbum cuando se entró desde él y a `/games` en el resto de casos; tests y build en verde.
- **Origen:** petición directa del humano del 31/12/2026.
- **Ramas de trabajo:** `feat/T03-borrar-album-listado` (tarea 1, PR #8) y
  `feat/T04-volver-al-album` (tarea 2, PR #9).

## Decisiones

1. **Solo frontend:** se reutiliza `DELETE /api/albums/{id}/`; no se toca el backend ni el
   contrato.
2. **Confirmación:** eliminar un álbum avisa de que se borran también sus juegos y portadas. Los
   juegos del inventario no se tocan.
3. **Origen:** el enlace del álbum al juego pasará el id del álbum; el botón del detalle decidirá
   entre volver al álbum o a `/games`.
4. **Texto:** cuando el juego se abra desde un álbum, el botón dirá «← Volver al álbum»; si no,
   seguirá diciendo «← Volver a juegos».
5. **Edición:** no se conserva el origen al pasar por el formulario de edición del juego; queda
   fuera de este listado.

## Tareas

- [x] **1. Eliminar álbum desde el listado de Álbumes** — botón con confirmación, estado de
  borrado, error y tests. · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-borrar-y-volver.md`
- [x] **2. Volver al álbum de origen desde el detalle del juego** — conservar el origen en la
  navegación y decidir el destino del botón «Volver». · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-borrar-y-volver.md`

---

# Listado anterior — Álbumes: de «cromo» a «juego»

> Estado: **completado**. Tareas 1 y 2 completadas el 31/12/2026.
> Fecha: 31/12/2026.

- **Objetivo:** que la interfaz de la app llame **juego(s)** a las fichas de un álbum en lugar de
  «cromo(s)», con singular y plural correctos.
- **Alcance:** ambos repos. Frontend: todos los textos visibles (lista, detalle, gestión,
  formularios, avisos y etiquetas accesibles). Backend: solo el mensaje de validación de título
  repetido que se ve en el formulario. Sin cambios de modelo, migraciones, rutas ni contrato de
  campos.
- **Criterio de aceptación:** no queda ninguna mención visible a «cromo»/«cromos» en la app; se usa
  «juego»/«juegos» con concordancia; el mensaje del backend dice «juego»; tests actualizados y
  suites/build en verde. Las rutas `/albums/:id/cromos`, el modelo `AlbumGame`, la API
  `/api/album-games/`, el admin y los mensajes de importación no cambian.
- **Origen:** petición directa del humano del 31/12/2026: «en las partes donde pone cromos que no
  ponga eso que ponga juego o juegos si es en plural».
- **Rama:** la que use el humano; propuesta: `feat/albumes`. El agente no ejecuta Git.

## Decisiones

1. **Solo lo visible:** se cambian los textos de la interfaz (incluidas etiquetas `aria`, títulos de
   botones, mensajes de carga/vacío/error, confirmaciones y tooltips) y el mensaje de validación
   del backend que aparece en el formulario. No se renombran archivos, rutas, modelos ni campos de
   la API.
2. **Gramática:** «cromo» → «juego», «cromos» → «juegos»; se reescriben las frases que quedarían
   raras con una sustitución literal, como «Cada juego es un cromo».
3. **Tests:** se actualizan las expectativas existentes; no hay lógica nueva que requiera tests
   nuevos.
4. **Documentación:** al cerrar se añade en `AGENTS.md` una nota de terminología visible y se
   escriben los historiales de este nuevo listado.

## Tareas

- [x] **1. Textos visibles de «cromo» a «juego»** — frontend (listado, detalle, gestión y
  formularios) y mensaje de validación del backend; actualizar tests. · repo: `ambos`
  ✅ Completada el 31/12/2026 — docs: `retro-api/docs/history/2026-12-31-albumes-terminologia.md` y
  `retro-app/docs/history/2026-12-31-albumes-terminologia.md`
- [x] **2. Cierre** — documentación, nota en `AGENTS.md`, suites completas y build. · repo: `ambos`
  ✅ Completada el 31/12/2026 — docs: `retro-api/docs/history/2026-12-31-albumes-terminologia.md` y
  `retro-app/docs/history/2026-12-31-albumes-terminologia.md`

## Detalle de las tareas

### 1. Textos visibles de «cromo» a «juego»

Cambiar en el frontend todas las cadenas visibles que dicen «cromo»/«cromos» por «juego»/«juegos»,
adaptando la concordancia. Incluye la lista de álbumes, el detalle, la gestión, los formularios de
álbum y de juego, los mensajes de carga/vacío/error, las confirmaciones, los `aria-label` y el
texto introductorio de la lista. Cambiar el mensaje de validación del backend a «Ya hay un juego con
ese título en este álbum.» y actualizar los tests que comprueban esos textos. Las rutas, el modelo y
la API no se tocan.

### 2. Cierre

Verificar las suites completas y el build, revisar que no queden textos visibles «cromo» en la app,
añadir la nota de terminología en `AGENTS.md` y actualizar el plan y los historiales.

## Archivos previstos (aviso)

- **Frontend:** `list/list.component.html`, `detail/detail.component.ts`,
  `detail/detail.component.html`, `manage/manage.component.ts`, `manage/manage.component.html`,
  `form/album-form.component.ts`, `form/album-form.component.html`,
  `form/album-game-form.component.ts`, `form/album-game-form.component.html` y sus `.spec.ts`.
- **Backend:** `inventory/api/serializers/album_game.py` (mensaje de validación) y tests que lo
  cubran.
- **Documentación:** este plan, los historiales nuevos y una nota en las tres copias de
  `AGENTS.md` al cerrar.

---

# Listado anterior — Álbumes de sagas

> Estado: **completado**. Tareas 1-9 completadas el 31/12/2026.
> Fecha: 31/12/2026.
> Diseño de referencia: `mockups/album-gta/` (boceto aprobado el 31/12/2026).

- **Objetivo:** añadir la sección **Álbumes**. Cada álbum es una saga y dentro se muestran sus
  juegos como cromos. Cada cromo muestra **solo la portada**, en un marco **cuadrado**: a color si
  el juego está en el inventario y en blanco y negro si falta. La cabecera del álbum resume el
  progreso (porcentaje y cuántos faltan).
- **Alcance:** ambos repos (`retro-api` y `retro-app`). Incluye la importación de las 14 portadas
  reales de Grand Theft Auto desde `D:\Users\MSI-PC\Download\portadas_gta`.
- **Criterio de aceptación global:** la sección **Álbumes** aparece en el menú; `/albums` lista los
  álbumes con su progreso y una vista previa de portadas; `/albums/:id` muestra la cuadrícula de
  cromos cuadrados, sin nombres ni etiquetas, con color/blanco y negro y los filtros **Todos / En
  colección / Me faltan**; la API está protegida; los estados de carga, vacío y error están
  resueltos; los tests nuevos están en verde; el álbum de GTA queda con **7 de 14** cromos
  conseguidos usando las portadas reales.
- **Rama propuesta:** `feat/albumes`. El agente no ejecuta comandos de Git: la rama la crea y la
  mantiene el humano.

## Decisiones acordadas

1. **Un álbum = una saga.** La sección **Álbumes** es la entrada del menú y la pantalla de lista;
   no hay un nivel intermedio distinto. Coincide con el boceto aprobado.
2. **El estado «en colección» se calcula automáticamente por título.** Un cromo está conseguido si
   en el inventario (`Game`) hay algún juego cuyo nombre normalizado (minúsculas, sin tildes, sin
   signos de puntuación y con espacios simples) coincide con el título del cromo. No hay que
   enlazar cada cromo a mano. Los títulos del manifiesto de GTA se pondrán con el mismo nombre que
   usa el inventario (por ejemplo, `Grand Theft Auto: Vice City`) para que la coincidencia
   funcione.
3. **Una portada por cromo.** `AlbumGame.cover` será una única `ImageField`; al guardarla se
   convierte a **WebP** (calidad 80). No se reutiliza `ItemImage`, que es para las fotos de
   consolas, juegos y accesorios. Se guardará además un **color de acento** extraído de la portada
   para el borde/brillo de los cromos en colección, como en el boceto.
4. **Modelos en `inventory`:** `Album` y `AlbumGame` (no heredan de `ItemBase` porque no son
   artículos del inventario). Migración nueva, nunca se edita una ya aplicada. `Album` solo tendrá
   nombre; `AlbumGame` tendrá título, año opcional, portada y color de acento.
5. **API plana y paginación en cliente** (como el resto de la app): `/api/albums/` y
   `/api/album-games/`. La lista de álbumes devolverá `total_games`, `owned_games` y hasta 4
   `preview_games` (id, título, portada, estado y color de acento). Los cromos se filtran con
   `?album=<id>`. Permisos `IsAuthenticated` en todo; sin paginación de servidor.
6. **Gestión:** backend CRUD y admin desde la primera tarea; los formularios de la app (crear/editar
   álbum y cromo, subir portada, borrar) se añaden en la tarea 6. Las pantallas de lista y detalle
   se pueden ver con datos cargados desde el admin o desde la importación antes de tener los
   formularios.
7. **Importación de las portadas de GTA:** comando de gestión con manifiesto JSON. Se ejecutará
   contra la base de datos de **desarrollo** en la tarea 3, con tu OK. Los originales de
   `portadas_gta` no se tocan.
8. **Diseño:** replicar el boceto aprobado: cabecera con progreso/porcentaje, pestañas **Todos /
   En colección / Me faltan**, cromos cuadrados solo con la portada, color/blanco y negro, color de
   acento por portada. No se incluye la nota de «Boceto visual» del HTML.
9. **Documentación:** cada tarea se documenta en `docs/history/` solo cuando la confirmes. El
   contrato de `AGENTS.md` §5.2 se actualiza al cerrar la tarea que lo cambie (ya se hizo tras la
   tarea 2) y al final se verifica que las tres copias tienen el mismo hash. El listado anterior
   que aparece debajo de este plan no se toca.

## Tareas

- [x] **1. Backend — modelos, migración y admin** — `Album` y `AlbumGame`, portada WebP, color de
  acento, migración nueva, admin y tests. · repo: `retro-api`
  ✅ Completada el 31/12/2026 — doc: `retro-api/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **2. Backend — API de álbumes y cromos** — serializers, viewsets, router, `owned` por título
  normalizado, resumen de álbumes, subida de portada, permisos, N+1 y tests. · repo: `retro-api`
  ✅ Completada el 31/12/2026 — doc: `retro-api/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **3. Backend — importación de las 14 portadas de GTA** — comando de gestión + manifiesto,
  tests y carga en la BD de desarrollo. · repo: `retro-api`
  ✅ Completada el 31/12/2026 — doc: `retro-api/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **4. Frontend — base, navegación y lista de álbumes** — interfaces, servicio de lista, rutas, enlace
  **Álbumes** en el menú, lista con portadas y progreso, estados y tests. · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **5. Frontend — detalle del álbum** — cabecera con porcentaje, pestañas, cuadrícula de cromos
  cuadrados solo con portada, color/BN y tests. · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **6. Frontend — gestión de álbumes y cromos** — formulario de álbum, gestión de cromos, subida
  de portada, borrado y tests. · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **7. Backend — enlace de cromos y total gastado** — `game_id` en cromos, `total_spent` en
  álbumes, tests y actualización del contrato. · repo: `retro-api`
  ✅ Completada el 31/12/2026 — doc: `retro-api/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **8. Frontend — cromos enlazados y total gastado** — enlaces a la ficha del juego y total
  gastado en la cabecera; el anillo de la derecha no se toca. · repo: `retro-app`
  ✅ Completada el 31/12/2026 — doc: `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`
- [x] **9. Cierre — documentación y verificación completa** — revisar `AGENTS.md` (ya actualizado
  en §2 y §5.2), historiales confirmados, plan actualizado, suites completas y comprobación
  manual. · repo: `ambos`
  ✅ Completada el 31/12/2026 — docs: `retro-api/docs/history/2026-12-31-albumes-de-sagas.md` y
  `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`

## Detalle de las tareas

### 1. Backend — modelos, migración y admin

Crear `Album` y `AlbumGame` en `inventory/models/` (un modelo por archivo), la migración nueva, el
admin con inline y la conversión a WebP/color de acento. La conversión de imágenes se compartirá
con `ItemImage` mediante un helper para no duplicar la lógica. Tests de modelo, imagen, borrado y
admin.

### 2. Backend — API de álbumes y cromos

Serializers y viewsets para `/api/albums/` y `/api/album-games/`; en la respuesta del álbum,
`total_games`, `owned_games` y `preview_games`; el estado `owned` se calcula con el título
normalizado y se evita el N+1; la portada se sube por multipart en el cromo. Tests de contrato,
permisos, validaciones, N+1 y subida/borrado de portada.

### 3. Backend — importación de las 14 portadas de GTA

Comando de gestión que lee una carpeta y un manifiesto JSON (archivo → título → año), crea el
álbum y los cromos, reutiliza la conversión a WebP y es idempotente. Tests del comando. Después se
ejecuta contra la BD de desarrollo y se comprueba el resultado 7/14.

### 4. Frontend — base, navegación y lista de álbumes

Interfaces y barrel, `AlbumService.getList()`, rutas lazy, enlace **Álbumes** en la barra superior
con color propio (como las otras categorías), pantalla `/albums` con tarjetas de álbum (portada en
mosaico, contador y barra de progreso) y estados de carga/vacío/error. Tests del servicio y del
componente.

### 5. Frontend — detalle del álbum

Ruta `/albums/:id`: `AlbumService.getById()` y `AlbumGameService` con filtro `?album=<id>`;
cabecera con nombre, rango de años, barra y anillo de porcentaje; pestañas de filtro; cuadrícula de
cromos cuadrados solo con la portada, a color o en blanco y negro; estado de error con reintento.
Replicar el boceto aprobado. Tests de filtros, estados y renderizado.

### 6. Frontend — gestión de álbumes y cromos

Formulario de álbum (alta/edición/borrado) y gestión de cromos (listado de gestión, alta/edición/
borrado y subida de portada). El botón **+ Nuevo álbum** del boceto cobrará vida aquí. Tests de
validaciones, envío de `FormData` y estados.

### 7. Backend — enlace de cromos y total gastado

Añadir a la respuesta de cromos `game_id` (solo lectura, nullable) y a la de álbumes `total_spent`
(solo lectura, decimal). Se calcula con el índice de títulos normalizados del inventario:
`game_id` elige la ficha con precio y, si empatan, la de menor id; `total_spent` suma `total_price`
(o `price` si falta) de todas las fichas que coincidan con algún cromo del álbum. Sin migración y
sin aumentar las consultas. Tests de contrato, duplicados, importes, nulos y N+1.

### 8. Frontend — cromos enlazados y total gastado

Añadir `game_id` y `total_spent` a las interfaces y al detalle: los cromos en colección enlazan a
`/games/:id` y los que faltan no son clicables. Mostrar **Total gastado en la saga** en la parte
izquierda de la cabecera, debajo de la barra de progreso, sin modificar el anillo de la derecha.
Tests y actualización de los datos de prueba de los componentes de álbumes.

### 9. Cierre — documentación y verificación completa

Verificar que `AGENTS.md` (§2 y §5.2, ya actualizados) sigue sincronizado en las **tres copias**
con el mismo hash; escribir los historiales que falten tras tus confirmaciones; actualizar el
estado de este plan y ejecutar la suite completa de backend y frontend más el build. Dejar el
resumen de verificación al humano.

## Archivos previstos (aviso)

- **Backend:** `inventory/models/Album.py`, `inventory/models/AlbumGame.py`,
  `inventory/images.py` (helper de WebP/color), `inventory/models/Image.py` (usar el helper),
  migración nueva, `inventory/admin.py`, `inventory/api/serializers/album.py`,
  `inventory/api/serializers/album_game.py`, `inventory/api/views/view_album.py`,
  `inventory/api/views/view_album_game.py`, `inventory/api/router.py`,
  `inventory/management/commands/...`, tests en `inventory/tests/`.
- **Frontend:** `src/app/models/album.interface.ts`, `album-game.interface.ts`, barrel,
  `src/app/features/albums/**` (servicio, rutas, lista, detalle y formularios),
  `src/app/app.routes.ts`, `src/app/core/layout.component.html`, `src/app/core/api.service.ts`
  (parámetro `album`), `src/styles.scss` (color del cuarto enlace de navegación) y sus `.spec.ts`.
- **Documentación:** `retro-api/docs/PLAN.md`, los historiales que correspondan y las tres copias
  de `AGENTS.md` solo al cerrar cada tarea confirmada.

## Riesgos y notas

- La coincidencia por título es deliberadamente automática, pero si un juego se llama distinto en
  el inventario que en el cromo, no se marcará. Los títulos de GTA se alinearán con los del
  inventario actual; si más adelante hace falta un enlace manual, se añadirá como tarea aparte.
- La gestión desde la app es la tarea 6; hasta entonces los datos se cargan por admin/importación.
  Si prefieres dejar solo el admin y quitar los formularios, dímelo y ajusto el plan.
- La importación de GTA escribe en la BD de desarrollo; no se ejecutará sin tu OK y no toca los
  archivos originales de `portadas_gta`.
- Cada tarea se para a esperar tu confirmación; no se avanza a la siguiente sin el «¿Todo bien?».

---

# Listado anterior — Mejoras de RETRO_INVENTORY

> Estado: **propuesta**, pendiente de tu OK. No se ha escrito ni una línea de código.
> Los estados de cada tarea se actualizan **solo** cuando el humano confirma (§9.2 del `AGENTS.md`).

- **Objetivo:** completar la app (frontend a la par del backend), arreglar lo que está roto y dejar
  la base sólida (tests, seguridad, rendimiento) para seguir creciendo sin romper nada.
- **Alcance:** ambos repos (`retro-api` y `retro-app`).
- **Origen del listado:** mezcla de las mejoras pedidas por el humano (tienda, funda, filtros,
  desglose de precio, enlace de compra) y de los hallazgos de la lectura inicial (`AGENTS.md` §11).
  En negrita, las que aportó el humano.

## Decisiones tomadas para este plan (ajustables si no te valen)

1. **Precio**: `price` sigue siendo el **total** de lo que costó el artículo (artículo + envío +
   servicio). Se añaden dos campos nuevos (`shipping_cost`, `fees`) que por defecto son 0, así que
   **los datos que ya tienes no se tocan** y siguen cuadrando.
2. **Campo tienda**: se añade la opción `Otro / No especificado` a la lista de tiendas y se
   conserva el valor por defecto. El `'-'` que ya existe en la base de datos se deja como está y se
   pinta como "—" en la interfaz (no se tocan datos existentes).
3. **Filtros**: se guardan en la **URL** (`/consoles?search=ps2&platform=PS2&ordering=-price&page=2`)
   para que el botón "atrás" del navegador los recupere y la URL se pueda compartir.
4. **Comparador de precios (Wallapop/Vinted)**: **descartado** por decisión del humano (sin API
   pública). No se hace scraping.
5. **Enlace de compra**: el humano pega el enlace en el formulario y la app muestra un botón
   **"Ver compra"** que lo abre en pestaña nueva. Sin conexiones automáticas a plataformas.

- **Criterio de aceptación global:** al terminar todo el plan, la app se puede usar de principio a
  fin con un usuario normal (no solo el admin), muestra todos los datos que la API ya devuelve,
  conserva los filtros al navegar, refleja el coste real de cada artículo, y cada cambio está
  cubierto por tests.

## Bloques

- **Bloque A — Lo que está roto** (sin esto la app no es usable de verdad)
- **Bloque B — Recuperar lo que ya existe** (datos que la API ya manda y el frontend ignora)
- **Bloque C — Mejoras de uso diario** (filtros)
- **Bloque D — Mejoras de valor** (precio y enlace de compra)
- **Bloque E — Base sólida** (tests y seguridad, en trozos pequeños)
- **Bloque F — Mantenimiento barato**

## Tareas

### Bloque A — Lo que está roto

- [x] **A1. Arreglar el login (email)** · repo: `retro-api` · depende de: —
  Endpoint que acepta `email` + `password` y devuelve los tokens JWT, sin romper el frontend actual.
  ✅ **Completada el 29/09/2026** — doc: `retro-api/docs/history/2026-09-mejoras-inventario.md`
- [x] **A2. Verificar el flujo de login de punta a punta** · repo: `ambos` · depende de: A1
  Entrar desde `http://localhost:4200`, que el token se guarde, que las rutas protegidas carguen y
  que al cerrar sesión vuelva al login.
  ✅ **Completada el 29/09/2026** — doc: `retro-app/docs/history/2026-09-mejoras-inventario.md`
  (Verificado por el humano: entrar, recargar con F5, cerrar sesión y no poder volver a `/games`
  sin sesión. Sin cambios de código: solo verificación.)
- [ ] **A3. Normalizar la ruta de autenticación** · repo: `ambos` · depende de: A2
  Hoy el login está en `/api/api/token/` (el `api` duplicado, porque el router de `user` añade su
  propio prefijo dentro del `api/` de `core/urls.py`). Dejarlo en `/api/token/` y actualizar las dos
  referencias del frontend (`auth.service.ts` y `auth.interceptor.ts`). Va aparte de A1 para no
  mezclar dos cambios distintos en la misma tarea.

### Bloque B — Recuperar lo que ya existe

- [x] **B1. Tienda (dónde se compró) en el frontend** · repo: `ambos` · depende de: —
  El API ya devuelve `store`; falta declararlo, elegirlo en el formulario y verlo en detalle y
  listados. Incluye la opción `Otro / No especificado`.
  ✅ **Completada el 29/09/2026** — doc: `retro-app/docs/history/2026-09-mejoras-inventario.md`
  (Backend sin tocar: el campo ya existía. Hecho junto con B2, que tocaba los mismos archivos.)
- [x] **B2. Funda (protective) en el frontend** · repo: `retro-app` · depende de: —
  El API ya devuelve `protective` (`Sin funda`, `Bolsa plástica`, `Funda PET`); falta lo mismo que B1.
  ✅ **Completada el 29/09/2026** (misma tarea que B1) — doc:
  `retro-app/docs/history/2026-09-mejoras-inventario.md`

### Bloque C — Mejoras de uso diario

- [x] **C1. Filtros que se mantienen al volver a la lista** · repo: `retro-app` · depende de: —
  Búsqueda, plataforma y orden se conservan al entrar en un artículo y volver.
  ✅ **Completada el 29/09/2026** — doc: `retro-app/docs/history/2026-09-mejoras-inventario.md`
  ⚠️ Se intentó primero con los filtros en la **URL** y **se descartó** (la lista no cargaba y se
  multiplicaban las peticiones; ver la nota del historial). La versión final guarda los filtros
  **en memoria**, sin tocar la URL, el buscador ni la paginación.
- [x] **C2. Botón "Borrar filtros"** · repo: `retro-app` · depende de: C1
  Limpia todos los filtros; solo aparece si hay alguno activo.
  ✅ **Completada el 29/09/2026** (misma tarea que C1) — doc:
  `retro-app/docs/history/2026-09-mejoras-inventario.md`

### Bloque D — Mejoras de valor

- [x] **D1. Precio del artículo + precio total** · repo: `ambos` · depende de: —
  `price` se queda como precio del artículo y se añade `total_price` (lo pagado con gastos). El
  usuario escribe los dos; si deja el total vacío se copia el artículo, y un total menor que el
  artículo se rechaza. **Sin desglose** de envío/comisión (decisión del humano).
  ✅ **Completada el 29/09/2026** — docs: `retro-api/docs/history/2026-09-mejoras-inventario.md` y
  `retro-app/docs/history/2026-09-mejoras-inventario.md`
  🔧 De paso se corrigió un fallo arrastrado de A1: `manage.py test` no ejecutaba la suite completa
  por un choque entre `inventory/tests.py` y `inventory/tests/`. Eliminado el archivo vacío.
- [x] **D2. Enlace de la compra + botón "Ver compra"** · repo: `ambos` · depende de: —
  Campo `purchase_url` (solo `http`/`https`) y botón en el detalle que abre la compra en pestaña
  nueva con `rel="noopener noreferrer"`.
  ✅ **Completada el 29/09/2026** — docs: `retro-api/docs/history/2026-09-mejoras-inventario.md` y
  `retro-app/docs/history/2026-09-mejoras-inventario.md`
  🔧 De paso se corrigió un fallo propio en el admin (`Accessory` con un campo `edition` que no
  existe) y se añadió `inventory/tests/test_admin_inventario.py` para que no vuelva a pasar.

### Bloque E — Base sólida

- [x] **E1. Preparar la infraestructura de tests** · repo: `ambos` · depende de: —
  Backend con pytest + pytest-django y frontend con Vitest: configuración y un test que pasa.
  ✅ **Hecho de facto dentro de A1**: paquete `inventory/tests/` con `__init__.py` y los primeros
  tests corriendo con el runner de Django. Queda decidir (tarea propia si se quiere) si se adopta
  `pytest` además del runner de Django, y montar la configuración de Vitest en el frontend.
  ✅ **Completada el 30/09/2026 (parte de frontend)** — `npm test` ya arranca: tenía un
  `src/app/app.spec.ts` heredado de la plantilla de Angular que importaba `./app` (el archivo real
  es `app.component.ts`) y **hacía fallar los tests antes de empezar**. Arreglado, y de paso se
  añadieron los primeros tests de verdad del frontend (20 en total): `core/auth.service.spec.ts`
  cubre la caducidad del token y la renovación compartida de E7. Doc:
  `retro-app/docs/history/2026-09-mejoras-inventario.md`
  ⏳ Sigue pendiente **decidir** si se adopta `pytest` además del runner de Django (tarea propia).
- [ ] **E2. Tests de permisos, validaciones y N+1** · repo: `retro-api` · depende de: E4
  (La parte de login ya está cubierta por A1, no se repite.) Permisos 401/403 en cada recurso,
  cada `validate_*` de los serializers y `assertNumQueries` en los listados.
- [ ] **E3. Revisar qué datos manda la API y el frontend no usa** · repo: `ambos` · depende de: —
  Buscar más casos como `store`/`protective` para no rehacer trabajo dos veces.
- [x] **E4. Permisos explícitos en los endpoints** · repo: `retro-api` · depende de: E1
  `IsAuthenticated` por defecto y `AllowAny` solo donde se justifique.
  ✅ **Completada el 29/09/2026** — antes, sin token, la API devolvía 200 (leer), 204 (borrar) y
  admitía subidas de imágenes; ahora responde 401. Doc: `retro-api/docs/history/2026-09-mejoras-inventario.md`
  🔍 Detectado además que `RegistroView` **no tiene ruta** (`/api/register/` da 404): es código
  muerto. Decidir si el registro debe existir sigue pendiente (§13.7 del `AGENTS.md`).
- [x] **E5. Validar `object_id` al subir imágenes** · repo: `retro-api` · depende de: E1
  ✅ **Completada el 29/09/2026** — antes se aceptaba cualquier `object_id` (creaba carpetas
  fantasma `unknown-999999`), un `content_type_model` inventado daba **500 con la traza**, y se
  podían colgar fotos de modelos que no deben llevarlas. Ahora: lista cerrada (consola/juego/
  accesorio) + el artículo tiene que existir → **400** y sin escribir nada en disco.
  Doc: `retro-api/docs/history/2026-09-mejoras-inventario.md`
  🔍 De paso se detectaron **2 imágenes rotas** en el accesorio "Demo Winter Releases '98"; el humano
  las borró y subió una nueva. Estado final: **0 referencias rotas**.
  Que no se puedan crear imágenes apuntando a artículos que no existen.
- [x] **E6. Freno de intentos en login y subidas (throttling)** · repo: `retro-api` · depende de: E1
  ✅ **Completada el 30/09/2026** — 10 intentos/min en login y refresh, 20/hora en subidas de
  imágenes. Antes no había ningún límite: 6 intentos de login seguidos se atendían todos.
  Doc: `retro-api/docs/history/2026-09-mejoras-inventario.md`
  📌 Deuda anotada: el login de la app dice "Credenciales inválidas" también cuando la API responde
  **429** por demasiados intentos (tarea corta de frontend, pendiente de aprobar).
- [x] **E7. Revisar el manejo de la sesión en el frontend** · repo: `retro-app` · depende de: A2
  Completada el 30/09/2026 · doc: `retro-app/docs/history/2026-09-mejoras-inventario.md`
  Guard del token caducado y evitar múltiples peticiones de refresco a la vez.
- [ ] **E8. Decidir y, si toca, implementar la paginación** · repo: `ambos` · depende de: —
  Solo si la colección va a crecer: hoy el navegador se descarga la lista completa.
- [ ] **E9. Pasar Prettier a todo el proyecto** · repo: `ambos` · depende de: —
  Hay archivos que no cumplen el formato del proyecto (líneas de más de 100 caracteres, código
  compactado en una sola línea). Se detectó durante B1: formatear solo los archivos tocados
  reformateaba más de 100 líneas por archivo y mezclaba dos cambios en el mismo commit. Se hace
  como tarea propia y en un commit **solo de formato**, sin cambios de comportamiento.

### Bloque F — Mantenimiento barato

- [ ] **F1. `.env.example` y limpieza de artefactos versionados** · repo: `retro-api` · depende de: —
  Plantilla sin secretos para montar el proyecto desde cero; decidir qué sale de Git.
- [ ] **F2. Actualizar la documentación (`README`, `HISTORIAL`, `AGENTS.md`)** · repo: `ambos` · depende de: —

## Fuera de alcance (decidido NO hacer)

- Comparador de precios con Wallapop/Vinted: sin API pública; el scraping va contra sus términos y
  se rompe con cada cambio de diseño.
- Conexión automática con las cuentas de las plataformas de compraventa.

## Ideas para más adelante (sin compromiso, no están en este plan)

Valor actual de la colección frente a lo pagado · registrar a quién se le ha prestado un artículo ·
exportar a CSV/Excel (seguro, inventario) · lista de deseos con precio objetivo.

## Riesgos y notas

- **D1 y D2 tocan base de datos** (migraciones nuevas). Se hacen al final de su bloque, con backup
  previo y revisando la migración a mano (`AGENTS.md` §12.3).
- **A1 puede tocar la autenticación de toda la app**: si se hace mal, nadie entra. Es la primera
  tarea y se verifica a mano antes de seguir.
- **E8 (paginación) cambia el contrato de la API** (de lista a objeto con `results`). Si se decide
  hacer, obliga a tocar las tres listas del frontend a la vez. Por eso está al final y es opcional.
- Cada tarea se documenta en `retro-api/docs/history/` y/o `retro-app/docs/history/` **solo** cuando
  la confirmes (§10.1 del `AGENTS.md`).
- Ninguna tarea se da por terminada sin su test (o el motivo por el que no aplica).

## Registro de avance

| Tarea | Estado | Confirmada el | Documento |
|---|---|---|---|
| A1 | ✅ **Completada** | 29/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` |
| A2 | ✅ **Completada** | 29/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| A3 | ⏳ Pendiente | — | — |
| B1 | ✅ **Completada** | 29/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| B2 | ✅ **Completada** (con B1) | 29/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| C1 | ✅ **Completada** (versión en memoria; la de la URL se descartó) | 29/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| C2 | ✅ **Completada** (con C1) | 29/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| D1 | ✅ **Completada** (precio artículo + total; sin desglose) | 29/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` · `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| D2 | ✅ **Completada** (enlace de compra + botón "Ver compra") | 29/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` · `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| E1 | ✅ **Completada** (backend en A1; frontend el 30/09/2026: `npm test` arranca y 20 tests pasan) | 30/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| E2 | ⏳ Pendiente (bloque E: seguridad y calidad) | — | — |
| E3 | ⏳ Pendiente | — | — |
| E4 | ✅ **Completada** (API cerrada: sin token responde 401 en los 5 recursos) | 29/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` |
| E5 | ✅ **Completada** (destino validado: lista cerrada + el artículo debe existir) | 29/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` |
| E6 | ✅ **Completada** (10/min en login, 20/hora en subidas) | 30/09/2026 | `retro-api/docs/history/2026-09-mejoras-inventario.md` |
| E7 | ✅ **Completada** (guard con caducidad y renovación compartida) | 30/09/2026 | `retro-app/docs/history/2026-09-mejoras-inventario.md` |
| E8 | ⏳ Pendiente | — | — |
| E9 | ⏳ Pendiente | — | — |
| F1 | ⏳ Pendiente | — | — |
| F2 | ⏳ Pendiente | — | — |
