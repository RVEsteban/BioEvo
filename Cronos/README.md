# Cronos Desktop

[![Monorepo: BioEvo](https://img.shields.io/badge/BioEvo-Monorepo_Project-38bdf8)](../README.md)
[![OS: Windows 10/11 x64](https://img.shields.io/badge/OS-Windows_10%2F11_x64-0078D6)](#matriz-de-compatibilidad)
[![Status: Development](https://img.shields.io/badge/Status-Scaffold_Only-orange.svg)](#hoja-de-ruta)

**Cronos Desktop** es un agente de diagnóstico, análisis y mantenimiento supervisado para Windows 10 y 11 (`x64`). Opera con separación estricta de privilegios, motor de riesgo determinista fuera del LLM y confirmación humana explícita (*human-in-the-loop*) antes de cualquier cambio en el sistema.

> **Estado actual:** estructura inicial del proyecto (`0%` de funcionalidad implementada). No ejecutar sobre entornos productivos.

## Principios de arquitectura y seguridad

- **Diagnóstico local primero:** colectores de solo lectura (`pdh`, `cim`, `nvidia-smi` opcional) sin privilegios administrativos ni modificaciones al SO.
- **Riesgo determinista fuera del modelo:** niveles `T0`–`T5` definidos en `src/cronos/risk/policy.yaml` y `allowlist.yaml`. El LLM propone planes estructurados; nunca ejecuta comandos libres ni decide su propio permiso.
- **Broker privilegiado aislado:** las acciones que requieren elevación pasan por un broker RPC JSON tipado sobre Named Pipe con ACL restringida (`ps/Cronos.Broker.psm1`). Sin `shell=True` ni texto libre al intérprete.
- **Reversibilidad:** snapshots fuera del repositorio (`%PROGRAMDATA%\Cronos\snapshots\`), journal SQLite *append-only* con hash-chain SHA-256 y ancla externa.
- **Privacidad antes de la nube:** cero telemetría saliente hacia el desarrollador. El soporte de LLM en nube (Venice AI) es opcional y todo contexto pasa primero por `src/cronos/privacy/redact.py`; el modo local funciona vía Ollama.

## Matriz de compatibilidad objetivo (`v1.0`)

| Variable | Soportado | No soportado en `v1.0` |
|---|---|---|
| **Arquitectura** | `x64` | `x86`, `ARM64` |
| **Sistema Operativo** | Windows 10 `22H2` (`x64`) y Windows 11 (`x64`) | Linux, macOS, Windows anteriores a 10 `22H2` |
| **Ediciones** | Home, Pro, Education, Enterprise, N/KN | Windows S Mode |
| **PowerShell** | Windows PowerShell `5.1` (preinstalado) | Dependencia obligatoria de PowerShell 7 |
| **GPU / LLM** | Con o sin GPU NVIDIA; Ollama o Venice AI opcionales | Dependencia de Media Foundation (ediciones N) |

## Distribución prevista

Empaquetado objetivo con **PyInstaller `--onedir`** e instalador **Inno Setup** (`CronosSetup-x.y.z.exe`), ubicando binarios y scripts del broker en `C:\Program Files\Cronos\`, datos de usuario en `%LOCALAPPDATA%\Cronos\` y snapshots en `%PROGRAMDATA%\Cronos\snapshots\`. El canal de voz local (PTT) se difiere a `v1.1` como módulo opcional.

## Hoja de ruta

- [ ] **Ola 0 — Base verificable:** `pyproject.toml`, `config.py` (`sys.frozen`), CI en verde, `approval`, `notify`, `0001_init.sql`.
- [ ] **Ola 1 — Journal:** SQLite *append-only*, hash-chain SHA-256 y ancla externa.
- [ ] **Ola 2 — Colectores T0 (`v0.0.x`):** `pdh`, `cim`, `smi` opcional y `cronos watch`.
- [ ] **Olas 3–4 — Privacidad y LLM (`v0.1-alpha`):** `redact.py`, Ollama y Venice AI en modo solo lectura.
- [ ] **Olas 5–6 — Motor de riesgo y Gate (`v0.2-alpha`):** clasificación `T0`–`T5`, FSM y `--dry-run`.
- [ ] **Olas 7–8 — Broker y Rollback (`v0.5-beta`):** Named Pipe RPC en Windows PowerShell `5.1`, snapshots y `cronos panic`.
- [ ] **Ola 9 — Operaciones T4/T5 (`v0.8-beta`):** `pnputil`, `DISM`, `sfc` y respaldo verificado.
- [ ] **Ola 11 — Release (`v1.0.0`):** `CronosSetup-x.y.z.exe` probado en máquinas limpias Windows 10/11 con checksums SHA-256 y atestación Sigstore.
- [ ] **Post-1.0 (`v1.1`):** voz local opcional por Push-To-Talk (`faster-whisper` / SAPI 5).

## Documentación técnica

Los documentos de diseño (`docs/threat-model.md`, `docs/build-order.md`, `docs/privacy.md`, `docs/risk-matrix.md`, `docs/runbook-rollback.md` y `docs/adr/`) se encuentran actualmente en construcción y se irán completando junto con cada ola.

## Advertencia

Cronos no es un antivirus ni sustituye copias de seguridad externas. Las propuestas generadas por modelos de lenguaje pueden contener errores y deben revisarse antes de aprobar cualquier operación sobre el sistema operativo.
