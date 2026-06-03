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
