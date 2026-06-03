# Decisions — FEAT-0002

> ADRs cortos. Una decisión por bloque.

## ADR-001 — Recarga completa de página al cambiar el selector
- **Fecha:** 2026-06-03
- **Contexto:** La homepage usa Astro SSR. La paginación existente navega mediante links `<a href="?page=N">`. Hay dos opciones para reaccionar al cambio del selector: recarga completa (URL navigation) o fetch AJAX con re-render parcial.
- **Decisión:** Recarga completa. El evento `change` del `<select>` ejecuta `window.location.href = /?breed_id=<id>&page=1`.
- **Consecuencias:** Sin JS adicional de framework; código mínimo; coherente con la paginación. La UX es ligeramente menos fluida que AJAX pero aceptable para esta fase.
- **Impacto en spec:** sección §5 (diseño del script de navegación).

## ADR-002 — breed_id inválido devuelve 400 antes de consultar la BD
- **Fecha:** 2026-06-03
- **Contexto:** Cuando el cliente envía `breed_id=abc`, el servidor puede ignorar el param (devolver todos) o rechazar la petición con 400.
- **Decisión:** Devolver 400 con `{ "error": "breed_id must be a valid integer" }`.
- **Consecuencias:** Feedback claro al cliente; no hay consultas innecesarias a la BD con datos mal formados.
- **Impacto en spec:** sección §5 (contrato de error) y §6 (FD-03).

## ADR-003 — Lista vacía con filtro activo devuelve 200 (no 404)
- **Fecha:** 2026-06-03
- **Contexto:** Cuando `breed_id` es válido pero no hay perros de esa raza, se puede devolver 200 con lista vacía o 404.
- **Decisión:** 200 con `dogs: []` y `total: 0`. La raza existe; simplemente no tiene perros asociados.
- **Consecuencias:** El frontend distingue el estado vacío por `dogs.length === 0`, no por código de estado.
- **Impacto en spec:** sección §5 (contrato 200 vacío) y §6 (FD-02).

## ADR-004 — Nuevo prop `isFiltered` en DogList.astro para mensajes de estado vacío
- **Fecha:** 2026-06-03
- **Contexto:** `DogList.astro` ya muestra "No dogs available at the moment." cuando `dogs.length === 0`. La nueva feature requiere un mensaje distinto cuando hay filtro activo.
- **Decisión:** Añadir prop opcional `isFiltered?: boolean` (defecto `false`). El mensaje del `data-testid="empty-state"` cambia condicionalmente.
- **Consecuencias:** Mínimo cambio en el componente; el comportamiento existente queda intacto cuando `isFiltered` es false.
- **Impacto en spec:** sección §5 (diseño de DogList.astro) y §6 (FD-08).
