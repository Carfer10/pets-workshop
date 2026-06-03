# SKILL — astro-frontend

> Convenciones del cliente Astro + TypeScript (`app/client/`).

## Layout
```
app/client/
  astro.config.mjs
  package.json
  tsconfig.json
  src/
    components/        # *.astro
    layouts/Layout.astro
    pages/
      index.astro
      about.astro
      dog/[id].astro   # ruta dinámica
  public/
  e2e-tests/           # Playwright (ver skill playwright-e2e)
```

## Reglas
- **Componentes en `src/components/*.astro`**, una responsabilidad por componente.
- **Páginas en `src/pages/`** siguiendo file-based routing de Astro.
- **Llamadas a API** desde el frontmatter (`---`) del componente/página vía `fetch` server-side cuando sea posible.
- **URL del backend** configurable vía variable de entorno (`import.meta.env.PUBLIC_API_URL` o equivalente ya en uso). Nunca hardcodear `http://localhost:5000`.
- **`data-testid`** obligatorios en elementos que los E2E ya consultan: `dog-card`, `dog-name`, `dog-breed`, `dog-details`, `dog-age`, `dog-gender`, `dog-status`, `error-message`. Reutilizar el patrón antes de inventar nuevos.
- **TypeScript estricto** — respetar `tsconfig.json`.
- **Sin frameworks UI extra** (React, Vue, etc.) sin spec explícita.

## Comandos
```powershell
cd app/client
npm install
npm run dev      # dev server
npm run build    # build de producción
```

## Patrón de página/componente que consume API
```astro
---
const apiUrl = import.meta.env.PUBLIC_API_URL ?? 'http://localhost:5100';
const res = await fetch(`${apiUrl}/api/dogs`);
const data = await res.json();
---
<ul>
  {data.dogs.map((d) => (
    <li data-testid="dog-card">
      <span data-testid="dog-name">{d.name}</span>
      <span data-testid="dog-breed">{d.breed}</span>
    </li>
  ))}
</ul>
```
