"""Punto de entrada CLI de Cronos Desktop."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from collections.abc import Sequence
from enum import IntEnum
from importlib.metadata import PackageNotFoundError, version

from cronos import __version__
from cronos.config import PathResolutionError, load_paths, validate_paths


class ExitCode(IntEnum):
    OK = 0
    USAGE = 2
    PATHS = 3
    POLICY = 4
    EXEC_FAIL = 5
    BLOCKED = 6


def _configure_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            with contextlib.suppress(ValueError, OSError):
                stream.reconfigure(encoding="utf-8", errors="replace")


def _resolve_version() -> str:
    try:
        return f"cronos {version('cronos-desktop')}"
    except PackageNotFoundError:
        return f"cronos {__version__} (sin instalar)"


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--json",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Salida JSON para scripts.",
    )
    common.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Traceback completo y log detallado.",
    )

    parser = argparse.ArgumentParser(
        prog="cronos",
        description="Agente supervisado de diagnóstico y mantenimiento para Windows 10/11.",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version=_resolve_version())
    sub = parser.add_subparsers(dest="command", metavar="<comando>")
    sub.add_parser(
        "paths",
        parents=[common],
        help="Valida y muestra las rutas resueltas (solo lectura).",
    )
    return parser


def _cmd_paths(json_out: bool) -> ExitCode:
    try:
        paths = load_paths()
    except PathResolutionError as exc:
        if json_out:
            print(json.dumps({"ok": False, "failures": [str(exc)]}, indent=2, ensure_ascii=False))
        print(f"error: {exc}", file=sys.stderr)
        return ExitCode.PATHS

    failures = validate_paths(paths)
    if json_out:
        payload = {
            "ok": not failures,
            "frozen": paths.frozen,
            "resources_root": str(paths.resources_root),
            "install_root": str(paths.install_root),
            "data_dir": str(paths.data_dir),
            "logs_dir": str(paths.logs_dir),
            "config_path": str(paths.config_path),
            "policy_dir": str(paths.policy_dir),
            "journal_db": str(paths.journal_db),
            "journal_head": str(paths.journal_head),
            "snapshots_dir": str(paths.snapshots_dir),
            "ps_dir": str(paths.ps_dir),
            "prompts_dir": str(paths.prompts_dir),
            "failures": failures,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        rows = {
            "recursos": paths.resources_root,
            "instalación": paths.install_root,
            "datos": paths.data_dir,
            "logs": paths.logs_dir,
            "config": paths.config_path,
            "policy": paths.policy_dir,
            "journal": paths.journal_db,
            "ancla": paths.journal_head,
            "snapshots": paths.snapshots_dir,
            "handlers": paths.ps_dir,
            "prompts": paths.prompts_dir,
            "empaquetado": paths.frozen,
        }
        for label, value in rows.items():
            print(f"{label:12} {value}")
        for failure in failures:
            print(f"  [FAIL] {failure}", file=sys.stderr)

    return ExitCode.PATHS if failures else ExitCode.OK


def main(argv: Sequence[str] | None = None) -> int:
    _configure_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    json_out = bool(getattr(args, "json", False))
    verbose = bool(getattr(args, "verbose", False))

    try:
        if args.command is None:
            parser.print_help()
            return ExitCode.USAGE
        if args.command == "paths":
            return _cmd_paths(json_out)
        parser.print_help()
        return ExitCode.USAGE
    except BrokenPipeError:
        with contextlib.suppress(OSError):
            sys.stdout.close()
        return ExitCode.OK
    except Exception as exc:
        if verbose:
            raise
        print(f"error inesperado: {exc}", file=sys.stderr)
        return ExitCode.EXEC_FAIL