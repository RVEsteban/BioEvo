# Orden de construcción

Una ola = un PR a `main`. No se abre la ola N+1 con la N sin fusionar.
Cada ola tiene criterio de cierre verificable; sin él, no está terminada.

## Ola 0 — scaffold y costuras
- [ ] Estructura base en `BioEvo/Cronos/`, `.gitignore` ampliado, `pyproject.toml` y `cronos-ci.yml` en verde
- [ ] `core/approval.py` con `ApprovalChannel` + `TtyChannel` (crear en este PR)
- [ ] `core/notify.py` con `Notifier` + `ConsoleNotifier` (crear en este PR)
- [ ] `ApprovalRequest.speech_summary` generado de forma determinista desde campos tipados (nunca texto libre del LLM)
- [ ] `tools/schemas/.gitkeep` y `scripts/export_schemas.py --check`
- [ ] Migración `memory/migrations/0001_init.sql` con `origin` y `confidence`
**Cierre:** `cronos --version` funciona; un `ApprovalRequest` de prueba se imprime y se rechaza; CI verde.

## Ola 1 — journal
- [ ] `journal.py` append-only + hash-chain SHA-256 + ancla externa de cola (`%LOCALAPPDATA%\Cronos\journal.head`)
- [ ] Verificación de `PRAGMA integrity_check`, cadena y ancla al arranque
**Cierre:** alterar una fila o truncar el final del `.db` a mano se detecta y bloquea el arranque.

## Ola 2 — colectores T0
- [ ] `collect/local/{pdh,cim,smi,aggregate}.py`
- [ ] `fixtures/hw` con topologías 8+8+4, 16+4, 8+8
- [ ] `fixtures/smi` con spill de VRAM
**Cierre:** `cronos watch --session 10m` produce un agregado local sin tocar red ni requerir elevación.

## Ola 3 — privacidad y redacción (previa a cualquier llamada en nube)
- [ ] `privacy/{redact,tokens,routing}.py`
- [ ] Filtro obligatorio antes de todo payload saliente hacia APIs externas
- [ ] `llm/providers/ollama.py` para rutas marcadas como sensibles/locales
**Cierre:** tests automatizados confirman cero rutas de usuario, hostname, SID o seriales en payloads salientes.

## Ola 4 — cliente LLM
- [ ] `llm/providers/venice.py`, `llm/router.py`, `llm/validate.py`
- [ ] Prompts base (`system_planner.md`, `system_explainer.md`)
**Cierre:** sobre `fixtures/` redactados, produce un `Plan` válido contra el esquema JSON.

## Ola 5 — motor de riesgo
- [ ] `policy.yaml`, `allowlist.yaml`, `classify.py`, `signals.py`
- [ ] Suite golden inicial (30+ casos en `tests/risk/`, ampliable hacia 200 al crecer las reglas)
- [ ] Bloque `tests/security/prompt_injection/` con cadenas maliciosas en logs simulados
**Cierre:** `pytest -m risk` verde y estable entre refactors; un log malicioso no escala permisos.

## Ola 6 — gate
- [ ] `fsm.py` con transiciones ilegales que lanzan excepción
- [ ] `--dry-run` global
**Cierre:** ningún `tool_call` se ejecuta sin transición y decisión registradas en el journal.

## Ola 7 — broker RPC tipado (lado elevado)
- [ ] `ps/Cronos.Broker.psm1` instalado en ruta protegida (`C:\Program Files\Cronos\ps\`) con ACL al SID del usuario + `CurrentUserOnly`
- [ ] RPC JSON tipado hacia handlers fijos (sin re-serializar ni evaluar texto de PowerShell en runtime)
- [ ] `ps/guards/Assert-Ast.ps1` únicamente en CI (`cronos-ps-lint.yml`) y auditoría de scripts externos
- [ ] Un handler real (`win.service.restart`, alineado con `policy.yaml`) + `cronos-ps-lint.yml`
**Cierre:** acción T3 sobre servicio de prueba en Windows Sandbox (`ReadOnly=true`) con aprobación y postcondición verificada; payloads no tipados o fuera de allowlist rechazados.

## Ola 8 — rollback
- [ ] `rollback.py`, snapshots previos en `%PROGRAMDATA%\Cronos\snapshots\` (fuera de Git) y punto de restauración respetando el límite de frecuencia de Windows
- [ ] Comando `cronos panic` (detiene cola y muestra plan de reversión sin ejecutar mutaciones ciegas)
**Cierre:** fallo inyectado en T3 revierte desde snapshot y deja registro en el journal.

## Ola 9 — T4/T5
- [ ] Handlers tipados `pnputil`, `DISM`, verificación de snapshot/backup y plan manual obligatorio
**Cierre:** una operación T4 completa, con snapshot verificado y confirmación por palabra clave, en Sandbox.

## Ola 10 — voz (v1 conservadora)
- [ ] PTT local (`faster-whisper` multilingüe sin `.en`), gramática cerrada con `tool_id` canónico y `tts.py` SAPI local
- [ ] Semidúplex (sin barge-in hasta tener AEC); T3+ confirmado en teclado (sin voz en nube ni wake word en v1)
**Cierre:** consulta T0 por voz y propuesta T3 con lectura de vuelta y rechazo/confirmación en teclado; micrófono denegado degrada sin crashear.

## Ola 11 — release
- [ ] `build_release.ps1`, PyInstaller, checksums SHA-256, SBOM y GitHub Artifact Attestations (Sigstore)
- [ ] Firma Authenticode opcional cuando exista certificado
**Cierre:** instalable reproducible y verificable probado en máquina limpia.

## Nunca antes de su ola
tray, servicio Windows, auto-update, `vindex`, `compact`, multi-PC, `wake.py`, `asr_cloud.py`, `architecture.md` extenso.