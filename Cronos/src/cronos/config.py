"""Resolución y validación de rutas. Sin efectos secundarios salvo donde se indica."""

from __future__ import annotations

import os
import stat
import sys
from dataclasses import dataclass
from pathlib import Path

from cronos.errors import ConfigError

_DATA_ENV = "CRONOS_DATA_DIR"
_SNAPSHOTS_ENV = "CRONOS_SNAPSHOTS_DIR"
_SYNCED_DIR_NAMES = frozenset({"onedrive", "dropbox", "google drive", "iclouddrive", "mega"})


class PathResolutionError(ConfigError):
    """Ruta imposible de resolver o insegura."""


@dataclass(frozen=True, slots=True)
class RuntimePaths:
    """Rutas resueltas para ejecución en fuente o empaquetado (--onedir)."""

    resources_root: Path  # Solo lectura: recursos empaquetados (ej. _internal)
    install_root: Path    # Raíz del repo en dev o carpeta de cronos.exe
    data_dir: Path
    logs_dir: Path
    config_path: Path
    policy_dir: Path
    journal_db: Path
    journal_head: Path
    snapshots_dir: Path
    ps_dir: Path
    prompts_dir: Path
    frozen: bool


def _meipass() -> Path | None:
    raw = getattr(sys, "_MEIPASS", None)
    return Path(raw).resolve() if isinstance(raw, str) and raw else None


def is_frozen() -> bool:
    """Indica si Cronos corre empaquetado con PyInstaller."""
    return bool(getattr(sys, "frozen", False)) and _meipass() is not None


def _repo_root() -> Path:
    root = Path(__file__).resolve().parents[2]
    if not (root / "ps").is_dir():
        raise PathResolutionError(f"raíz de repo no reconocible: {root}")
    return root


def resources_root() -> Path:
    """Devuelve _MEIPASS si está empaquetado, o la raíz de Cronos en desarrollo."""
    return _meipass() or _repo_root()


def install_root() -> Path:
    """Devuelve la carpeta de cronos.exe o la raíz de Cronos en desarrollo."""
    return Path(sys.executable).resolve().parent if is_frozen() else _repo_root()


def _is_unc_path(raw: str) -> bool:
    normalized = raw.replace("/", "\\")
    if normalized.startswith("\\\\?\\UNC\\"):
        return True
    if normalized.startswith("\\\\?\\"):
        # Ruta extendida local (\\?\C:\...), no es UNC.
        return False
    return normalized.startswith("\\\\")


def _reject_unsafe(path: Path) -> Path:
    raw = str(path)
    if _is_unc_path(raw):
        raise PathResolutionError(f"ruta UNC no soportada (bloqueo SQLite): {raw}")
    for part in path.parts:
        low = part.lower()
        if low in _SYNCED_DIR_NAMES or low.startswith(("onedrive - ", "onedrive-")):
            raise PathResolutionError(f"carpeta sincronizada, riesgo de corrupción: {raw}")
    return path


def resolve_data_dir(*, allow_overrides: bool = True) -> Path:
    """Resuelve el directorio de datos de usuario fuera del repo."""
    if allow_overrides and (override := os.environ.get(_DATA_ENV)):
        return _reject_unsafe(Path(override).expanduser().resolve())
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise PathResolutionError("LOCALAPPDATA no definido")
    return _reject_unsafe(Path(base).resolve() / "Cronos")


def resolve_snapshots_dir(*, allow_overrides: bool = True) -> Path:
    """Resuelve la ruta de snapshots. El broker elevado debe llamar con allow_overrides=False."""
    if allow_overrides and (override := os.environ.get(_SNAPSHOTS_ENV)):
        return _reject_unsafe(Path(override).expanduser().resolve())
    base = os.environ.get("PROGRAMDATA")
    if not base:
        raise PathResolutionError("PROGRAMDATA no definido")
    return _reject_unsafe(Path(base).resolve() / "Cronos" / "snapshots")


def load_paths(*, allow_overrides: bool = True) -> RuntimePaths:
    """Resuelve rutas sin crear carpetas ni exigir elevación."""
    res = resources_root()
    inst = install_root()
    data = resolve_data_dir(allow_overrides=allow_overrides)
    frozen = is_frozen()
    prompts_dir = (
        res / "cronos" / "llm" / "prompts"
        if frozen
        else res / "src" / "cronos" / "llm" / "prompts"
    )
    return RuntimePaths(
        resources_root=res,
        install_root=inst,
        data_dir=data,
        logs_dir=data / "logs",
        config_path=data / "config.toml",
        policy_dir=data / "policy",
        journal_db=data / "journal.db",
        journal_head=data / "journal.head",
        snapshots_dir=resolve_snapshots_dir(allow_overrides=allow_overrides),
        ps_dir=inst / "ps",
        prompts_dir=prompts_dir,
        frozen=frozen,
    )


def validate_paths(paths: RuntimePaths) -> list[str]:
    """Valida rutas de arranque y devuelve todos los fallos encontrados."""
    failures: list[str] = []
    for required in (paths.ps_dir, paths.prompts_dir):
        if not required.is_dir():
            failures.append(f"recurso ausente: {required}")
    broker_module = paths.ps_dir / "Cronos.Broker.psm1"
    if not broker_module.is_file():
        failures.append(f"broker ausente en ps_dir: {broker_module}")
    if paths.data_dir.is_relative_to(paths.resources_root) or paths.data_dir.is_relative_to(
        paths.install_root
    ):
        failures.append("data_dir dentro del repo o instalación")
    return failures


def _assert_no_reparse_point(path: Path, *, must_exist: bool = False) -> None:
    if sys.platform != "win32":
        return
    try:
        attrs = path.lstat().st_file_attributes
    except FileNotFoundError:
        if must_exist:
            raise PathResolutionError(f"ruta de snapshots inexistente: {path}") from None
        return
    if attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise PathResolutionError(f"reparse point detectado en ruta protegida: {path}")


def assert_snapshots_ready(paths: RuntimePaths) -> None:
    """Llamar solo desde el broker elevado antes de escribir snapshots."""
    target = _reject_unsafe(paths.snapshots_dir)
    chain = [target, *target.parents]
    if sys.platform == "win32" and (prog_data := os.environ.get("PROGRAMDATA")):
        anchor = Path(prog_data).resolve()
        if target.is_relative_to(anchor):
            chain = [p for p in chain if p.is_relative_to(anchor) and p != anchor]

    for candidate in reversed(chain):
        _assert_no_reparse_point(candidate)

    target.mkdir(parents=True, exist_ok=True)
    _assert_no_reparse_point(target, must_exist=True)