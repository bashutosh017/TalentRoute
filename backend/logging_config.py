from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import sys
from typing import Any

import structlog


def _resolve_log_level(level: str | int | None = None) -> int:
    if isinstance(level, int):
        return level
    raw = (level or os.getenv("LOG_LEVEL") or "INFO").strip().upper()
    resolved = logging.getLevelName(raw)
    return resolved if isinstance(resolved, int) else logging.INFO


def _use_json_logs() -> bool:
    env_val = os.getenv("LOG_FORMAT", "").strip().lower()
    if env_val == "json":
        return True
    if env_val == "console":
        return False
    return os.getenv("ENV", "").strip().lower() in {"prod", "production"}


def configure_logging(
    level: str | int | None = None,
    log_dir: Path | str | None = None,
    log_filename: str = "app.log",
) -> None:
    """Configure stdlib logging and structlog once per process."""
    log_level = _resolve_log_level(level)
    root_logger = logging.getLogger()

    if not getattr(root_logger, "_talentroute_logging_configured", False):
        handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

        if log_dir is not None:
            target_dir = Path(log_dir)
            target_dir.mkdir(parents=True, exist_ok=True)
            handlers.append(
                RotatingFileHandler(
                    target_dir / log_filename,
                    maxBytes=5 * 1024 * 1024,
                    backupCount=3,
                    encoding="utf-8",
                )
            )

        logging.basicConfig(
            level=log_level,
            format="%(message)s",
            handlers=handlers,
            force=True,
        )
        root_logger._talentroute_logging_configured = True  # type: ignore[attr-defined]
    else:
        root_logger.setLevel(log_level)

    for noisy_logger in ("uvicorn.access", "playwright"):
        logging.getLogger(noisy_logger).setLevel(
            logging.INFO if log_level <= logging.DEBUG else logging.WARNING
        )

    renderer: Any = (
        structlog.processors.JSONRenderer()
        if _use_json_logs()
        else structlog.dev.ConsoleRenderer()
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def attach_file_log(
    logger_name: str,
    log_file: Path | str,
    level: str | int | None = None,
    propagate: bool = True,
) -> structlog.stdlib.BoundLogger:
    """Attach a dedicated .log file handler to a specific logger."""
    target_path = Path(log_file)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    stdlib_logger = logging.getLogger(logger_name)
    stdlib_logger.setLevel(_resolve_log_level(level))
    stdlib_logger.propagate = propagate

    resolved_str = str(target_path.resolve())
    has_handler = any(
        isinstance(h, logging.FileHandler)
        and Path(h.baseFilename).resolve() == Path(resolved_str)
        for h in stdlib_logger.handlers
    )

    if not has_handler:
        file_handler = RotatingFileHandler(
            target_path,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(logging.Formatter("%(message)s"))
        stdlib_logger.addHandler(file_handler)

    return structlog.get_logger(logger_name)


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Return a bound structlog logger."""
    return structlog.get_logger(name)
