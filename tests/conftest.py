"""Pytest configuration for XEHbrowse tests.

Provides a mock `gi` module so that xeHbrowse modules importing PyGObject
can be imported and tested in CI without a display or GTK installation.
"""

import sys
from types import ModuleType


class _MockClass:
    """A generic mock class that can be subclassed and instantiated."""

    def __init__(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return _MockClass()

    def __call__(self, *args, **kwargs):
        return _MockClass()

    @classmethod
    def __mro_entries__(cls, bases):
        return (cls,)


class _MockModule(ModuleType):
    """A module whose any attribute returns a mock class."""

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _MockClass()


def _make_gi_module():
    gi = ModuleType("gi")
    gi.__path__ = []
    gi.__file__ = "<gi-mock>"

    def _require_version(*args, **kwargs):
        pass

    gi.require_version = _require_version
    gi.Introspection = type("Introspection", (), {})

    repository = _MockModule("gi.repository")
    repository.__file__ = "<gi.repository-mock>"

    gi.repository = repository

    sys.modules["gi"] = gi
    sys.modules["gi.repository"] = repository
    return gi


_make_gi_module()
