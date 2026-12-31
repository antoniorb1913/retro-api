# Historial — Álbumes: de «cromo» a «juego» (backend)

Documento de historial del listado **«Álbumes: de «cromo» a «juego»»** para el **backend**
(`retro-api`). El plan está en `retro-api/docs/PLAN.md`; la parte de frontend se documenta en
`retro-app/docs/history/2026-12-31-albumes-terminologia.md`. Solo se anotan aquí las tareas
verificadas y confirmadas por el humano.

- **Rama de trabajo:** `feat/albumes` (plan aprobado). El agente no ejecuta Git; la rama y los
  commits los mantiene el humano.
- **Repos afectados:** `retro-api` (tarea 1 y cierre 2).
- **Creado:** 31/12/2026.

---

## 1. Textos visibles de «cromo» a «juego»

- **¿Qué realiza?:** cambia el mensaje de validación del backend que se muestra en el formulario
  de una ficha de álbum cuando se repite el título. Antes decía «Ya hay un cromo con ese título en
  este álbum.» y ahora dice «Ya hay un juego con ese título en este álbum.». El mensaje sigue
  respondiendo 400 con el campo `title`; el contrato de campos, el modelo y la API no cambian.

- **¿Por qué?:** en la app las fichas de un álbum se llaman ahora **juegos**; este error es visible
  en el formulario de juego y debía usar la misma terminología. Es la única cadena visible del
  backend afectada; el admin y los mensajes del comando de importación quedan fuera del alcance
  acordado.

- **Dónde verlo:**
  - `retro-api/inventory/api/serializers/album_game.py` (línea 130: nuevo mensaje de título
    repetido).
  - `retro-api/inventory/tests/test_album_api.py` (líneas 269-272: comprobación del mensaje en el
    test existente de título repetido).

- **Cómo verificar:**
  1. **Suite completa:** `docker compose exec -T api python manage.py test` → `Ran 120 tests` /
     `OK`.
  2. **Caso concreto:** el test
     `inventory.tests.test_album_api.AlbumApiTests.test_no_se_puede_repetir_un_titulo_en_el_mismo_album`
     comprueba que el 400 devuelve en `title` el mensaje
     `Ya hay un juego con ese título en este álbum.`.
  3. **Sin migración ni cambio de contrato:** no se tocaron modelos, campos ni rutas de la API.

- **Tests añadidos:** no aplica: no hay lógica nueva. Se añadió una aserción del mensaje al test
  existente de título repetido.

- **Rama de trabajo:** `feat/albumes` (plan aprobado); el agente no ejecuta comandos de Git.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.

---

## 2. Cierre — documentación y verificación completa

- **¿Qué realiza?:** da por cerrado el listado «Álbumes: de «cromo» a «juego»»:
  - `AGENTS.md` tiene una nota de terminología visible (§5.1) y las tres copias están sincronizadas
    con el mismo hash MD5 `5A4661B0C591A0D40FD2370E18D59D32`.
  - El plan queda con las tareas 1 y 2 completadas; los historiales de backend y frontend cubren la
    tarea 1 y este cierre.
  - Suites finales: **120 tests de backend**, **70 tests de frontend**, build de Angular y Prettier
    en verde.
  - La comprobación en Chrome de la tarea 1 no encontró «cromo» visible ni en `aria-label`,
    `title` o `alt` en ninguna de las seis pantallas revisadas.
  - Sin migraciones, cambios de datos, rutas, modelo, API, admin ni importación.
  - Se limpiaron los servidores, tokens y scripts temporales. No se ejecutó Git.

- **¿Por qué?:** última tarea del plan. Deja constancia de que el cambio de terminología quedó
  verificado y documentado sin alterar el modelo ni el contrato técnico.

- **Dónde verlo:**
  - `AGENTS.md`, `retro-api/AGENTS.md` y `retro-app/AGENTS.md` — nota de terminología visible en
    §5.1.
  - `retro-api/docs/PLAN.md` — tareas 1 y 2 completadas.
  - `retro-app/docs/history/2026-12-31-albumes-terminologia.md` y este documento.
  - No hay código nuevo que señalar en esta tarea de cierre.

- **Cómo verificar:**
  1. **AGENTS:** `md5sum AGENTS.md retro-api/AGENTS.md retro-app/AGENTS.md` → mismo hash en las
     tres copias.
  2. **Backend:** `docker compose exec -T api python manage.py test` → `Ran 120 tests` / `OK`.
  3. **Frontend:** desde `retro-app` en WSL, `npm test -- --watch=false` → `Test Files 10 passed` /
     `Tests 70 passed`; `npm run build` → sin errores ni warnings de budgets.
  4. **Manual:** la comprobación de la tarea 1 en Chrome headless (seis pantallas, sin «cromo»
     visible) y la captura en `mockups/album-gta/verificacion/app-detalle-juegos.png`.

- **Tests añadidos:** no aplica: es la tarea de cierre y no añade código ni tests nuevos.

- **Rama de trabajo:** `feat/albumes` (plan aprobado); el agente no ejecuta comandos de Git.

- **Estado:** Completada — confirmada por el humano el 31/12/2026.
