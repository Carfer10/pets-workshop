# SKILL — pytest-unit

> Patrón de tests unitarios del backend Flask (`app/server/test_app.py`).

## Convenciones
- Framework: **`unittest` + `unittest.mock`**, ejecutado con `pytest`.
- Una clase `TestApp(unittest.TestCase)` agrupa tests del módulo.
- **Test client de Flask** en `setUp` con `app.test_client()` y `TESTING = True`.
- **Mockear `app.db.session.query`** con `@patch` para aislar de la BBDD.
- Helpers privados con prefijo `_` para crear mocks reutilizables (`_create_mock_dog`, `_setup_query_mock`).
- Nombres de test: `test_<endpoint>_<caso>` (`test_get_dogs_success`, `test_get_dog_not_found`).
- Aserciones sobre `response.status_code` y `json.loads(response.data)`.

## Cómo derivar tests desde la spec
Por cada `Scenario` Gherkin de §6:
1. Identificar endpoint y verbo.
2. Identificar precondiciones → setup de mocks.
3. Identificar acción → llamada a `self.app.<verb>('/api/...')`.
4. Identificar resultado → asserts sobre status + payload.

## Esqueleto
```python
@patch('app.db.session.query')
def test_get_dogs_filtered_by_breed(self, mock_query):
    # Arrange
    dog = self._create_mock_dog(1, "Buddy", "Labrador")
    self._setup_query_mock(mock_query, [dog])

    # Act
    response = self.app.get('/api/dogs?breed_id=1')

    # Assert
    self.assertEqual(response.status_code, 200)
    data = json.loads(response.data)
    self.assertEqual(len(data['dogs']), 1)
    self.assertEqual(data['dogs'][0]['breed'], 'Labrador')
```

## Comando
```powershell
cd app/server; python -m pytest -q
```

## Anti-patrones
- Tocar la BBDD real en unit tests.
- Tests que dependen del orden de ejecución.
- Asserts sobre mensajes en español si el endpoint responde en inglés (o viceversa) — usar lo que dicta la spec.
