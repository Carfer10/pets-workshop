# Decisions — FEAT-0003

> ADRs cortos. Una decisión por bloque.

## ADR-001 — ilike para búsqueda case-insensitive
- **Fecha:** 2026-06-18
- **Contexto:** SQLite es case-insensitive para ASCII por defecto, pero el comportamiento varía con caracteres no-ASCII. `func.lower()` manual es verbose.
- **Decisión:** Usar `Dog.name.ilike(f'%{q}%')` de SQLAlchemy, que genera `LOWER(name) LIKE LOWER(pattern)`.
- **Consecuencias:** Portátil a PostgreSQL sin cambios. La consulta es parametrizada, sin riesgo de inyección SQL.
- **Impacto en spec:** §5 Diseño técnico — pseudocódigo del backend.

## ADR-002 — Debounce con recarga de página (no fetch dinámico)
- **Fecha:** 2026-06-18
- **Contexto:** Astro SSR no hidrata componentes parcialmente; el selector de raza (FEAT-0002) ya usa recarga de página para filtrar.
- **Decisión:** El debounce de 300 ms ejecuta `window.location.href = url.toString()` en lugar de un fetch dinámico al DOM.
- **Consecuencias:** Consistencia con la arquitectura existente. Si en el futuro se migra a islands/SPA, este código deberá refactorizarse.
- **Impacto en spec:** §5 script de debounce en `index.astro`.

## ADR-003 — Actualizar mensaje de estado vacío en DogList.astro
- **Fecha:** 2026-06-18
- **Contexto:** FEAT-0002 introdujo el mensaje "No hay perros disponibles para esta raza" cuando `isFiltered=true`. Con búsqueda por nombre, el mensaje resulta incorrecto.
- **Decisión:** Cambiar el mensaje a "No se encontraron perros con los criterios de búsqueda seleccionados." y pasar `isFiltered={!!(currentBreedId || currentQ)}` desde `index.astro`.
- **Consecuencias:** Rompe literalmente el mensaje de FEAT-0002 (cambio de string), pero la semántica es equivalente o mejor. No hay cambio de firma de prop.
- **Impacto en spec:** §5 cambios en `DogList.astro`; §6 SN-06.

## ADR-004 — Reemplazar `window.location.href` por fetch dinámico + `history.replaceState`
- **Fecha:** 2026-06-18
- **Contexto:** La implementación de ADR-002 (debounce con recarga SSR vía `window.location.href`) destruye el DOM tras cada debounce de 300 ms. El navegador recarga la página completa, lo que elimina el foco del input de búsqueda. El usuario no puede continuar escribiendo si hace una pausa superior a 300 ms, degradando gravemente la UX del buscador.
- **Decisión:** Sustituir `window.location.href = url.toString()` por:
  1. `window.history.replaceState({}, '', historyUrl.toString())` para actualizar la URL visible sin recargar la página.
  2. `fetch('/api/dogs?...')` con los parámetros actualizados para obtener los datos.
  3. Actualización del `innerHTML` del contenedor `<div id="dog-list-container">` con la lista resultante (perros o estado vacío) y la paginación.
- **Consecuencias:**
  - El input mantiene el foco en todo momento; el usuario puede escribir sin interrupciones.
  - El DOM se actualiza parcialmente (solo `#dog-list-container`), lo que es más eficiente.
  - Se introduce lógica de renderizado cliente que duplica parte de la lógica SSR de Astro; el developer debe mantener ambas en sincronía (SSR para la carga inicial, fetch+DOM para actualizaciones dinámicas).
  - El selector de raza (`breed-filter`) sigue usando `window.location.href` (recarga SSR) porque no tiene el mismo requisito de mantener el foco durante la selección.
- **Impacto en spec:** §5 script de debounce en `index.astro`; §5 contenedor `#dog-list-container`; §7 nuevo caso E2E; §8 tabla de decisiones; §9 DoD. Reemplaza ADR-002.

## ADR-005 — Cancelación de ADR-004: fetch dinámico descartado
- **Fecha:** 2026-06-19
- **Contexto:** ADR-004 propuso usar fetch dinámico + history.replaceState para preservar el foco del input. La implementación resultó incompatible con la arquitectura SSR de Astro: el script cliente no podía invocar funciones asíncronas de forma fiable, la lógica de renderizado DOM duplicaba la lógica SSR, y el debugging consumió tiempo sin resolución.
- **Decisión:** Cancelar ADR-004. La implementación vigente es ADR-002 (debounce con window.location.href). El bug de pérdida de foco se trata en una feature futura dedicada (FEAT-0011).
- **Consecuencias:** FEAT-0003 vuelve a status spec-ready para validación humana. El DoD no incluye el criterio de foco.
- **Impacto en spec:** Revierte §5 y §9 a ADR-002. ADR-004 queda marcada como CANCELLED en §8.
