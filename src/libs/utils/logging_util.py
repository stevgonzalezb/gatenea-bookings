"""Structured JSON-L logging with per-request trace IDs.

Reference implementation of the Hammer logging convention.
Configured once at startup by the container (src/main.py).
Every log entry is one JSON line with ts, level, server, layer,
module, trace_id, message, and optional context.
"""

import contextvars
import json
import logging
import os
import sys
import traceback
import uuid
from datetime import datetime, timezone
from logging.handlers import TimedRotatingFileHandler


_trace_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "trace_id", default="no-trace"
)

_app_logger: logging.Logger | None = None
_error_logger: logging.Logger | None = None
_server_name: str = ""


_config = {
    "libs.utils.logging_util.server": "",
    "libs.utils.logging_util.log.folder": "./logs",
    "libs.utils.logging_util.log.backup.count": 30,
}


def set_trace_id() -> None:
    _trace_id_var.set(uuid.uuid4().hex[:8])


def _get_trace_id() -> str:
    return _trace_id_var.get()


def _build_entry(
    level: str,
    message: str,
    module: str,
    layer: str,
    context: dict | None = None,
) -> str:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "server": _server_name,
        "layer": layer,
        "module": module,
        "trace_id": _get_trace_id(),
        "message": message,
    }
    if context:
        entry["context"] = context
    return json.dumps(entry, default=str)


def log_error_message(
    message: str,
    module: str,
    layer: str,
    context: dict | None = None,
) -> None:
    if _app_logger is None:
        return
    _app_logger.error(_build_entry("ERROR", message, module, layer, context))


def log_warning_message(
    message: str,
    module: str,
    layer: str,
    context: dict | None = None,
) -> None:
    if _app_logger is None:
        return
    _app_logger.warning(_build_entry("WARNING", message, module, layer, context))


def log_info_message(
    message: str,
    module: str,
    layer: str,
    context: dict | None = None,
) -> None:
    if _app_logger is None:
        return
    _app_logger.info(_build_entry("INFO", message, module, layer, context))


def log_unexpected_exception(
    exception: Exception,
    module: str,
    layer: str,
) -> None:
    if _error_logger is None:
        return
    _error_logger.error(
        _build_entry(
            "ERROR",
            str(exception),
            module,
            layer,
            context={"traceback": traceback.format_exc()},
        )
    )


def configure_logging_util(config_updates: dict) -> None:
    """Configure dual-file JSON-L logging. Must be called before any log call."""
    for key, value in config_updates.items():
        if key not in _config:
            print(f"WARNING: logging_util unknown config key: {key}={value}")
            continue
        _config[key] = value
        print(f"INFO: logging_util config set: {key}={value}")

    global _app_logger, _error_logger, _server_name
    _server_name = _config["libs.utils.logging_util.server"]
    log_folder = _config["libs.utils.logging_util.log.folder"]
    backup_count = int(_config["libs.utils.logging_util.log.backup.count"])
    os.makedirs(log_folder, exist_ok=True)

    formatter = logging.Formatter("%(message)s")

    app_handler = TimedRotatingFileHandler(
        os.path.join(log_folder, "application.log"),
        when="midnight",
        backupCount=backup_count,
    )
    app_handler.setFormatter(formatter)
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setFormatter(formatter)

    _app_logger = logging.getLogger(f"{_server_name}.app")
    _app_logger.setLevel(logging.INFO)
    _app_logger.handlers.clear()
    _app_logger.addHandler(app_handler)
    _app_logger.addHandler(stdout_handler)
    _app_logger.propagate = False

    error_handler = TimedRotatingFileHandler(
        os.path.join(log_folder, "unexpected_errors.log"),
        when="midnight",
        backupCount=backup_count,
    )
    error_handler.setFormatter(formatter)

    _error_logger = logging.getLogger(f"{_server_name}.errors")
    _error_logger.setLevel(logging.ERROR)
    _error_logger.handlers.clear()
    _error_logger.addHandler(error_handler)
    _error_logger.addHandler(stdout_handler)
    _error_logger.propagate = False
