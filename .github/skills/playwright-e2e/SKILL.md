# SKILL — playwright-e2e

> Patrón de tests E2E del cliente Astro (`app/client/e2e-tests/`).

## Convenciones
- Framework: **`@playwright/test`**.
- Config en `app/client/playwright.config.ts`. No modificar sin spec.
- Un archivo por área funcional: `homepage.spec.ts`, `dog-details.spec.ts`, `api-integration.spec.ts`, `about.spec.ts`.
- Agrupar con `test.describe('<área>', () => { ... })`.
- **Selectores por `data-testid`** vía `page.getByTestId(...)`. Prohibido seleccionar por clase CSS o texto frágil.
- TestIds ya en uso: `dog-card`, `dog-name`, `dog-breed`, `dog-details`, `dog-age`, `dog-gender`, `dog-status`, `error-message`. Reutilizar antes de inventar.
- Navegación con `page.goto('/...')` (baseURL en config).
- Asserts con `expect(locator).toHaveText(...)`, `toContainText(...)`, `toBeVisible()`, `toHaveCount(n)`.

## Cómo derivar tests desde la spec
Por cada `Scenario` Gherkin que implique UI:
1. `Given` → `await page.goto('/ruta')` y precondiciones de datos.
2. `When` → interacciones (`click`, `fill`, `selectOption`).
3. `Then` → asserts con `expect(getByTestId(...))`.

## Esqueleto
```ts
import { test, expect } from '@playwright/test';

test.describe('Filter dogs by breed', () => {
  test('shows only dogs of selected breed', async ({ page }) => {
    await page.goto('/');
    await page.getByTestId('breed-filter').selectOption({ label: 'Labrador' });

    const cards = page.getByTestId('dog-card');
    await expect(cards).toHaveCount(2);
    await expect(page.getByTestId('dog-breed').first()).toHaveText('Labrador');
  });
});
```

## Comandos
```powershell
cd app/client
npx playwright install      # primera vez
npx playwright test         # toda la suite
npx playwright test homepage.spec.ts
npx playwright test --ui    # modo interactivo
```

## Anti-patrones
- `page.waitForTimeout(N)` — usar locators con auto-wait.
- Selectores acoplados al markup (`page.locator('div.card > h2')`).
- Tests que dependen de datos no controlados (usar seed del repo).
