# Historial — Álbumes de sagas

Documento de historial del listado de tareas **«Álbumes de sagas»** (ver `retro-api/docs/PLAN.md`).
Solo se anotan aquí las tareas verificadas y confirmadas por el humano.

- **Rama de trabajo:** `feat/albumes` (rama propuesta en el plan aprobado). La captura del humano
  del 31/12/2026 muestra la terminal en `main`; el agente no ejecuta Git y queda pendiente que el
  humano cree/cambie a la rama y mueva los cambios antes de commitear.
- **Repos afectados:** `retro-api` (tareas 1, 2, 3, 7 y cierre 9); el frontend está documentado en
  `retro-app/docs/history/2026-12-31-albumes-de-sagas.md` (tareas 4, 5, 6, 8 y cierre 9).
- **Creado:** 31/12/2026.

---

## 1. Backend — modelos, migración y admin

- **¿Qué realiza?:** crea los modelos `Album` (una saga) y `AlbumGame` (un cromo/juego), con su
  migración y su registro en el admin de Django. Cada cromo tiene título, año opcional, una
  portada única que se convierte a **WebP** (máximo 640 px de ancho) y un **color de acento**
  extraído de esa portada. El título no se puede repetir dentro del mismo álbum; sí en álbumes
  distintos. Al reemplazar o quitar la portada, y al borrar el cromo o su álbum, se elimina el
  archivo anterior. La conversión de imágenes se ha sacado a un helper común para que `ItemImage`
  y las portadas de los cromos usen la misma lógica.

- **¿Por qué?:** es la base de la nueva sección **Álbumes** aprobada en el boceto
  (`mockups/album-gta/`): un álbum = una saga y cada juego = un cromo con su portada. Sin estos
  modelos y su admin no se pueden cargar ni las sagas ni las portadas reales de GTA. La parte
  visual y la API se añaden en las tareas siguientes; esta primera tarea deja el dato bien
  guardado desde el principio (WebP, limpieza de archivos y restricciones).

- **Dónde verlo:**
  - `retro-api/inventory/models/Album.py` (líneas 4-21: modelo `Album`, nombre único, orden y Meta).
  - `retro-api/inventory/models/AlbumGame.py` (líneas 28-69: campos de `AlbumGame`, Meta y
    restricción de título único por álbum; 74-105: conversión a WebP, color de acento y borrado
    del archivo antiguo; 108-121: signal de borrado de la portada, también en cascada).
  - `retro-api/inventory/images.py` (líneas 18-40: conversión a WebP con ancho máximo opcional;
    43-92: extracción del color de acento, con un gris neutro si la portada no tiene color).
  - `retro-api/inventory/models/Image.py` (línea 8: importa el helper; líneas 41-48: `ItemImage`
    lo usa en vez de tener la conversión duplicada).
  - `retro-api/inventory/admin.py` (líneas 16-33: `AlbumGameInline`, `AlbumAdmin` y
    `AlbumGameAdmin`; 21-25: inline de cromos dentro del álbum).
  - `retro-api/inventory/migrations/0015_album_albumgame.py` (líneas 15-47: tablas `Album` y
    `AlbumGame` y la restricción de título único).
  - `retro-api/inventory/tests/test_album_modelos.py` (líneas 78-210 y 241: los 15 tests nuevos).

- **Cómo verificar:**
  1. **Tests de la tarea:** `docker compose exec -T api python manage.py test inventory.tests.test_album_modelos`
     → `Ran 15 tests` / `OK`.
  2. **Suite completa:** `docker compose exec -T api python manage.py test` → `Ran 86 tests` / `OK`.
  3. **Sin cambios de modelo pendientes:** `docker compose exec -T api python manage.py makemigrations --check --dry-run`
     → `No changes detected`.
  4. **Migración aplicada (31/12/2026):** `showmigrations inventory` muestra
     `[X] 0015_album_albumgame`. En la base de datos de desarrollo no se ha creado ningún álbum ni
     cromo todavía.
  5. **Admin:** abrir `http://localhost:8000/admin/` → en **INVENTORY** aparecen **Álbumes** y
     **Cromos**. Crear un álbum, añadir un cromo con una imagen PNG/JPG, guardar y comprobar que la
     portada queda en `media/albums/...` con extensión `.webp` y que el listado de **Cromos** muestra
     un `color de acento` hexadecimal. Borrar el cromo y comprobar que el archivo desaparece.

- **Tests añadidos:** `retro-api/inventory/tests/test_album_modelos.py` (15 tests).
  - Portada: se guarda como WebP, no supera 640 px de ancho y recibe un color de acento hexadecimal.
  - Portada en blanco y negro: el acento queda neutro.
  - Sin portada: no hay color de acento.
  - Limpieza de archivos al reemplazar, quitar, borrar el cromo y borrar el álbum en cascada.
  - Restricciones: título único por álbum (y permitido en álbumes distintos), nombre de álbum único
    y orden de álbumes.
  - `ItemImage` sigue convirtiendo a WebP después del refactor.
  - Las páginas del admin de álbumes y cromos abren sin error.

- **Rama de trabajo:** `feat/albumes` (plan aprobado); ver la nota de rama de la cabecera del
  documento.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.

---

## 2. Backend — API de álbumes y cromos

- **¿Qué realiza?:** expone la API REST de la sección **Álbumes**:
  - `/api/albums/` y `/api/albums/{id}/` (CRUD). Cada álbum devuelve `id`, `name`, `total_games`,
    `owned_games`, hasta 4 `preview_games` y sus fechas. Los tres primeros campos se calculan y son
    de solo lectura.
  - `/api/album-games/` y `/api/album-games/{id}/` (CRUD). La lista se filtra con `?album=<id>`;
    cada cromo devuelve `id`, `album`, `title`, `release_year`, `cover`, `accent_color`, `owned` y
    sus fechas. `owned` y `accent_color` son de solo lectura.
  - `owned` se calcula automáticamente si algún `Game` del inventario tiene el mismo título
    normalizado (sin distinguir mayúsculas, tildes, signos de puntuación ni espacios de más).
  - La portada se sube por `multipart/form-data` en el campo `cover`; el título no se puede repetir
    dentro del mismo álbum y un valor no numérico en `?album=` responde 400.
  - Todo exige `IsAuthenticated`; se añadieron búsqueda y ordenación.

- **¿Por qué?:** las tareas 4-6 (frontend) necesitan este contrato para pintar la lista de álbumes
  con su progreso y la cuadrícula de cromos con el estado a color / blanco y negro. El estado de
  «en colección» no se escribe a mano: se deriva del inventario existente, como se acordó en el
  plan. La normalización de títulos y una sola consulta de títulos del inventario evitan el N+1.

- **Dónde verlo:**
  - `retro-api/inventory/titles.py` (líneas 11-17: `normalize_title`, sin tildes, mayúsculas ni
    signos).
  - `retro-api/inventory/api/serializers/album_game.py` (líneas 8-29: títulos normalizados y
    cálculo de `owned`; 32-43: serializer de la vista previa; 46-80: serializer completo del cromo
    y validación de título repetido).
  - `retro-api/inventory/api/serializers/album.py` (líneas 7-36: resumen del álbum, `total_games`,
    `owned_games` y `preview_games`).
  - `retro-api/inventory/api/views/view_album.py` (líneas 9-22: ViewSet, búsqueda, ordenación,
    prefetch y contexto de títulos).
  - `retro-api/inventory/api/views/view_album_game.py` (líneas 9-38: ViewSet, filtro por `?album=`,
    búsqueda, ordenación y contexto de títulos).
  - `retro-api/inventory/api/router.py` (líneas 8-9: importaciones; 17-18: registro de `albums` y
    `album-games`).
  - `retro-api/inventory/tests/test_album_api.py` (líneas 94-377: los 20 tests nuevos).

- **Cómo verificar:**
  1. **Tests de la tarea:**
     `docker compose exec -T api python manage.py test inventory.tests.test_album_api`
     → `Ran 20 tests` / `OK`. El humano lo comprobó también en su terminal el 31/12/2026.
  2. **Suite completa:** `docker compose exec -T api python manage.py test` → `Ran 106 tests` /
     `OK`.
  3. **Sin migraciones pendientes:** `manage.py makemigrations --check --dry-run` →
     `No changes detected` (esta tarea no añadió campos ni tablas).
  4. **API viva sin token:** `GET /api/albums/` y `GET /api/album-games/` → **401**.
  5. **Con token (Swagger `http://localhost:8000/api/docs/` o curl):**
     - `GET /api/albums/` → lista de álbumes; en la base de desarrollo estará vacía hasta la tarea
       3.
     - Crear un álbum con `POST /api/albums/` (`{"name": "..."}`) y un cromo con
       `POST /api/album-games/` (`album`, `title`, `release_year` y, si se quiere, `cover` como
       archivo en `multipart`).
     - `GET /api/album-games/?album=<id>` → cromos de ese álbum; `owned` se calcula contra los
       juegos del inventario.

- **Tests añadidos:** `retro-api/inventory/tests/test_album_api.py` (20 tests).
  - Permisos: 401 sin token en los dos recursos, también al crear y borrar.
  - Contrato: campos del álbum, progreso y vista previa de 4 cromos ordenados.
  - Propiedad: coincidencia por título normalizado, con mayúsculas, dos puntos y tildes.
  - Filtro por álbum, álbum inexistente, parámetro no numérico, búsqueda y ordenación.
  - CRUD de álbum y validaciones de nombre único y campos obligatorios.
  - CRUD de cromo, título único por álbum y permitido en otro álbum, año no numérico.
  - Portada: alta por multipart, WebP, color de acento, reemplazo por `PATCH` y borrado del archivo
    al eliminar el cromo; archivo que no es imagen → 400.
  - N+1: número fijo de consultas en las listas y el detalle (3 para álbumes, 2 para cromos).

- **Rama de trabajo:** `feat/albumes` (plan aprobado); ver la nota de rama de la cabecera del
  documento. La captura del 31/12/2026 muestra la terminal en `main`.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.

---

## 3. Backend — importación de las 14 portadas de GTA

- **¿Qué realiza?:** añade el comando de gestión `import_album`, que lee una carpeta de imágenes
  y un manifiesto JSON, crea o reutiliza el álbum, crea o actualiza sus cromos y asigna las
  portadas. Las portadas pasan por el modelo (WebP de 640 px como máximo y color de acento). El
  comando valida antes de escribir: manifiesto, títulos repetidos, años, rutas, archivos que
  existen y que las imágenes sean imágenes reales. Es idempotente: repetirlo no duplica cromos ni
  vuelve a subir una portada que ya existe.

  Con el manifiesto `docs/albumes/grand-theft-auto.json` se importaron las **14 portadas reales**
  en la base de datos de desarrollo: álbum **Grand Theft Auto**, **14 cromos**, **7 en colección**
  (III, IV, San Andreas, V, VI, Vice City y Vice City Stories) y **7 en falta** (Grand Theft Auto,
  2, Advance, Chinatown Wars, Episodes from Liberty City, Liberty City Stories y London 1969).
  Las portadas quedaron en `media/albums/...` en WebP. Los originales de
  `D:\Users\MSI-PC\Download\portadas_gta` no se tocaron y la carpeta temporal de importación
  (`media/imports/gta`) se borró al terminar.

- **¿Por qué?:** el frontend necesita datos reales para enseñar el álbum de GTA en la lista y en la
  cuadrícula. Cargar 14 cromos y subir sus portadas a mano por el admin sería lento y propenso a
  errores; además, el comando deja un camino repetible para importar futuras sagas con el mismo
  formato. Los títulos se pusieron con el nombre que usa el inventario para que la propiedad
  automática de la tarea 2 marque exactamente los 7 juegos que ya existen.

- **Dónde verlo:**
  - `retro-api/inventory/management/commands/import_album.py` (líneas 29-42: clase y argumentos
    `--dir` y `--manifest`; 44-98: lectura, transacción, creación/actualización e informe; 100-175:
    validación del manifiesto, títulos, años, rutas e imágenes).
  - `retro-api/docs/albumes/grand-theft-auto.json` (líneas 1-75: los 14 cromos con archivo, título
    y año).
  - `retro-api/inventory/tests/test_album_importacion.py` (líneas 72-173: los 7 tests nuevos).
  - Datos cargados en desarrollo: álbum `Grand Theft Auto` con 14 `AlbumGame` y sus portadas en
    `retro-api/media/albums/`.

- **Cómo verificar:**
  1. **Tests del comando:**
     `docker compose exec -T api python manage.py test inventory.tests.test_album_importacion`
     → `Ran 7 tests` / `OK`.
  2. **Suite completa:** `docker compose exec -T api python manage.py test` → `Ran 113 tests` /
     `OK`.
  3. **Importación real (31/12/2026):**
     `docker compose exec -T api python manage.py import_album --dir media/imports/gta --manifest docs/albumes/grand-theft-auto.json`
     → `Álbum "Grand Theft Auto" creado: 14 cromos nuevos, 0 actualizados, 0 sin cambios.`
     Una segunda ejecución devolvió `0 cromos nuevos, 0 actualizados, 14 sin cambios`.
  4. **Estado de los datos:** el álbum tiene `total: 14` y `owned: 7`; `GET /api/albums/` (con
     token) devuelve `[("Grand Theft Auto", 14, 7, 4)]`. En el admin se ven el álbum y sus 14
     cromos con sus portadas.
  5. **Sin migración nueva:** `makemigrations --check --dry-run` → `No changes detected`.

- **Tests añadidos:** `retro-api/inventory/tests/test_album_importacion.py` (7 tests).
  - Importa álbum y cromos con portadas en WebP y color de acento.
  - Repetir la importación no duplica cromos ni vuelve a subir portadas.
  - Si cambia el año en el manifiesto, actualiza el cromo existente.
  - Título repetido, imagen que falta, archivo que no es imagen y manifiesto sin cromos: todos
    responden con `CommandError` y no crean nada.

- **Rama de trabajo:** `feat/albumes` (plan aprobado); ver la nota de rama de la cabecera del
  documento. La captura del 31/12/2026 muestra la terminal en `main`.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.

---

## 7. Backend — enlace de cromos y total gastado

- **¿Qué realiza?:** añade dos campos calculados de solo lectura a la API:
  - En `/api/album-games/` y `/api/album-games/{id}/`, cada cromo expone `game_id`: el id del
    `Game` del inventario cuyo título normalizado coincide con el del cromo, o `null` si no existe.
  - En `/api/albums/` y `/api/albums/{id}/`, cada álbum expone `total_spent`: una cadena decimal con
    la suma de lo gastado en todas las fichas de `Game` que coinciden con sus cromos.
  - El importe usa `total_price` y, si falta, `price`. Si hay varias copias del mismo título, el
    gasto las suma todas. Si no hay coincidencias, devuelve `"0.00"`.
  - Para el enlace, si hay varias copias se prefiere una con precio registrado y, si empatan, la de
    menor id. El enlace y el gasto usan el mismo título normalizado que `owned`; no se guardan
    enlaces manuales.
  - El índice de juegos se calcula una sola vez por petición y se comparte con el cálculo de
    `owned`; no se añade ninguna consulta ni migración.

- **¿Por qué?:** el usuario quiere que, al pulsar un cromo en colección, se abra la ficha del juego
  correspondiente y que la cabecera del álbum muestre el total gastado en sus juegos. El frontend
  no debe duplicar la lógica de coincidencia ni hacer una petición por cromo; por eso el backend
  resuelve el id y el importe en la misma respuesta que ya consumía. La tarea 8 usará estos campos
  para los enlaces y el importe visibles; esta tarea deja el contrato y su verificación.

- **Dónde verlo:**
  - `retro-api/inventory/api/serializers/album_game.py` (líneas 10-20: índice de juegos por título
    normalizado; 23-34: caché en contexto y búsqueda de coincidencias; 37-66: importe, ficha
    preferida y suma del gasto; 94-117: `game_id` en el serializer completo).
  - `retro-api/inventory/api/serializers/album.py` (líneas 16 y 40-42: campo y cálculo de
    `total_spent`).
  - `retro-api/inventory/api/views/view_album.py` (líneas 5 y 19-21: índice compartido en el
    contexto).
  - `retro-api/inventory/api/views/view_album_game.py` (líneas 5 y 35-37: índice compartido en el
    contexto).
  - `retro-api/inventory/tests/test_album_enlaces.py` (líneas 27-183: los 7 tests nuevos).

- **Cómo verificar:**
  1. **Tests de la tarea:**
     `docker compose exec -T api python manage.py test inventory.tests.test_album_enlaces`
     → `Ran 7 tests` / `OK`.
  2. **Suite completa:** `docker compose exec -T api python manage.py test` → `Ran 120 tests` /
     `OK` (incluidos los tests de N+1 de la tarea 2).
  3. **Datos reales de desarrollo (31/12/2026):** con token,
     `GET /api/albums/2/` devuelve `total_spent: "103.95"` y `owned_games: 7`.
     `GET /api/album-games/?album=2` devuelve, por ejemplo, el cromo
     `Grand Theft Auto: San Andreas` con `game_id: 19` (la copia con precio) y los cromos que no
     están en el inventario con `game_id: null`.
  4. **Sin migración:** `makemigrations --check --dry-run` → `No changes detected` (no se tocaron
     modelos; el cambio es solo de serializers y vistas).
  5. **Autorización:** no se añadieron rutas ni se cambiaron permisos; los endpoints siguen
     exigiendo `IsAuthenticated`.

- **Tests añadidos:** `retro-api/inventory/tests/test_album_enlaces.py` (7 tests).
  - El cromo en colección expone el id del juego por título normalizado y el que falta expone `null`.
  - Con varias copias se prefiere la que tiene precio; si empatan, la de menor id.
  - `total_spent` suma todas las copias que coinciden, usa `price` si falta `total_price` y no
    incluye juegos que no son del álbum.
  - La lista de álbumes también trae `total_spent`; un álbum sin juegos devuelve `"0.00"`.
  - `game_id` y `total_spent` ignoran lo que se envíe al crear (son de solo lectura).

- **Rama de trabajo:** `feat/albumes` (plan aprobado); ver la nota de rama de la cabecera del
  documento. El agente no ejecuta comandos de Git.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.

---

## 9. Cierre — documentación y verificación completa

- **¿Qué realiza?:** da por cerrado el listado «Álbumes de sagas» comprobando que la documentación y
  las suites finales son coherentes:
  - `AGENTS.md` está sincronizado en sus tres copias y documenta el contrato final (`game_id` y
    `total_spent` en §5.2) y el recuento de 70 tests de frontend.
  - El plan queda con las tareas 1-9 completadas y los historiales cubren las tareas de backend
    (1, 2, 3, 7 y este cierre) y de frontend (4, 5, 6, 8 y este cierre).
  - Las suites completas pasan: backend con **120 tests** y frontend con **70 tests**; el build de
    Angular compila sin errores ni warnings de budgets.
  - Se limpiaron los servidores temporales, el navegador de prueba, los scripts y los tokens
    temporales usados en la verificación. No se ejecutó ningún comando de Git.

- **¿Por qué?:** última tarea del plan. Sirve para dejar constancia de que el listado no se cierra
  solo porque las pantallas funcionen, sino con el contrato, los tests, los historiales y el plan
  en el mismo estado. El trabajo de Git (rama, commits y PR) queda en manos del humano.

- **Dónde verlo:**
  - `AGENTS.md`, `retro-api/AGENTS.md` y `retro-app/AGENTS.md` (mismo hash MD5) — §5.2: contrato de
    álbumes y cromos; §6.4: 70 tests de frontend.
  - `retro-api/docs/PLAN.md` — tareas 1-9 completadas.
  - `retro-api/docs/history/2026-12-31-albumes-de-sagas.md` (este documento) y
    `retro-app/docs/history/2026-12-31-albumes-de-sagas.md`.
  - No hay código nuevo que señalar en esta tarea de cierre.

- **Cómo verificar:**
  1. **Sincronización de AGENTS:** `md5sum AGENTS.md retro-api/AGENTS.md retro-app/AGENTS.md` →
     mismo hash en las tres copias (`77F3696CD4A79D2A73BF4C4B6B22E163`, comprobado el 31/12/2026).
  2. **Backend:** `docker compose exec -T api python manage.py test` → `Ran 120 tests` / `OK`.
  3. **Frontend:** desde `retro-app` en WSL, `npm test -- --watch=false` → `Test Files 10 passed` /
     `Tests 70 passed`; `npm run build` → sin errores ni warnings de budgets.
  4. **Verificación manual:** la de la tarea 8 (GTA con total `€103.95`, 7 cromos enlazados, 7
     faltantes sin enlace, clic a `/games/21`) y las capturas en
     `mockups/album-gta/verificacion/` (fuera de los repos).
  5. **Limpieza:** no quedan procesos de servidor temporal en 4301 ni Chrome de prueba; los tokens y
     scripts temporales fueron eliminados.

- **Tests añadidos:** no aplica: es la tarea de cierre y no añade código ni tests nuevos.

- **Rama de trabajo:** `feat/albumes` (plan aprobado); ver la nota de rama de la cabecera del
  documento. El agente no ejecuta comandos de Git.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.
