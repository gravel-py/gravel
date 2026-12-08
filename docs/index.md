# Gravel

> **A Python-native AWS operations framework.**  
> Turn AWS operational tasks into discoverable, reusable modules — no more ad-hoc boto3 scripts.

---

## What is Gravel?

Gravel is a Python framework for AWS operational tasks — inspecting, listing, auditing, reporting, and managing cloud resources. Every operation is a single Python class with a `@module` decorator. The framework handles **validation, error handling, logging, credentials, and output formatting** — you write only the business logic.

```python
from gravel import Gravel

g = Gravel(region="ap-south-1")
result = g.execute("ec2.describe_instances", state="running")

if result.status == "success":
    for inst in result.data["instances"]:
        print(f"{inst['instance_id']}  {inst['state']}")
```

Or from the CLI:

```bash
gravel --region ap-south-1 run ec2.describe_instances --param state=running
```

---

## The Problem Gravel Solves

Every developer who works with AWS has written the same scripts over and over:

- A script to list EC2 instances with filters
- A script to find unattached EBS volumes
- A script to check S3 bucket permissions
- A script to inspect IAM policies

**Each script reimplements:**
- AWS session and credential management
- Parameter validation
- Error handling (`try/except` every time)
- Logging
- Output formatting

These scripts are **not reusable, not discoverable, not shareable, and not consistent.** Gravel fixes this by providing a single framework where every operation is a module that can be discovered, inspected, and executed — via both Python API and CLI.

---

## Key Features

| Feature | What it means |
|---|---|
| **Discoverable** | `gravel list` shows every available operation. `gravel info` shows parameters, types, defaults, permissions. |
| **Validated** | Parameters are type-checked via Pydantic at the module boundary. Wrong types produce clean errors. |
| **Structured results** | Every execution returns `ExecutionResult` — status, data, error, duration, execution ID. Never an unhandled exception. |
| **Clean errors** | No tracebacks leak to the user. Engine catches everything and returns a structured error message. |
| **Audit trail** | Every execution gets a unique ID (`grv-...`). Logged with params and duration. |
| **Dry-run** | Every mutating module supports `--dry-run`. See what would happen before doing it. |
| **JSON output** | All commands support `--json` for scripting and piping (`gravel run ec2.describe_instances --json \| jq`). |
| **CLI + Python API** | Same engine, two interfaces. Use the CLI for quick tasks, the Python API for scripting. |
| **Extensible** | Write custom modules with `@module` decorator. Share via `pip install`. |
| **One credential path** | Set region/profile once. Every module uses the same AWS session. |

---

## Architecture

```
Terminal / Python Script
        │
        ▼
┌──────────────────┐
│  Gravel (Public) │  ← region, profile, execute(), discover()
└────────┬─────────┘
         │
┌────────▼─────────┐
│  ExecutionEngine  │  ← validation, error handling, timing
└────────┬─────────┘
         │
┌────────▼─────────┐
│  Module Registry  │  ← discovers modules, stores metadata
└────────┬─────────┘
         │
┌────────▼─────────┐
│    AWSSession    │  ← boto3 client caching, credentials
└────────┬─────────┘
         │
         ▼
    AWS (via boto3)
```

---

## Available Modules

### EC2 (27 modules)

| Category | Modules |
|---|---|
| **Instances** | `describe_instances`, `describe_instances_in_detail`, `describe_instance_types`, `describe_instance_status`, `start_instances`, `stop_instances`, `reboot_instances`, `terminate_instances`, `run_instances` |
| **Key Pairs** | `describe_key_pairs`, `create_key_pair`, `delete_key_pair`, `import_key_pair` |
| **Regions & AZs** | `describe_regions`, `describe_availability_zones` |
| **Security Groups** | `describe_security_groups`, `create_security_group`, `delete_security_group`, `authorize_security_group_ingress`, `authorize_security_group_egress`, `revoke_security_group_ingress`, `revoke_security_group_egress` |
| **Elastic IPs** | `describe_addresses`, `allocate_address`, `release_address`, `associate_address`, `disassociate_address` |

### S3 (33 modules)

| Category | Modules |
|---|---|
| **Buckets** | `list_buckets`, `describe_buckets`, `create_bucket`, `delete_bucket` |
| **Uploading** | `upload_file`, `upload_fileobj`, `upload_part` |
| **Downloading** | `list_objects`, `get_object`, `download_file`, `download_fileobj` |
| **Transfer Config** | `create_multipart_upload`, `complete_multipart_upload`, `abort_multipart_upload`, `list_multipart_uploads` |
| **Presigned URLs** | `generate_presigned_url`, `generate_presigned_urls_for_list` |
| **Policies** | `get_bucket_policy`, `put_bucket_policy`, `delete_bucket_policy` |
| **Permissions** | `get_bucket_acl`, `put_bucket_acl`, `check_bucket_permissions` |
| **Static Website** | `configure_bucket_for_static_website` |
| **CORS** | `get_bucket_cors`, `put_bucket_cors`, `delete_bucket_cors` |
| **Multi-Region AP** | `create_multi_region_access_point`, `describe_multi_region_access_points`, `delete_multi_region_access_point` |
| **PrivateLink** | `create_vpc_origin`, `describe_vpc_origins`, `delete_vpc_origin` |

### DynamoDB (11 modules)

| Category | Modules |
|---|---|
| **Tables** | `list_tables`, `describe_table`, `create_table`, `update_table`, `delete_table` |
| **Items** | `put_item`, `get_item`, `update_item`, `delete_item` |
| **Querying** | `query`, `scan` |

**Total: 71 modules** and growing.

---

## Quick Start

```bash
# Install
pip install gravel

# List all modules
gravel list

# Get module details
gravel info ec2.describe_instances

# Run a module (read-only)
gravel --region ap-south-1 run ec2.describe_instances --param state=running

# Dry-run before mutating
gravel --region ap-south-1 run ec2.terminate_instances --dry-run --param instance_ids='["i-abc"]'

# JSON output for scripting
gravel --region ap-south-1 run ec2.describe_instances --json | jq '.data.instances[].instance_id'

# Python API
python -c "
from gravel import Gravel
g = Gravel(region='ap-south-1')
r = g.execute('ec2.describe_instances', state='running')
print(f'Found {r.data[\"total_count\"]} running instances')
"
```

---

## Comparison: Raw boto3 vs Gravel

| Aspect | Raw boto3 | Gravel |
|---|---|---|
| **Parameter validation** | You write it or it crashes at runtime | Pydantic checks types at module boundary |
| **Error handling** | `try/except` every call | Built-in — always returns `ExecutionResult` |
| **Logging** | You add it | Automatic per execution |
| **Dry-run** | Manual flag in your code | Built-in `--dry-run` on every mutating module |
| **Discoverability** | Read code or docs | `gravel list` + `gravel info` |
| **Documentation** | Write separately | `gravel info` shows params, types, defaults, permissions |
| **Sharing** | Copy-paste scripts | `pip install` + `gravel list` |
| **Audit trail** | Nothing | Execution ID, module name, params, duration logged |
| **Credentials** | Each script manages its own | Set once — `Gravel(region='...', profile='...')` |
| **JSON output** | You write `json.dumps` | Built-in `--json` flag on all commands |
