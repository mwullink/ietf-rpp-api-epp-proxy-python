import logging
import re
from dataclasses import dataclass, field

# The categories a client can ask the debug log of a request for (`RPP-Debug`), and the loggers each takes, with the
# loggers under them: `wire` the exchanges with the registry, `proxy` everything the proxy logs.
DEFAULT_CATEGORIES = {
    "wire": ("registry_adapter.common.transport",),
    "proxy": ("api_docs", "core", "extensions", "main", "registration", "registry_adapter", "registry_setup", "rpp",
              "settings"),
}
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
# A category is a token of a Structured Field (RFC 9651 §3.3.4), here lower case letters, digits, `_` and `-`.
CATEGORY = re.compile(r"[a-z][a-z0-9_-]*")


@dataclass(frozen=True)
class LoggingSettings:
    """What the proxy logs, and the debug log a request can ask for (#294). The names are the keys of the configuration
    (config/README.md).

    `rpp_log_level`: the least level the console shows (`INFO`). `rpp_debug_log_enabled`: whether a client gets the debug
    log of its request (`RPP-Debug`), off by default. `rpp_debug_log_max_bytes`: the most bytes of the `RPP-Debug-Log`
    field value. `rpp_debug_log_categories`: what `RPP-Debug` can name, each category the loggers it takes."""
    rpp_log_level: str = "INFO"
    rpp_debug_log_enabled: bool = False
    rpp_debug_log_max_bytes: int = 8192
    rpp_debug_log_categories: dict = field(default_factory=lambda: dict(DEFAULT_CATEGORIES))

    def __post_init__(self):
        level = self.rpp_log_level.upper() if isinstance(self.rpp_log_level, str) else None
        if level not in LEVELS:
            raise ValueError(f"rpp_log_level must be one of {', '.join(LEVELS)}, not {self.rpp_log_level!r}")
        object.__setattr__(self, "rpp_log_level", level)
        if not isinstance(self.rpp_debug_log_enabled, bool):
            raise ValueError(f"rpp_debug_log_enabled must be true or false, not {self.rpp_debug_log_enabled!r}")
        if (not isinstance(self.rpp_debug_log_max_bytes, int) or isinstance(self.rpp_debug_log_max_bytes, bool)
                or self.rpp_debug_log_max_bytes < 1):
            raise ValueError(f"rpp_debug_log_max_bytes must be a positive number, not {self.rpp_debug_log_max_bytes!r}")
        object.__setattr__(self, "rpp_debug_log_categories", _categories(self.rpp_debug_log_categories))

    @property
    def level(self) -> int:
        return logging.getLevelName(self.rpp_log_level)


def _categories(value) -> dict[str, tuple[str, ...]]:
    """Each category a token, with a list of one or more logger names."""
    if not isinstance(value, dict):
        raise ValueError("rpp_debug_log_categories must be a mapping of a category to the loggers it takes")
    categories = {}
    for category, loggers in value.items():
        if not isinstance(category, str) or not CATEGORY.fullmatch(category):
            raise ValueError(f"rpp_debug_log_categories: {category!r} is no category (lower case letters, digits, _ and -)")
        if (not isinstance(loggers, (list, tuple)) or not loggers
                or not all(isinstance(name, str) and name for name in loggers)):
            raise ValueError(f"rpp_debug_log_categories: {category} must name one or more loggers")
        categories[category] = tuple(loggers)
    return categories
