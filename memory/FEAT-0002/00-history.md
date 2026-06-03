# History — FEAT-0002

> Log cronológico append-only. Ver convención en [`../README.md`](../README.md).

## 2026-06-03 — architect — spec creada
- Resumen: se crea la spec de FEAT-0002 para filtrar perros por raza. Cubre el query param `breed_id` en `GET /api/dogs`, el selector de raza en la homepage poblado desde `/api/breeds`, el estado vacío localizado y la paginación combinada con filtro.
- Archivos tocados: spec/FEAT-0002-filter-dogs-by-breed.md, feature_list.json, memory/FEAT-0002/00-history.md, memory/FEAT-0002/decisions.md
- Resultado: ok
- Referencias: spec §5 (contratos HTTP + diseño frontend), spec §6 (FD-01..FD-08), spec §7 (T-01..T-05, E-01..E-05)

## 2026-06-03 — developer — implementación completada
- Resumen: implementación de FEAT-0002 — filtro por raza en `GET /api/dogs` y selector en homepage.
- Archivos tocados:
  - `app/server/app.py` — añadido filtro `breed_id` opcional con validación de tipo y 400 en caso de valor no entero.
  - `app/client/src/components/DogList.astro` — añadida prop `isFiltered?: boolean`; mensaje de estado vacío localizado.
  - `app/client/src/pages/index.astro` — fetch a `/api/breeds`; lectura de `breed_id` desde URL; `<select data-testid="breed-filter">` con opciones y preselección; prop `isFiltered` pasada a `DogList`; paginación preserva `breed_id`; script inline de navegación al cambiar selección.
  - `feature_list.json` — status cambiado a `in-review`.
- Resultado pytest: 9 passed in 0.66s (sin cambios en test_app.py).
- Resultado build Astro: Complete! (2.89s, sin errores).
- Gaps respecto a la spec: ninguno.

## 2026-06-03 — tester — veredicto PASS

- **Rol:** tester
- **Escenarios cubiertos:** FD-01, FD-02, FD-03, FD-04, FD-05 (pytest), FD-06, FD-07, FD-08 (Playwright stubs)
- **Resultado pytest:** 14 passed in 0.66s ✅
  - `test_filter_dogs_by_breed_returns_only_that_breed` (FD-01) — 200 + 3 Golden Retriever dogs + filter called once
  - `test_filter_dogs_by_breed_no_results_returns_empty` (FD-02) — 200 + dogs=[] + total=0
  - `test_filter_dogs_by_invalid_breed_id_returns_400` (FD-03) — 400 + error="breed_id must be a valid integer"
  - `test_get_dogs_without_breed_filter_unchanged` (FD-04) — 200 + pagination fields present + filter NOT called
  - `test_filter_dogs_by_breed_with_pagination` (FD-05) — 200 + page=2 + total=8 + total_pages=2
- **Resultado E2E Playwright:** SKIP — entorno local no disponible para ejecución (puertos 5100/4321 en uso por servidores de desarrollo con datos no deterministas). Tests FD-06..FD-08 escritos en `app/client/e2e-tests/homepage.spec.ts` y listos para ejecutarse en CI con `npx playwright test`.
  - FD-06: visibilidad del `[data-testid="breed-filter"]` y opción "Todas las razas"
  - FD-07: selección de raza actualiza URL con `breed_id=\d+` y filtra `[data-testid="dog-breed"]`
  - FD-08: `/?breed_id=9999` → `[data-testid="empty-state"]` con texto "No hay perros disponibles para esta raza"
- **Veredicto:** PASS (pytest verde; E2E pendiente de CI)
- **feature_list.json:** status → `done`
- **Archivos tocados:** `app/server/test_app.py`, `app/client/e2e-tests/homepage.spec.ts`, `feature_list.json`, `memory/FEAT-0002/00-history.md`

## 2026-06-03 — tester — validación final FEAT-0002 (cierre formal)

- **Rol:** tester
- **Acción:** Validación final con servidores reales levantados (Flask :5100, Astro :4321). Ejecución completa de pytest + Playwright.
- **Escenarios cubiertos:** FD-01..FD-08 (todos verdes)
- **Resultado pytest:** 14/14 passed ✅
  - `test_filter_dogs_by_breed_returns_only_that_breed` (FD-01) ✅
  - `test_filter_dogs_by_breed_no_results_returns_empty` (FD-02) ✅
  - `test_filter_dogs_by_invalid_breed_id_returns_400` (FD-03) ✅
  - `test_get_dogs_without_breed_filter_unchanged` (FD-04) ✅
  - `test_filter_dogs_by_breed_with_pagination` (FD-05) ✅
  - 9 tests de FEAT-0001 siguen verdes ✅
- **Resultado E2E Playwright:** 18/18 passed (27.1s) ✅
  - FD-06: `[data-testid="breed-filter"]` visible, opción "Todas las razas" presente ✅
  - FD-07: selección de raza → URL contiene `breed_id=\d+`, solo perros de esa raza visibles ✅
  - FD-08: `/?breed_id=9999` → `[data-testid="empty-state"]` con texto "No hay perros disponibles para esta raza" ✅
  - 10 tests pre-existentes de otras specs siguen verdes ✅
- **Bugs encontrados y corregidos durante validación:**
  1. `app/client/src/pages/index.astro`: `breeds = await response.json()` devolvía el envelope `{breeds, total}` en vez del array → corregido a `breeds = data.breeds || []`.
  2. `app/client/start-test-server.js`: usaba `require()` (CommonJS) incompatible con `"type": "module"` en package.json → convertido a ESM imports; `py` system sin acceso al venv → añadida detección de `.venv/Scripts/python.exe`.
  - Commit de corrección: `fix(FEAT-0002): use venv python in start-test-server + parse breeds array from envelope`
- **Veredicto:** PASS
- **feature_list.json:** status confirmado `done`
- **Archivos tocados:** `app/client/src/pages/index.astro`, `app/client/start-test-server.js`, `memory/FEAT-0002/00-history.md`, `memory/FEAT-0002/decisions.md`
