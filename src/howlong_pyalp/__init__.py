"""
howlong_pyalp - A minimal Python decorator for measuring function runtime.

Public API:
    howlong   : the decorator
    __version__ : package version string
"""

from .howlong import howlong

__version__ = "0.1.0"

__all__ = ["howlong", "__version__"]
