# History — FEAT-0002

> Log cronológico append-only. Ver convención en [`../README.md`](../README.md).

## 2026-06-03 — architect — spec creada
- Resumen: se crea la spec de FEAT-0002 para filtrar perros por raza. Cubre el query param `breed_id` en `GET /api/dogs`, el selector de raza en la homepage poblado desde `/api/breeds`, el estado vacío localizado y la paginación combinada con filtro.
- Archivos tocados: spec/FEAT-0002-filter-dogs-by-breed.md, feature_list.json, memory/FEAT-0002/00-history.md, memory/FEAT-0002/decisions.md
- Resultado: ok
- Referencias: spec §5 (contratos HTTP + diseño frontend), spec §6 (FD-01..FD-08), spec §7 (T-01..T-05, E-01..E-05)
