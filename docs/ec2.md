# EC2 Modules

> Amazon Elastic Compute Cloud — 27 modules across 5 categories.

???+ info "Python API setup"
    All examples below assume:

    ```python
    from gravel import Gravel

    g = Gravel(region="ap-south-1")
    ```

## Instances

### `ec2.describe_instances`
List/filter EC2 instances.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_instances
    gravel --region ap-south-1 run ec2.describe_instances --param state=running
    gravel --region ap-south-1 run ec2.describe_instances --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_instances")
    result = g.execute("ec2.describe_instances", state="running")
    result = g.execute("ec2.describe_instances", instance_ids=["i-abc"])

    if result.status == "success":
        for inst in result.data["instances"]:
            print(f"{inst['instance_id']}  {inst['state']}  {inst['instance_type']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `state` | `str` | `"all"` | Filter: `running`, `stopped`, `terminated`, `pending`, `all` |
| `instance_ids` | `list[str] \| None` | `None` | Specific instance IDs |
| `max_results` | `int` | `100` | Max instances to return |

---

### `ec2.describe_instances_in_detail`
Full details on one instance — security groups, block devices, tags, etc.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_instances_in_detail --param instance_id=i-abc
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_instances_in_detail", instance_id="i-abc")
    if result.status == "success" and result.data["found"]:
        print(result.data["state"], result.data["instance_type"])
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `instance_id` | `str` | Yes | Instance ID to inspect |

---

### `ec2.describe_instance_types`
List available EC2 instance types.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_instance_types
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_instance_types")
    for it in result.data["instance_types"]:
        print(f"{it['instance_type']}  {it['vcpu']} vCPU  {it['memory_mb']} MB")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `max_results` | `int` | `50` | Max types to return |

---

### `ec2.describe_instance_status`
Health check status for instances.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_instance_status
    gravel --region ap-south-1 run ec2.describe_instance_status --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_instance_status")
    # or
    result = g.execute("ec2.describe_instance_status", instance_ids=["i-abc"])
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `instance_ids` | `list[str] \| None` | `None` | Specific instance IDs |
| `max_results` | `int` | `100` | Max results |

---

### `ec2.start_instances`
Start one or more instances.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.start_instances --param instance_ids='["i-abc"]'
    gravel --region ap-south-1 run ec2.start_instances --dry-run --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.start_instances", instance_ids=["i-abc"])

    # Dry-run first
    result = g.execute("ec2.start_instances", dry_run=True, instance_ids=["i-abc"])
    print(result.data)  # {"would_start": [...], "dry_run": True}

    # Then run for real
    result = g.execute("ec2.start_instances", instance_ids=["i-abc"])
    for inst in result.data["started"]:
        print(f"{inst['instance_id']}: {inst['previous_state']} → {inst['current_state']}")
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `instance_ids` | `list[str]` | Yes | Instance IDs to start |

---

### `ec2.stop_instances`
Stop one or more instances.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.stop_instances --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.stop_instances", instance_ids=["i-abc"])
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `instance_ids` | `list[str]` | Yes | Instance IDs to stop |

---

### `ec2.reboot_instances`
Reboot one or more instances.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.reboot_instances --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.reboot_instances", instance_ids=["i-abc"])
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `instance_ids` | `list[str]` | Yes | Instance IDs to reboot |

---

### `ec2.terminate_instances`
Terminate one or more instances. **Always dry-run first.**

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.terminate_instances --dry-run --param instance_ids='["i-abc"]'
    gravel --region ap-south-1 run ec2.terminate_instances --param instance_ids='["i-abc"]'
    ```

=== "Python"

    ```python
    # Dry-run first
    result = g.execute("ec2.terminate_instances", dry_run=True, instance_ids=["i-abc"])
    print(result.data["would_terminate"])

    # Then actually terminate
    result = g.execute("ec2.terminate_instances", instance_ids=["i-abc"])
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `instance_ids` | `list[str]` | Yes | Instance IDs to terminate |

---

### `ec2.run_instances`
Launch new instances from an AMI.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.run_instances --param image_id=ami-0xyz --param instance_type=t3.micro
    ```

=== "Python"

    ```python
    result = g.execute("ec2.run_instances", image_id="ami-0xyz", instance_type="t3.micro")
    if result.status == "success":
        print(f"Launched: {result.data['launched']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `image_id` | `str` | Required | AMI ID to use |
| `instance_type` | `str` | `"t3.micro"` | Instance type |
| `min_count` | `int` | `1` | Min instances |
| `max_count` | `int` | `1` | Max instances |
| `key_name` | `str \| None` | `None` | Key pair name |
| `security_group_ids` | `list[str] \| None` | `None` | Security groups |
| `subnet_id` | `str \| None` | `None` | Subnet to launch into |

---

## Key Pairs

### `ec2.describe_key_pairs`
List key pairs.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_key_pairs
    gravel --region ap-south-1 run ec2.describe_key_pairs --param key_names='["my-key"]'
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_key_pairs")
    result = g.execute("ec2.describe_key_pairs", key_names=["my-key"])
    for kp in result.data["key_pairs"]:
        print(f"{kp['key_name']}  {kp['key_type']}  {kp['key_fingerprint']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `key_names` | `list[str] \| None` | `None` | Specific key pair names |

---

### `ec2.create_key_pair`
Create a new key pair.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.create_key_pair --param key_name=my-key
    ```

=== "Python"

    ```python
    result = g.execute("ec2.create_key_pair", key_name="my-key", key_type="ed25519")
    print(result.data["key_fingerprint"])
    print(result.data["key_material"])  # Save this — never shown again!
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `key_name` | `str` | Required | Name for the key pair |
| `key_type` | `str` | `"rsa"` | `"rsa"` or `"ed25519"` |

---

### `ec2.delete_key_pair`
Delete a key pair by name.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.delete_key_pair --dry-run --param key_name=my-key
    gravel --region ap-south-1 run ec2.delete_key_pair --param key_name=my-key
    ```

=== "Python"

    ```python
    result = g.execute("ec2.delete_key_pair", dry_run=True, key_name="my-key")
    result = g.execute("ec2.delete_key_pair", key_name="my-key")
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `key_name` | `str` | Yes | Key pair name to delete |

---

### `ec2.import_key_pair`
Import a public SSH key.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.import_key_pair --param key_name=my-key --param public_key_material='ssh-rsa AAAA...'
    ```

=== "Python"

    ```python
    with open("~/.ssh/id_rsa.pub") as f:
        pubkey = f.read()
    result = g.execute("ec2.import_key_pair", key_name="my-key", public_key_material=pubkey)
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `key_name` | `str` | Yes | Name for the imported key |
| `public_key_material` | `str` | Yes | SSH public key text |

---

## Regions & Availability Zones

### `ec2.describe_regions`
List all AWS regions.

=== "CLI"

    ```bash
    gravel run ec2.describe_regions
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_regions")
    for r in result.data["regions"]:
        print(f"{r['region_name']}  {r['endpoint']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `all_regions` | `bool` | `False` | Include opt-in-not-enabled regions |

---

### `ec2.describe_availability_zones`
List AZs in the current region.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_availability_zones
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_availability_zones")
    for z in result.data["availability_zones"]:
        print(f"{z['zone_name']}  {z['state']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `zone_names` | `list[str] \| None` | `None` | Specific zone names |
| `all_zones` | `bool` | `False` | Include unavailable zones |

---

## Security Groups

### `ec2.describe_security_groups`
List security groups.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_security_groups
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_security_groups")
    for sg in result.data["security_groups"]:
        print(f"{sg['group_id']}  {sg['group_name']}  rules in={sg['inbound_rules_count']} out={sg['outbound_rules_count']}")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `group_ids` | `list[str] \| None` | `None` | Specific group IDs |
| `group_names` | `list[str] \| None` | `None` | Specific group names |
| `max_results` | `int` | `100` | Max results |

---

### `ec2.create_security_group`
Create a security group.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.create_security_group --param group_name=web-sg --param description="Web server"
    ```

=== "Python"

    ```python
    result = g.execute("ec2.create_security_group", group_name="web-sg", description="Web server SG")
    print(result.data["group_id"])
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `group_name` | `str` | Yes | Name for the group |
| `description` | `str` | Yes | Description |
| `vpc_id` | `str \| None` | `None` | VPC ID (uses default if omitted) |

---

### `ec2.delete_security_group`
Delete a security group.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.delete_security_group --dry-run --param group_id=sg-xyz
    gravel --region ap-south-1 run ec2.delete_security_group --param group_id=sg-xyz
    ```

=== "Python"

    ```python
    result = g.execute("ec2.delete_security_group", dry_run=True, group_id="sg-xyz")
    result = g.execute("ec2.delete_security_group", group_id="sg-xyz")
    ```

---

### `ec2.authorize_security_group_ingress`
Add an inbound rule.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.authorize_security_group_ingress \
      --param group_id=sg-xyz \
      --param from_port=22 \
      --param to_port=22 \
      --param cidr_ip=0.0.0.0/0
    ```

=== "Python"

    ```python
    result = g.execute(
        "ec2.authorize_security_group_ingress",
        group_id="sg-xyz",
        from_port=22,
        to_port=22,
        cidr_ip="0.0.0.0/0",
    )
    ```

---

### `ec2.authorize_security_group_egress`
Add an outbound rule.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.authorize_security_group_egress \
      --param group_id=sg-xyz \
      --param from_port=443 \
      --param to_port=443 \
      --param cidr_ip=0.0.0.0/0
    ```

=== "Python"

    ```python
    result = g.execute(
        "ec2.authorize_security_group_egress",
        group_id="sg-xyz",
        from_port=443,
        to_port=443,
        cidr_ip="0.0.0.0/0",
    )
    ```

---

### `ec2.revoke_security_group_ingress`
Remove an inbound rule.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.revoke_security_group_ingress \
      --param group_id=sg-xyz \
      --param from_port=22 \
      --param to_port=22 \
      --param cidr_ip=0.0.0.0/0
    ```

=== "Python"

    ```python
    result = g.execute(
        "ec2.revoke_security_group_ingress",
        group_id="sg-xyz",
        from_port=22,
        to_port=22,
        cidr_ip="0.0.0.0/0",
    )
    ```

---

### `ec2.revoke_security_group_egress`
Remove an outbound rule.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.revoke_security_group_egress \
      --param group_id=sg-xyz \
      --param from_port=443 \
      --param to_port=443 \
      --param cidr_ip=0.0.0.0/0
    ```

=== "Python"

    ```python
    result = g.execute(
        "ec2.revoke_security_group_egress",
        group_id="sg-xyz",
        from_port=443,
        to_port=443,
        cidr_ip="0.0.0.0/0",
    )
    ```

---

## Elastic IPs

### `ec2.describe_addresses`
List Elastic IPs.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.describe_addresses
    ```

=== "Python"

    ```python
    result = g.execute("ec2.describe_addresses")
    for addr in result.data["addresses"]:
        print(f"{addr['public_ip']}  →  {addr['instance_id'] or 'unassociated'}")
    ```

---

### `ec2.allocate_address`
Allocate a new Elastic IP.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.allocate_address
    ```

=== "Python"

    ```python
    result = g.execute("ec2.allocate_address")
    print(f"Allocated {result.data['public_ip']} ({result.data['allocation_id']})")
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `domain` | `str` | `"vpc"` | `"vpc"` or `"standard"` |

---

### `ec2.release_address`
Release an Elastic IP.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.release_address --dry-run --param allocation_id=eipalloc-xyz
    ```

=== "Python"

    ```python
    result = g.execute("ec2.release_address", dry_run=True, allocation_id="eipalloc-xyz")
    result = g.execute("ec2.release_address", allocation_id="eipalloc-xyz")
    ```

---

### `ec2.associate_address`
Associate an Elastic IP with an instance.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.associate_address \
      --param allocation_id=eipalloc-xyz \
      --param instance_id=i-abc
    ```

=== "Python"

    ```python
    result = g.execute("ec2.associate_address", allocation_id="eipalloc-xyz", instance_id="i-abc")
    ```

---

### `ec2.disassociate_address`
Disassociate an Elastic IP.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run ec2.disassociate_address --param association_id=assoc-xyz
    ```

=== "Python"

    ```python
    result = g.execute("ec2.disassociate_address", association_id="assoc-xyz")
    ```
