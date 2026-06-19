# Spec — `FEAT-0003 Buscar perros por nombre`

> Generada por el **architect**. Consumida por developer y tester como única fuente de verdad.

---

## 1. Metadatos
- **ID:** FEAT-0003
- **Estado:** spec-ready
- **Autor (architect):** architect agent
- **Fecha:** 2026-06-18
- **Feature origen:** `feature_list.json` → entrada `FEAT-0003`

## 2. Contexto y motivación
Con FEAT-0002 el usuario puede filtrar por raza, pero no puede buscar un perro concreto por nombre sin paginar manualmente toda la lista. Esta feature añade un campo de búsqueda textual en la homepage que filtra el listado en tiempo real (con debounce) al escribir parte del nombre del perro. El filtro es compatible con el selector de raza existente, lo que permite combinar ambos criterios.

## 3. Historia de usuario
> Como **usuario de Tailspin Shelter** quiero **buscar perros escribiendo parte de su nombre** para **localizar uno concreto rápidamente sin tener que paginar toda la lista**.

## 4. Alcance

### Dentro del alcance
- Añadir query param opcional `q` (string) a `GET /api/dogs` con coincidencia parcial case-insensitive sobre `Dog.name`.
- `q` vacío o ausente equivale a sin filtro de nombre (comportamiento idéntico al actual).
- El backend combina `q` con `breed_id` si ambos están presentes (AND lógico).
- Añadir `<input type="search" data-testid="search-input">` en `index.astro` (homepage).
- El input aplica un debounce de ~300 ms antes de navegar a la URL actualizada.
- Al navegar, el parámetro `page` se resetea a 1.
- Los links de paginación preservan `q` (y `breed_id`) en la URL.
- Cuando la lista filtrada está vacía con `q` activo, el mensaje del estado vacío en `DogList.astro` se actualiza para ser genérico y aplicable tanto a búsqueda por nombre como a filtro de raza.
- Autocompletado o sugerencias mientras se escribe.

### Fuera del alcance
- Cambios en los modelos `Dog` o `Breed` de SQLAlchemy.
- Búsqueda sobre campos distintos de `Dog.name` (breed, description, etc.).
- Filtro por estado de adopción (FEAT-0004).
- Ordenación del listado (FEAT-0005).
- Búsqueda en la página de detalle del perro (`/dog/[id].astro`).

## 5. Diseño técnico

### Componentes afectados
- **Backend** (`app/server/app.py`): función `get_dogs()` — añadir filtro por `q` sobre `Dog.name` mediante `ilike`.
- **Frontend** (`app/client/src/pages/index.astro`): leer `q` de la URL, incluirlo en el fetch, añadir el input de búsqueda y el script de debounce, y actualizar los links de paginación.
- **Frontend** (`app/client/src/components/DogList.astro`): actualizar el mensaje del estado vacío para que sea genérico (aplica a búsqueda y a filtro de raza).
- **Modelos / BBDD**: sin cambios.

### Contratos (API)

#### `GET /api/dogs` — con búsqueda por nombre

```http
GET /api/dogs?q=budd&page=1&per_page=6
```

**Query params:**

| Parámetro  | Tipo   | Requerido | Descripción                                                                            |
|------------|--------|-----------|----------------------------------------------------------------------------------------|
| `q`        | string | No        | Texto de búsqueda. Coincidencia parcial (`%q%`) case-insensitive sobre `Dog.name`. Si se omite o es cadena vacía, no filtra por nombre. Máximo 100 caracteres (exceso se trunca silenciosamente o se ignora). |
| `breed_id` | int    | No        | ID de raza (FEAT-0002). Compatible con `q` (AND lógico).                               |
| `page`     | int    | No        | Número de página (≥ 1). Defecto: 1.                                                    |
| `per_page` | int    | No        | Tamaño de página (1–100). Defecto: 6.                                                  |

**200 OK** — resultados encontrados:
```json
{
  "dogs": [
    { "id": 3, "name": "Buddy", "breed": "Golden Retriever" }
  ],
  "page": 1,
  "per_page": 6,
  "total": 1,
  "total_pages": 1
}
```

**200 OK** — sin resultados:
```json
{
  "dogs": [],
  "page": 1,
  "per_page": 6,
  "total": 0,
  "total_pages": 1
}
```

> No se introduce ningún código de error nuevo para `q`. Cualquier valor de `q` se trata como texto de búsqueda; si no hay coincidencias, se responde `200` con lista vacía.

#### Lógica de filtrado en `get_dogs()` (pseudocódigo):

```python
# Después del filtro breed_id existente:
q = request.args.get('q', '').strip()
if q:
    query = query.filter(Dog.name.ilike(f'%{q}%'))
```

> `ilike` en SQLAlchemy genera `LOWER(name) LIKE LOWER(pattern)`, garantizando case-insensitivity independientemente del collation de SQLite.

### Diseño del componente frontend

#### `index.astro` — cambios

1. **Leer `q` de la URL** en el bloque frontmatter (SSR):
   ```ts
   const currentQ = Astro.url.searchParams.get('q') || '';
   ```

2. **Fetch de perros actualizado**: incluir `q` cuando no esté vacío:
   ```ts
   const dogsUrl = `${API_SERVER_URL}/api/dogs?page=${currentPage}&per_page=${PAGE_SIZE}`
     + (currentBreedId ? `&breed_id=${currentBreedId}` : '')
     + (currentQ      ? `&q=${encodeURIComponent(currentQ)}` : '');
   ```

3. **Input de búsqueda** (markup, antes o después del `<select>` de raza):
   ```html
   <input
     type="search"
     id="search-input"
     data-testid="search-input"
     placeholder="Buscar por nombre…"
     value={currentQ}
     class="bg-slate-800 border border-slate-700 text-slate-300 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500"
   />
   ```

4. **Script de debounce** (inline `<script>` cliente, junto al script del selector de raza) — **ADR-002 vigente**:
   ```js
   // Debounce 300 ms — navega con window.location.href (SSR reload, consistente con el selector de raza)
   const searchInput = document.getElementById('search-input');
   if (searchInput) {
     let debounceTimer;
     searchInput.addEventListener('input', () => {
       clearTimeout(debounceTimer);
       debounceTimer = setTimeout(() => {
         const url = new URL(window.location.href);
         const value = searchInput.value.trim();
         if (value) {
           url.searchParams.set('q', value);
         } else {
           url.searchParams.delete('q');
         }
         url.searchParams.set('page', '1');
         window.location.href = url.toString();
       }, 300);
     });
   }
   ```

   > **Nota:** ADR-004 (fetch dinámico + `history.replaceState`) fue descartada por incompatibilidad con la arquitectura SSR de Astro (ver `memory/FEAT-0003/decisions.md` — ADR-005). El bug de pérdida de foco del input se trata en FEAT-0011.

6. **Links de paginación actualizados**: cada link `← Previous` / `Next →` debe incluir `q` en la URL cuando esté presente:
   ```ts
   const qParam = currentQ ? `&q=${encodeURIComponent(currentQ)}` : '';
   // Ejemplo link anterior:
   // href={`/?page=${page - 1}${currentBreedId ? `&breed_id=${currentBreedId}` : ''}${qParam}`}
   ```

7. **Prop a DogList**: extender `isFiltered` para que sea `true` cuando haya `q` o `breed_id` activos:
   ```ts
   <DogList dogs={dogs} isFiltered={!!(currentBreedId || currentQ)} />
   ```

#### `DogList.astro` — cambios

- El mensaje del estado vacío cuando `isFiltered=true` se actualiza para ser genérico y cubrir tanto búsqueda por nombre como filtro de raza:
  - **Antes (FEAT-0002):** `'No hay perros disponibles para esta raza'`
  - **Después (FEAT-0003):** `'No se encontraron perros con los criterios de búsqueda seleccionados.'`
- El `data-testid="empty-state"` se conserva.
- La prop `isFiltered?: boolean` (defecto `false`) no cambia su firma.

### Diagrama de flujo

```mermaid
sequenceDiagram
  participant U as Usuario
  participant A as Astro SSR
  participant F as Flask API

  U->>A: GET /?q=budd&breed_id=1
  A->>F: GET /api/breeds
  F-->>A: [{id,name,dog_count}]
  A->>F: GET /api/dogs?q=budd&breed_id=1&page=1&per_page=6
  F-->>A: {dogs:[{id:3,name:"Buddy",breed:"Golden Retriever"}], total:1}
  A-->>U: HTML con input (value="budd") + selector (breed=1) + lista filtrada

  U->>U: Escribe "max" en el input
  Note over U: debounce 300ms
  U->>U: JS navega a /?q=max&breed_id=1&page=1
  Note over U,A: nueva petición SSR
```

## 6. Criterios de aceptación (Gherkin)

```gherkin
Feature: Buscar perros por nombre

  Background:
    Given la base de datos contiene:
      | id | name    | breed_id |
      | 1  | Buddy   | 1        |
      | 2  | Max     | 1        |
      | 3  | Bella   | 2        |
      | 4  | Budweiser | 2      |
    And el servidor Flask está en ejecución

  Scenario: SN-01 — Búsqueda básica por subcadena devuelve coincidencias parciales
    When  se realiza GET /api/dogs?q=bud
    Then  la respuesta es 200 OK
    And   el campo "dogs" contiene exactamente los perros con id=1 (Buddy) y id=4 (Budweiser)
    And   el perro con id=2 (Max) y id=3 (Bella) no aparecen en "dogs"
    And   "total" es 2

  Scenario: SN-02 — Búsqueda es case-insensitive
    When  se realiza GET /api/dogs?q=BUDDY
    Then  la respuesta es 200 OK
    And   el campo "dogs" contiene exactamente el perro con id=1 (Buddy)
    And   "total" es 1

  Scenario: SN-03 — q vacío o ausente devuelve todos los perros (sin filtro de nombre)
    When  se realiza GET /api/dogs (sin parámetro q)
    Then  la respuesta es 200 OK
    And   "total" es 4
    And   la paginación (page, per_page, total_pages) está presente

  Scenario: SN-04 — Búsqueda combinada con breed_id aplica ambos filtros (AND)
    When  se realiza GET /api/dogs?q=bud&breed_id=1
    Then  la respuesta es 200 OK
    And   el campo "dogs" contiene exactamente el perro con id=1 (Buddy)
    And   el perro id=4 (Budweiser, breed_id=2) no aparece en "dogs"
    And   "total" es 1

  Scenario: SN-05 — Búsqueda sin resultados devuelve 200 con lista vacía
    When  se realiza GET /api/dogs?q=zzznomatch
    Then  la respuesta es 200 OK
    And   el campo "dogs" es un array vacío []
    And   "total" es 0
    And   "total_pages" es 1

  Scenario: SN-06 — UI muestra mensaje de estado vacío cuando la búsqueda no produce resultados
    Given el usuario está en la homepage (/)
    When  el usuario escribe "zzznomatch" en el input data-testid="search-input"
    And   espera al menos 300 ms (debounce)
    Then  la página navega a /?q=zzznomatch&page=1
    And   el elemento data-testid="empty-state" es visible
    And   el elemento data-testid="dog-list" no existe en el DOM

  Scenario: SN-07 — Debounce: navegación no ocurre antes de 300 ms
    Given el usuario está en la homepage (/)
    When  el usuario escribe "bud" en el input data-testid="search-input"
    And   espera menos de 300 ms
    Then  la URL no ha cambiado

  Scenario: SN-08 — Paginación preserva el parámetro q en los links
    Given la base de datos contiene 9 perros cuyo nombre contiene "a"
    When  el usuario está en /?q=a&page=1&per_page=6
    Then  el link data-testid="pagination-next" apunta a /?page=2&q=a
    And   el link data-testid="pagination-prev" no es navegable (página 1)
```

## 7. Plan de pruebas (input para el tester)

### Unit (pytest) — `app/server/test_app.py`

| Caso                              | Endpoint                                  | Aserción                                                    |
|-----------------------------------|-------------------------------------------|-------------------------------------------------------------|
| Búsqueda por subcadena minúscula  | `GET /api/dogs?q=bud`                     | `len(dogs) == 2`, nombres contienen "bud" (case-insensitive)|
| Búsqueda case-insensitive         | `GET /api/dogs?q=BELLA`                   | `len(dogs) == 1`, `dogs[0].name == "Bella"`                 |
| q vacío                           | `GET /api/dogs?q=`                        | Misma respuesta que sin `q`; `total == N` (todos)           |
| Sin parámetro q                   | `GET /api/dogs`                           | `total == N` (comportamiento pre-existente)                 |
| q + breed_id combinados           | `GET /api/dogs?q=bud&breed_id=1`          | Solo perros de raza 1 que contengan "bud"                   |
| q sin coincidencias               | `GET /api/dogs?q=zzznomatch`              | `dogs == []`, `total == 0`, status 200                      |
| q con paginación                  | `GET /api/dogs?q=a&page=2&per_page=3`    | Perros correctos de la segunda página                       |

### E2E (Playwright) — `app/client/e2e-tests/`

| Caso                                           | Selector / acción                                                  | Aserción                                                           |
|------------------------------------------------|--------------------------------------------------------------------|--------------------------------------------------------------------|
| Input de búsqueda existe en la homepage        | `page.getByTestId('search-input')`                                | Visible en la página principal                                     |
| Búsqueda muestra resultados filtrados          | Escribe "Max" → espera 400 ms                                      | `dog-list` visible, cards contienen "Max"                         |
| Estado vacío con búsqueda sin resultados       | Escribe "zzznomatch" → espera 400 ms                               | `empty-state` visible, `dog-list` ausente                          |
| Combinación búsqueda + filtro de raza          | Selecciona raza 1 + escribe "bud"                                  | Solo "Buddy" aparece                                               |
| Limpiar búsqueda restaura el listado completo  | Borra el input → espera 400 ms                                     | `dog-list` visible, `total` vuelve al valor inicial               |
| Paginación preserva q                          | Navega a siguiente página con q activo                             | URL contiene `q=...`, cards siguen filtradas                       |

### Datos de prueba
- Fixture pytest: al menos 4 perros con nombres variados: "Buddy", "Max", "Bella", "Budweiser" (dos con "bud" para probar coincidencia parcial), distribuidos en al menos 2 razas.
- Para el escenario de paginación E2E: al menos 9 perros cuyo nombre contenga "a".

## 8. Riesgos y decisiones

| Decisión | Alternativas | Justificación |
|---|---|---|
| Usar `Dog.name.ilike(f'%{q}%')` en SQLAlchemy | `func.lower(Dog.name).contains(q.lower())` | `ilike` es idiomático en SQLAlchemy y portátil entre SQLite y PostgreSQL; genera consulta parametrizada previniendo inyección SQL. |
| Debounce en cliente (300 ms) con **`window.location.href`** (SSR reload) — **ADR-002** (vigente; ADR-004 CANCELLED — ver `memory/FEAT-0003/decisions.md`) | Fetch dinámico + `history.replaceState` (ADR-004, descartada) | Consistente con la arquitectura SSR de Astro y con el selector de raza (FEAT-0002). ADR-004 fue descartada por incompatibilidad con SSR: el script cliente no podía invocar funciones asíncronas de forma fiable y la lógica de renderizado DOM duplicaba la lógica SSR. El bug de pérdida de foco se trata en FEAT-0011 (feature dedicada). |
| `isFiltered` genérico para búsqueda y filtro de raza | Prop separada `isSearched` | Mantiene la interfaz mínima de `DogList`; el mensaje ya se actualiza para ser neutro. |
| Actualizar mensaje de estado vacío en `DogList.astro` | Mantener el mensaje específico de raza | El mensaje "No hay perros disponibles para esta raza" es incorrecto cuando el filtro activo es `q`, no `breed_id`. |
| No introducir código de error para `q` inválido | 400 si `q` supera N caracteres | Cualquier string es búsqueda válida; la cota de 100 caracteres es defensiva y puede aplicarse sin error visible (trim/ignore). |

## 9. Definition of Done
- [ ] `GET /api/dogs?q=<texto>` filtra por coincidencia parcial case-insensitive en `Dog.name`.
- [ ] `q` y `breed_id` combinados aplican ambos filtros simultáneamente (AND).
- [ ] Input `data-testid="search-input"` presente en la homepage con debounce de ~300 ms.
- [ ] Los links de paginación preservan `q` (y `breed_id`) en la URL.
- [ ] Mensaje de estado vacío en `DogList.astro` actualizado y genérico.
- [ ] Implementación cumple todos los escenarios Gherkin SN-01 a SN-08.
- [ ] Tests unitarios verdes (`pytest`).
- [ ] Tests E2E verdes (`playwright test`).
- [ ] Entrada en `memory/FEAT-0003/00-history.md` con resumen de cambios.
- [ ] Estado en `feature_list.json` = `done` (tras validación del tester).
