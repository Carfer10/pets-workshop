# `memory/` — Historial de cambios por feature

Estructura:

```
memory/
  FEAT-XXXX/
    00-history.md      # log cronológico append-only
    decisions.md       # ADRs cortos (decisiones que se desvían de la spec)
    artifacts/         # outputs auxiliares (diffs, capturas, logs de test)
```

Convención del log (`00-history.md`):

```
## YYYY-MM-DD HH:MM — <agent> — <acción>
- Resumen breve (1-3 líneas)
- Archivos tocados: app/server/app.py, app/client/src/...
- Resultado: ok | bloqueado | pendiente-revisión
- Referencias: commit <sha>, spec §<sección>
```

Reglas:
- **Append-only.** Nunca se reescribe historia.
- Cada agente añade una entrada al **empezar** y al **terminar** su intervención.
- Si una decisión modifica la spec, se registra también en `decisions.md` y el architect actualiza la spec.
