"""Sub-application package for FastAPI mounted apps.

Each module exposes a FastAPI instance (variable named `app`) that is mounted
by the root application in `src.__main__` to provide its own OpenAPI docs at
`/<mount-path>/docs`.
"""

__all__ = [
    'random_app',
    'shell_app',
]
