"""Customer support application services."""

from .agents import DEPARTMENTS, SupportService
from .store import SupportStore

__all__ = ["DEPARTMENTS", "SupportService", "SupportStore"]
