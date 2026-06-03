# Spec — `FEAT-0002 Filtrar perros por raza`

> Generada por el **architect**. Consumida por developer y tester como única fuente de verdad.

---

## 1. Metadatos
- **ID:** FEAT-0002
- **Estado:** spec-ready
- **Autor (architect):** architect agent
- **Fecha:** 2026-06-03
- **Feature origen:** `feature_list.json` → entrada `FEAT-0002`

## 2. Contexto y motivación
La homepage actualmente lista todos los perros paginados sin capacidad de filtrado. Los usuarios que buscan una raza concreta deben paginar manualmente hasta encontrar lo que buscan. Esta feature añade un selector de raza que filtra el listado en tiempo real (recarga de página), reduciendo el esfuerzo de búsqueda. El backend ya expone `GET /api/breeds` (FEAT-0001) que provee los datos necesarios para poblar el selector.

## 3. Historia de usuario
> Como **usuario de Tailspin Shelter** quiero **filtrar el listado de perros por raza** para **encontrar más rápido un perro compatible con mis preferencias**.

## 4. Alcance
### Dentro del alcance
- Añadir query param opcional `breed_id` (entero) a `GET /api/dogs`.
- Validar que `breed_id`, si se proporciona, sea un entero válido; devolver 400 en caso contrario.
- Añadir `<select data-testid="breed-filter">` en la homepage (`index.astro`) poblado desde `GET /api/breeds`.
- Al cambiar la selección del `<select>`, navegar a `/?breed_id=<id>&page=1` (recarga completa, coherente con la paginación existente).
- Cuando la lista filtrada está vacía, mostrar "No hay perros disponibles para esta raza" en lugar del mensaje genérico.
- La opción "Todas las razas" (valor vacío `""`) navega a `/?page=1` restaurando el listado completo.
- Pasar `isFiltered: boolean` como prop a `DogList.astro` para condicionar el mensaje del estado vacío.

### Fuera del alcance
- Cambios en los modelos `Dog` o `Breed` de SQLAlchemy.
- Modificaciones a `GET /api/breeds`.
- Filtro combinado con búsqueda por nombre (FEAT-0003).
- Filtro por estado de adopción (FEAT-0004).
- Paginación de razas en el selector.

## 5. Diseño técnico

### Componentes afectados
- **Backend** (`app/server/app.py`): función `get_dogs()` — añadir filtro por `breed_id` sobre la query existente.
- **Frontend** (`app/client/src/pages/index.astro`): leer `breed_id` de la URL, pasarlo al fetch, poblar el `<select>`, añadir lógica de navegación al cambiar selección.
- **Frontend** (`app/client/src/components/DogList.astro`): añadir prop `isFiltered: boolean` para condicionar el texto del estado vacío.
- **Modelos / BBDD**: sin cambios.

### Contratos (API)

#### `GET /api/dogs` — con filtro de raza

```http
GET /api/dogs?breed_id=3&page=1&per_page=6
```

**Query params:**

| Parámetro  | Tipo   | Requerido | Descripción                                              |
|------------|--------|-----------|----------------------------------------------------------|
| `breed_id` | int    | No        | ID de raza. Si se omite, devuelve todos los perros.      |
| `page`     | int    | No        | Número de página (≥ 1). Defecto: 1.                      |
| `per_page` | int    | No        | Tamaño de página (1-100). Defecto: 6.                    |

**200 OK** (con o sin filtro):
```json
{
  "dogs": [
    { "id": 1, "name": "Buddy", "breed": "Golden Retriever" }
  ],
  "page": 1,
  "per_page": 6,
  "total": 1,
  "total_pages": 1
}
```

**200 OK** (raza sin perros):
```json
{
  "dogs": [],
  "page": 1,
  "per_page": 6,
  "total": 0,
  "total_pages": 1
}
```

**400 Bad Request** (`breed_id` no es entero válido):
```json
{ "error": "breed_id must be a valid integer" }
```

#### Lógica de filtrado en `get_dogs()` (pseudocódigo):
```python
breed_id_raw = request.args.get('breed_id')
if breed_id_raw is not None:
    try:
        breed_id = int(breed_id_raw)
    except ValueError:
        return jsonify({"error": "breed_id must be a valid integer"}), 400
    query = query.filter(Dog.breed_id == breed_id)
# resto de paginación sin cambios
```

### Diseño del componente frontend

#### `index.astro` — cambios

1. **Fetch adicional** a `GET /api/breeds` en el bloque frontmatter (SSR) para poblar el selector.
2. **Lectura de `breed_id`** desde `Astro.url.searchParams.get('breed_id')` — puede ser `null`.
3. **Fetch de perros** actualizado: `GET /api/dogs?page=<p>&per_page=6[&breed_id=<id>]`.
4. **Selector de raza** (markup):
```html
<select data-testid="breed-filter" id="breed-filter">
  <option value="">Todas las razas</option>
  <!-- una <option> por raza desde /api/breeds -->
</select>
```
5. **Script de navegación** (inline `<script>` cliente):
```js
const sel = document.getElementById('breed-filter');
sel.addEventListener('change', () => {
  const url = new URL(window.location.href);
  if (sel.value) {
    url.searchParams.set('breed_id', sel.value);
  } else {
    url.searchParams.delete('breed_id');
  }
  url.searchParams.set('page', '1');
  window.location.href = url.toString();
});
```
6. **Valor preseleccionado**: el `<option>` cuyo `value` coincida con el `breed_id` actual de la URL debe tener `selected`.
7. **Prop a DogList**: `<DogList dogs={dogs} isFiltered={!!currentBreedId} />`.

#### `DogList.astro` — cambios

- Nueva prop: `isFiltered?: boolean` (defecto `false`).
- Mensaje del estado vacío condicional:
  - Si `isFiltered` → `"No hay perros disponibles para esta raza"`
  - Si no → `"No dogs available at the moment."` (comportamiento actual)
- El `data-testid="empty-state"` se conserva en ambos casos.

### Diagrama de flujo

```mermaid
sequenceDiagram
  participant U as Usuario
  participant A as Astro SSR
  participant F as Flask API

  U->>A: GET /?breed_id=3
  A->>F: GET /api/breeds
  F-->>A: [{id,name,dog_count}]
  A->>F: GET /api/dogs?breed_id=3&page=1&per_page=6
  F-->>A: {dogs:[...], total:N}
  A-->>U: HTML con selector (breed=3 selected) + lista filtrada

  U->>U: Cambia <select> → JS navega a /?breed_id=5&page=1
  Note over U,A: nueva petición SSR
```

## 6. Criterios de aceptación (Gherkin)

```gherkin
Feature: Filtrar perros por raza

  Background:
    Given la base de datos contiene razas: Golden Retriever (id=1, 3 perros), Husky (id=2, 0 perros)
    And el servidor Flask está en ejecución

  Scenario: FD-01 — Filtro activo devuelve solo perros de la raza solicitada
    Given la BD tiene 3 perros con breed_id=1 y 2 perros con breed_id=3
    When  se realiza GET /api/dogs?breed_id=1
    Then  la respuesta es 200 OK
    And   el campo "dogs" contiene exactamente los 3 perros con breed_id=1
    And   ningún perro de otra raza aparece en "dogs"

  Scenario: FD-02 — Raza válida sin perros devuelve lista vacía con 200
    Given la BD no tiene perros con breed_id=2
    When  se realiza GET /api/dogs?breed_id=2
    Then  la respuesta es 200 OK
    And   el campo "dogs" es un array vacío []
    And   "total" es 0

  Scenario: FD-03 — breed_id no entero devuelve 400
    When  se realiza GET /api/dogs?breed_id=abc
    Then  la respuesta es 400 Bad Request
    And   el cuerpo JSON contiene { "error": "breed_id must be a valid integer" }

  Scenario: FD-04 — Sin breed_id devuelve todos los perros (comportamiento existente)
    Given la BD tiene N perros en total
    When  se realiza GET /api/dogs (sin breed_id)
    Then  la respuesta es 200 OK
    And   "total" es N
    And   la paginación (page, per_page, total_pages) está presente

  Scenario: FD-05 — Paginación funciona con filtro activo
    Given la BD tiene 8 perros con breed_id=1
    When  se realiza GET /api/dogs?breed_id=1&page=2&per_page=6
    Then  la respuesta es 200 OK
    And   el campo "dogs" contiene 2 perros
    And   "page" es 2
    And   "total" es 8
    And   "total_pages" es 2

  Scenario: FD-06 — Selector de raza se puebla desde /api/breeds
    When  el usuario abre la homepage "/"
    Then  el selector con data-testid="breed-filter" es visible
    And   contiene una opción "Todas las razas" con value=""
    And   contiene una opción por cada raza devuelta por GET /api/breeds

  Scenario: FD-07 — Al seleccionar una raza el listado se filtra
    Given el usuario está en la homepage "/"
    And   selecciona la raza "Golden Retriever" (breed_id=1) en el selector
    When  la página recarga con ?breed_id=1
    Then  la opción "Golden Retriever" aparece seleccionada en el selector
    And   solo se muestran perros cuya raza es "Golden Retriever" en data-testid="dog-list"

  Scenario: FD-08 — Raza sin perros muestra mensaje de estado vacío localizado
    Given el usuario está en la homepage "/"
    And   selecciona la raza "Husky" (id=2, 0 perros asociados) en el selector
    When  la página recarga con ?breed_id=2
    Then  data-testid="dog-list" no es visible
    And   data-testid="empty-state" es visible
    And   el texto del empty-state es "No hay perros disponibles para esta raza"
```

## 7. Plan de pruebas (input para el tester)

### Unit / integración — pytest (`app/server/test_app.py`)

| Caso | Descripción | Mock necesario |
|------|-------------|----------------|
| T-01 | `GET /api/dogs?breed_id=1` → 200, solo perros breed_id=1 | `db.session.query` con `filter` aplicado |
| T-02 | `GET /api/dogs?breed_id=99` (sin perros) → 200, lista vacía | `db.session.query` devuelve [] |
| T-03 | `GET /api/dogs?breed_id=abc` → 400, cuerpo con `"error"` | sin mock de BD (error antes de query) |
| T-04 | `GET /api/dogs` (sin breed_id) → 200, comportamiento existente intacto | `db.session.query` sin filtro extra |
| T-05 | `GET /api/dogs?breed_id=1&page=2&per_page=6` → paginación correcta | `db.session.query` con offset/limit |

**Patrón de mock** a seguir: usar `_setup_query_mock` y `_create_mock_dog` ya presentes en `test_app.py`. Para T-01, añadir aserto sobre que `filter` fue invocado con el `breed_id` correcto.

### E2E — Playwright (`app/client/e2e-tests/homepage.spec.ts`)

| Caso | Descripción | Selector |
|------|-------------|----------|
| E-01 | Selector visible en homepage | `data-testid="breed-filter"` |
| E-02 | Selector contiene opción "Todas las razas" | `option[value=""]` dentro de `#breed-filter` |
| E-03 | Seleccionar raza filtra la lista (solo perros de esa raza visibles) | `data-testid="dog-breed"` |
| E-04 | Seleccionar raza sin perros muestra mensaje localizado | `data-testid="empty-state"` con texto "No hay perros disponibles para esta raza" |
| E-05 | Seleccionar "Todas las razas" restaura el listado completo | `data-testid="dog-list"` con count > 0 |

### Datos de prueba
- La base de datos de test ya contiene al menos una raza con perros (Golden Retriever) y puede necesitar una raza sin perros (Husky con 0 perros) para E-04.
- Usar `seed_test_database.py` o fixtures en pytest según el patrón existente.

## 8. Riesgos y decisiones

| Decisión | Alternativas | Justificación |
|---|---|---|
| Recarga completa de página al cambiar el selector (URL navigation) | Fetch AJAX + re-render parcial del DOM | Coherente con la paginación existente (links `<a href="?page=N">`); sin necesidad de islands/framework JS adicional en Astro. |
| `breed_id` inválido → 400 antes de consultar la BD | Ignorar y devolver todos | La especificación de la feature requiere feedback explícito al cliente ante entrada mal formada. |
| Lista vacía con filtro activo → 200 con `dogs: []` (no 404) | 404 Not Found | Un filtro sin resultados no es un error; 404 implicaría que el recurso no existe. |
| Nuevo prop `isFiltered` en `DogList.astro` | Cambiar el mensaje global | Preserva el comportamiento de estado vacío existente (sin filtro) y añade el mensaje localizado solo cuando hay filtro activo. |
| `breed_id=0` o negativo: tratado como entero válido (sin resultados) | Devolver 400 | La spec no distingue IDs semánticamente inválidos; la validación de existencia de raza queda fuera del alcance de esta feature. |

## 9. Definition of Done
- [ ] `GET /api/dogs?breed_id=<int>` filtra correctamente por raza.
- [ ] `GET /api/dogs?breed_id=abc` devuelve 400 con mensaje de error.
- [ ] `GET /api/dogs` (sin breed_id) conserva el comportamiento previo.
- [ ] Homepage muestra `<select data-testid="breed-filter">` poblado desde `/api/breeds`.
- [ ] Al cambiar el selector la URL se actualiza con `breed_id` y la lista se filtra.
- [ ] Estado vacío con filtro activo muestra "No hay perros disponibles para esta raza".
- [ ] Opción "Todas las razas" restaura el listado sin filtro.
- [ ] Tests unitarios verdes (`pytest`): casos T-01..T-05.
- [ ] Tests E2E verdes (`playwright test`): casos E-01..E-05.
- [ ] Entrada en `memory/FEAT-0002/` con resumen de cambios.
- [ ] Estado en `feature_list.json` = `done`.
