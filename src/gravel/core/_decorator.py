from __future__ import annotations

import dataclasses
from typing import Any

@dataclasses.dataclass(frozen=True)
class ModuleMeta:
    """Metadata attached to every registered module."""
    name: str
    description: str
    permissions: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()


# Global registry: module_name -> (class, metadata)
_registry: dict[str, tuple[type, "ModuleMeta"]] = {}


def module(
    name: str,
    description: str = "",
    permissions: list[str] | None = None,
    tags: list[str] | None = None,
) -> Any:
    """Decorator that registers a module class with Gravel.

    Usage::

        @module(
            name="ec2.list_instances",
            description="List EC2 instances",
            permissions=["ec2:DescribeInstances"],
            tags=["ec2", "compute"],
        )
        class ListInstances(Module):
            ...
    """

    def decorator(cls: type) -> type:
        meta = ModuleMeta(
            name=name,
            description=description,
            permissions=tuple(permissions or []),
            tags=tuple(tags or []),
        )
        cls.__gravel_meta__ = meta
        _registry[name] = (cls, meta)
        return cls

    return decorator