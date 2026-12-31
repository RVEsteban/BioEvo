"""Jerarquía base de errores de Cronos."""


class CronosError(Exception):
    """Error base controlado por Cronos."""


class ConfigError(CronosError):
    """Error al resolver configuración o rutas del sistema."""