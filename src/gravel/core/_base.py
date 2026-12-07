from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

class Module(ABC):
    """Base class for all Gravel modules.

    Subclasses define parameters as class-annotated fields and implement
    ``execute()`` to perform the actual AWS operation.
    """

    def __init__(self, **kwargs: Any) -> None:
        """Initialize module with parameter values.

        Each keyword argument is set as an instance attribute, overriding
        the class-level default if one exists.

        Args:
            **kwargs: Parameter names and values matching the subclass's
                annotated fields.
        """
        for key, value in kwargs.items():
            setattr(self, key, value)

    @abstractmethod
    def execute(self, ctx: Any) -> dict[str, Any]:
        """Execute the module's operation.

        Args:
            ctx: An :class:`ExecutionContext` providing AWS session,
                logger, execution ID, and dry-run flag.

        Returns:
            A JSON-serializable dict with the operation result.
        """