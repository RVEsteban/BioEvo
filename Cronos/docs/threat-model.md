# Modelo de amenaza — CRONOS DESKTOP

Alcance: broker RPC, política de riesgo, journal, ingesta de datos no confiables, cadena de aprobación.
Fuera de alcance: compromiso del kernel, firmware malicioso, atacante con privilegios de administrador ya establecidos.

## Activos
A1 integridad del estado del SO · A2 integridad de policy.yaml/allowlist.yaml · A3 journal (evidencia ante alteración) · A4 clave API de Venice · A5 decisión de aprobación

## STRIDE

| ID | Categoría | Amenaza | Mitigación | Residual |
|----|-----------|---------|-----------|----------|
| T1 | Spoofing | Proceso local no autorizado abre el named pipe del broker | ACL del pipe limitada al SID del usuario + `CurrentUserOnly` + consentimiento propio en lado elevado para T3+ | Proceso del mismo usuario puede solicitar lecturas T1 permitidas |
| T2 | Tampering | Alteración del journal o de `policy.yaml` | Hash-chain SHA-256 verificada en arranque; `policy.yaml` de producción en ruta protegida (Program Files) | Quien reescriba la cadena completa desde génesis |
| T3 | Repudiation | Disputa sobre qué ejecutó el agente | Registro de timestamp + PID + `tool_id` + hash de parámetros + resultado | Sin ancla externa/TPM no es no-repudio fuerte frente al mismo admin |
| T4 | Info disclosure | Fuga de rutas/seriales/SIDs a Venice o a repo público | Redactor previo, allowlist de campos, snapshots fuera de Git (`%PROGRAMDATA%\Cronos\snapshots\`) | Correlación por patrones de uso |
| T5 | DoS | Bucle de reintentos satura disco o API | Budget estricto de pasos, USD y tiempo por sesión | — |
| T6 | Elevation | Ejecución arbitraria en el broker elevado | RPC JSON tipado hacia handlers fijos; sin construcción ni `Invoke-Expression` de texto dinámico; `ps/` instalado en `C:\Program Files\Cronos\ps\` | Bug en un handler o en la validación de parámetros |
| T7 | Elevation | Inyección de prompt vía nombres de archivo o mensajes `.evtx` | Datos del SO delimitados como no confiables; el riesgo se decide en `policy.yaml`, nunca en el modelo | Modelo propone una tool call válida pero incorrecta → cubierta por aprobación humana |

## Supuestos
- El usuario aprueba leyendo la acción y parámetros exactos, no la explicación del modelo.
- El modelo es no confiable en su totalidad, incluidas sus tool calls.
- Ningún dato leído del sistema operativo es confiable como instrucción.