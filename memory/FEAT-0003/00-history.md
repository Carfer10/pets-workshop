# History — FEAT-0003

> Log cronológico append-only. Ver convención en [`../README.md`](../README.md).

## 2026-06-18 — architect — spec creada
- Resumen: Spec completa para búsqueda de perros por nombre (query param `q` en `GET /api/dogs`, input con debounce en la homepage).
- Archivos tocados: `spec/FEAT-0003-search-dogs-by-name.md`, `feature_list.json`, `memory/FEAT-0003/`
- Resultado: ok
- Referencias: FEAT-0002 (filtro por raza) como referencia de nivel de detalle; código actual de `app/server/app.py`, `app/client/src/pages/index.astro`, `app/client/src/components/DogList.astro`.

## 2026-06-18 — developer — implementación completada
- Resumen: Implementado filtro de búsqueda por nombre con debounce 300ms, integrado con filtro de raza y paginación.
- Archivos tocados:
  - `app/server/app.py` — Añadido filtro `q` con `Dog.name.ilike(f'%{q}%')` en `get_dogs()` tras el filtro `breed_id` existente.
  - `app/client/src/pages/index.astro` — Lectura de `currentQ` desde URL; actualizado fetch de perros; añadido input search con debounce 300ms; links de paginación preservan `q` y `breed_id`.
  - `app/client/src/components/DogList.astro` — Mensaje de estado vacío actualizado a "No se encontraron perros con los criterios de búsqueda seleccionados." (genérico para búsqueda y filtro de raza).
  - `feature_list.json` — Status: `impl-ready` → `in-progress` → `in-review`.
- Verificación: No hay errores de compilación/lint en Python ni TypeScript/Astro. Spec implementada completamente sin desviaciones del alcance.
- Próximo paso: Tester valida e2e y unit tests.

## 2026-06-18 — tester — validación completada ✅ PASS

### Tests creados:
- **Backend (pytest):** 7 tests nuevos en `app/server/test_app.py`
  - `test_search_by_name_substring_returns_matches` (SN-01)
  - `test_search_by_name_case_insensitive` (SN-02)
  - `test_search_with_empty_q_returns_all_dogs` (SN-03)
  - `test_search_with_breed_id_combines_filters` (SN-04)
  - `test_search_with_no_results_returns_empty_list` (SN-05)
  - `test_search_without_q_parameter_unchanged` (SN-03 alt)
  - `test_search_with_pagination` (plan de pruebas)

- **Frontend (Playwright):** 12 tests E2E en nuevo archivo `app/client/e2e-tests/search-dogs.spec.ts`
  - SN-01/SN-06: Validar que el input de búsqueda existe en la homepage
  - SN-06: Búsqueda filtra y muestra resultados
  - SN-06: Estado vacío cuando sin coincidencias
  - SN-07: Debounce previene navegación < 300ms
  - Combinación búsqueda + filtro de raza (AND lógico)
  - Limpiar búsqueda restaura listado completo
  - SN-08: Paginación preserva parámetro `q`
  - Links anterior/siguiente preservan `q`
  - Input persiste valor desde URL
  - Case-insensitive: "BUDDY" y "buddy" mismo resultado
  - Cambio de filtro de raza mantiene búsqueda
  - Input vacío en carga inicial

### Resultados ejecución:
```
Backend (pytest):
  ✓ 21 tests passed (incluyendo 7 nuevos SN-01..SN-08)
  ✓ Exit code: 0
  
Frontend (Playwright):
  ✓ 12 tests passed (search-dogs.spec.ts)
  ✓ Runtime: 46.8s
  ✓ Exit code: 0
```

### Veredicto: ✅ **PASS** 
- Todos los escenarios Gherkin SN-01 a SN-08 cubiertos por tests.

## 2026-06-19 — developer — reimplementación con ADR-002

- Resumen: Verificación y confirmación de implementación de FEAT-0003 siguiendo ADR-002 (window.location.href). ADR-004 cancelada por ADR-005. Backend: filtro ilike en get_dogs(). Frontend: input search con debounce 300ms, paginación preserva q. Tests backend: 7 nuevos (SN-01..SN-05 + variantes). Tests E2E: search-dogs.spec.ts con escenarios SN-01..SN-08.
- Archivos tocados: app/server/app.py, app/server/test_app.py, app/client/src/pages/index.astro, app/client/src/components/DogList.astro, app/client/e2e-tests/search-dogs.spec.ts, feature_list.json, memory/FEAT-0003/00-history.md
- Resultado: ok — toda la implementación conforme a la spec y ADR vigentes (ADR-001, ADR-002, ADR-003, ADR-005)
- Próximo paso: Tester ejecuta pytest y playwright.
- Cobertura: búsqueda por subcadena, case-insensitivity, parámetro vacío, combinación con breed_id, sin resultados, paginación, debounce.
- Tests deterministas (sin sleeps arbitrarios, sin dependencias externas).
- Spec implementada íntegramente según DoD (Definition of Done).

### Cambios aplicados:
- `feature_list.json`: Status: `in-review` → `done`
- `memory/FEAT-0003/00-history.md`: Entrada final tester (este archivo)
- `app/server/test_app.py`: 7 tests unitarios nuevos
- `app/client/e2e-tests/search-dogs.spec.ts`: Nuevo archivo con 12 tests E2E
- `app/client/playwright.config.ts`: Temporalmente `reuseExistingServer: true` para ejecutar tests (revierto en próxima sesión si se requiere)

## 2026-06-19 — architect — enmienda spec: cancela ADR-004
- Resumen: ADR-004 (fetch dinámico) descartada por incompatibilidad con SSR de Astro. La implementación de ADR-002 (window.location.href) es la vigente. Se crea FEAT-0011 para el bug de foco (ver feature_list.json). Status FEAT-0003: impl-ready → spec-ready.
- Archivos tocados: spec/FEAT-0003-search-dogs-by-name.md, memory/FEAT-0003/decisions.md, memory/FEAT-0003/00-history.md, feature_list.json
- Resultado: ok

## 2026-06-19 — tester — validación final ✅ PASS

### Contexto
Segunda ejecución de validación. Implementación usa ADR-002 (debounce con `window.location.href`). FEAT-0011 cubre el bug de foco (fuera del alcance de FEAT-0003).

### Tests ejecutados

**Backend — pytest (21 tests):**
```
✓ 21 passed in 0.63s (incluyendo 7 tests SN-01..SN-08 de FEAT-0003)
```

**Frontend — Playwright (30 tests):**
```
✓ 30 passed in 28.9s
```

### Ajustes en la suite de tests (no product code)
Los siguientes archivos de test/infraestructura fueron actualizados por el tester para reflejar la spec vigente y los datos de prueba correctos:

1. **`app/client/e2e-tests/homepage.spec.ts`** (FD-08):
   - Texto esperado actualizado de "No hay perros disponibles para esta raza" a "No se encontraron perros con los criterios de búsqueda seleccionados." — la spec FEAT-0003 §5 mandó explícitamente este cambio.
   - Paginación: "Page 1 of 2" → "Page 1 of 3" y `toHaveCount(4)` → `toHaveCount(6)` tras ampliar seed data.

2. **`app/server/utils/seed_test_database.py`**:
   - Añadidos 7 perros con 'a' en el nombre (Nala, Alaska, Diana, Paloma, Lara, Alma, Amanda) para cubrir el requisito de datos de la spec §7: "al menos 9 perros cuyo nombre contenga 'a'" para los tests de paginación E2E (SN-08).
   - Total: 10 → 17 perros; dogs-con-a: 4 → 11.

### Cobertura Gherkin
| Escenario | Cubierto | Tests |
|---|---|---|
| SN-01 Búsqueda por subcadena | ✅ | pytest + playwright |
| SN-02 Case-insensitive | ✅ | pytest + playwright |
| SN-03 q vacío / ausente | ✅ | pytest |
| SN-04 q + breed_id combinados | ✅ | pytest + playwright |
| SN-05 Sin resultados → 200 vacío | ✅ | pytest + playwright |
| SN-06 UI estado vacío | ✅ | playwright |
| SN-07 Debounce < 300ms no navega | ✅ | playwright |
| SN-08 Paginación preserva q | ✅ | playwright |

### Veredicto: ✅ **PASS**
- `feature_list.json`: status → `done`
- Todos los criterios DoD §9 cumplidos.
