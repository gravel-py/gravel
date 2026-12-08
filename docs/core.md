# Core Framework

> How Gravel works under the hood — the engine, modules, AWS session, and public API.

## Architecture Overview

```
┌────────────────────────────────────────────────────────┐
│                    Gravel                                │
├────────────────────────────────────────────────────────┤
│  CLI (Typer + Rich)         Python API (Gravel class)   │
│       │                            │                    │
│       └──────────┬─────────────────┘                    │
│                  ▼                                      │
│       ┌──────────────────┐                              │
│       │  ExecutionEngine  │                              │
│       │  - validation     │                              │
│       │  - error handling │                              │
│       │  - timing         │                              │
│       └────────┬─────────┘                              │
│                ▼                                         │
│       ┌──────────────────┐                              │
│       │  Module Registry  │                              │
│       │  - discover()     │                              │
│       │  - get()          │                              │
│       │  - list_modules() │                              │
│       └────────┬─────────┘                              │
│                ▼                                         │
│       ┌──────────────────┐                              │
│       │   AWSSession     │                              │
│       │  - client()      │                              │
│       │  - credential    │                              │
│       │    resolution    │                              │
│       └────────┬─────────┘                              │
│                ▼                                         │
│           AWS (boto3)                                    │
└────────────────────────────────────────────────────────┘
```

## Files

| File | Responsibility |
|---|---|
| `core/_base.py` | `Module` base class — Pydantic-validated init, parameter introspection |
| `core/_decorator.py` | `@module()` decorator — registers modules, stores metadata |
| `core/_registry.py` | `Registry` — module catalog with `discover()` and lookup |
| `core/_context.py` | `ExecutionContext` — AWS session, execution ID, logger, dry-run flag |
| `core/_engine.py` | `ExecutionEngine` — validates, executes, wraps results |
| `__init__.py` | `Gravel` class — public API, auto-discovers built-in modules |
| `aws/_session.py` | `AWSSession` — boto3 session management, client caching |
| `cli/_app.py` | Typer CLI — `list`, `info`, `run` commands with `--json` |

## Module Lifecycle

### 1. Registration (import time)

When a module file is imported, the `@module` decorator runs:

```python
@module(
    name="ec2.describe_instances",
    description="Describe EC2 instances with optional filters",
    permissions=["ec2:DescribeInstances"],
)
class DescribeInstances(Module):
    state: str = "all"
    ...
```

The decorator:
1. Extracts parameter metadata (names, types, defaults) via `_get_module_params()`
2. Creates a `ModuleMeta` dataclass with name, description, permissions, and params
3. Stores metadata as `cls.__gravel_meta__`
4. Registers `(class, metadata)` in the global `_registry` dict

### 2. Discovery

Modules are found via `Registry.discover()` which uses `pkgutil.walk_packages`:

```python
g = Gravel()                    # auto-discovers "gravel.modules"
g.discover("gravel.modules")    # equivalent explicit call
g.discover("my_custom_modules") # third-party modules
```

This imports every `.py` file under the given package, triggering the `@module` decorator and registering each class.

### 3. Execution

When `Gravel.execute()` is called:

```python
result = g.execute("ec2.describe_instances", state="running")
```

The engine does 5 stages:

**Stage 1 — Lookup:** Queries `_registry` for the module class by name.

**Stage 2 — Context:** Creates `ExecutionContext` with AWS session, execution ID, and dry-run flag.

**Stage 3 — Validation:** Instantiates the module with params. Pydantic's `TypeAdapter.validate_python()` checks each parameter's type. Wrong types produce clean `TypeError`.

**Stage 4 — Execute:** Calls `instance.execute(ctx)`. The module gets a cached boto3 client via `ctx.aws.client("ec2")`.

**Stage 5 — Result:** Wraps the return value in `ExecutionResult` with status, error, duration, execution ID. If any exception occurs, it's caught and returned as an error result.

### 4. Result

```python
@dataclass(frozen=True)
class ExecutionResult:
    execution_id: str     # e.g. "grv-a1b2c3d4e5f6"
    module_name: str      # e.g. "ec2.describe_instances"
    status: str           # "success" or "error"
    data: dict | None     # module's return value
    error: str | None     # error message on failure
    duration_ms: float    # execution time
    params: dict          # what was passed in
    dry_run: bool         # was it a dry run?
```

## Writing a Custom Module

```python
from gravel.core._base import Module
from gravel.core._decorator import module


@module(
    name="acme.deployment_check",
    description="Pre-deployment environment health check",
    permissions=["ec2:DescribeInstances", "s3:ListBucket"],
    tags=["acme", "deployment"],
)
class DeploymentCheck(Module):
    """Check environment health before deployment.

    Parameters:
        environment: Target environment name.
    """

    environment: str = "staging"

    def execute(self, ctx) -> dict:
        ctx.logger.info("Running deployment check for %s", self.environment)

        instances = ctx.aws.client("ec2").describe_instances(
            MaxResults=10,
        )
        buckets = ctx.aws.client("s3").list_buckets()

        return {
            "environment": self.environment,
            "instances_running": len(instances.get("Reservations", [])),
            "buckets_found": len(buckets.get("Buckets", [])),
            "healthy": True,
        }
```

**Rules for writing modules:**
1. Inherit from `Module`
2. Declare parameters as annotated class fields
3. Implement `execute(self, ctx) -> dict`
4. Use `ctx.aws.client("service")` — never import boto3
5. Use `ctx.logger.info(...)` — never print()
6. Return a JSON-serializable dict
7. Check `ctx.dry_run` before mutating operations

## Validation

Gravel uses Pydantic's `TypeAdapter` to validate module parameters at the boundary:

```python
adapter = TypeAdapter(annotations[key])
value = adapter.validate_python(value)
```

This means:
- `state=123` → `"Invalid parameters: 'state': Input should be a valid string"`
- `instance_ids="not-a-list"` → `"Invalid parameters: 'instance_ids': Input should be a valid list"`
- `max_results="fifty"` → `"Invalid parameters: 'max_results': Input should be a valid integer"`

## Error Handling

Every error is caught by the engine and returned as an `ExecutionResult` with `status="error"`. The caller checks once:

```python
result = g.execute("ec2.terminate_instances", instance_ids=["i-abc"])
if result.status == "error":
    print(f"Error: {result.error}")
    # Handle it — never crashes
```

Errors that are caught include:
- Module not found
- Wrong parameter types (Pydantic validation)
- Missing required parameters
- AWS API errors (no credentials, no region, permission denied, malformed IDs)
- Network timeouts
- Module code bugs (unexpected exceptions)

## Dry-Run

Every mutating module checks `ctx.dry_run` before executing:

```python
def execute(self, ctx):
    if ctx.dry_run:
        return {"would_terminate": self.instance_ids, "dry_run": True}
    # ... actually call AWS ...
```

The CLI passes `--dry-run` to the engine. The Python API passes `dry_run=True`:

```python
result = g.execute("ec2.terminate_instances", dry_run=True, instance_ids=["i-abc"])
result.data  # {"would_terminate": ["i-abc"], "dry_run": True}
```

## AWS Session

Modules never create boto3 clients. They always go through `ctx.aws.client()`:

```python
class AWSSession:
    def client(self, service, region_name=None, **kwargs):
        key = f"{service}:{region}"
        if key not in self._clients:
            self._clients[key] = self._session.client(service, region_name=region)
        return self._clients[key]
```

Credentials are resolved via boto3's standard chain: env vars → credentials file → IAM role → SSO. Clients are cached per `{service}:{region}` so calling `client("ec2")` twice returns the same object.

## CLI

The CLI is built with Typer + Rich:

```bash
gravel [--region REGION] [--profile PROFILE] <command>

Commands:
  list              List modules (Rich table or --json)
  info <module>     Module details (params, types, permissions)
  run <module>      Execute with --param, --dry-run, --json
```
