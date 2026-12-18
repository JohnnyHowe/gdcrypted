"""Console logging for the gdcrypted CLI."""

import logging
import os
import sys


class ConsoleFormatter(logging.Formatter):
    def __init__(self, color: bool) -> None:
        super().__init__()
        self.color = color

    def format(self, record: logging.LogRecord) -> str:
        if record.levelno >= logging.ERROR:
            prefix, color = "Error: ", 31
        elif record.levelno >= logging.WARNING:
            prefix, color = "Warning: ", 33
        elif getattr(record, "heading", False):
            prefix, color = "-> ", 36
        elif record.levelno == logging.DEBUG:
            prefix, color = "  ", 90
        else:
            prefix, color = "  ", 0

        line = prefix + super().format(record)
        if self.color and color:
            return f"\033[{color}m{line}\033[0m"
        return line


def configure_logging(*, quiet: bool = False, verbose: bool = False, color: bool = True) -> None:
    """Configure only gdcrypted's messages, leaving the root logger alone."""
    logger = logging.getLogger("gdcrypted")
    logger.setLevel(logging.WARNING if quiet else logging.DEBUG if verbose else logging.INFO)
    logger.propagate = False
    handler = logging.StreamHandler()
    handler.setFormatter(ConsoleFormatter(color and sys.stderr.isatty() and not os.getenv("NO_COLOR")))
    logger.handlers[:] = [handler]
