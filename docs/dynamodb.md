# DynamoDB Modules

> Amazon DynamoDB — 11 modules across 3 categories.

???+ info "Python API setup"
    All examples below assume:

    ```python
    from gravel import Gravel

    g = Gravel(region="ap-south-1")
    ```

## Tables

### `dynamodb.list_tables`
List all DynamoDB tables.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.list_tables
    ```

=== "Python"

    ```python
    result = g.execute("dynamodb.list_tables")
    for table in result.data["tables"]:
        print(table)
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `max_results` | `int` | `100` | Max tables to return |

---

### `dynamodb.describe_table`
Get table details — status, item count, size, key schema.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.describe_table --param table_name=my-table
    ```

=== "Python"

    ```python
    result = g.execute("dynamodb.describe_table", table_name="my-table")
    t = result.data
    print(f"{t['table_name']}  {t['status']}  {t['item_count']} items  {t['size_bytes']} bytes")
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `table_name` | `str` | Yes | Name of the table |

---

### `dynamodb.create_table`
Create a new DynamoDB table.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.create_table \
      --param table_name=my-table \
      --param primary_key=id \
      --param primary_key_type=S
    ```

=== "Python"

    ```python
    # Simple primary key
    result = g.execute(
        "dynamodb.create_table",
        table_name="my-table",
        primary_key="id",
        primary_key_type="S",
        read_capacity=10,
        write_capacity=10,
    )

    # With sort key
    result = g.execute(
        "dynamodb.create_table",
        table_name="my-table",
        primary_key="id",
        primary_key_type="S",
        sort_key="created_at",
        sort_key_type="S",
    )
    ```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `table_name` | `str` | Required | Table name |
| `primary_key` | `str` | Required | Primary key attribute name |
| `primary_key_type` | `str` | `"S"` | Key type: `S`, `N`, or `B` |
| `sort_key` | `str \| None` | `None` | Sort key attribute name |
| `sort_key_type` | `str \| None` | `None` | Sort key type (`S`, `N`, `B`) |
| `key_schema` | `list[dict] \| None` | `None` | Full key schema (alternative) |
| `read_capacity` | `int` | `5` | Read capacity units |
| `write_capacity` | `int` | `5` | Write capacity units |

---

### `dynamodb.update_table`
Update throughput settings.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.update_table \
      --param table_name=my-table \
      --param read_capacity=10 \
      --param write_capacity=10
    ```

=== "Python"

    ```python
    result = g.execute(
        "dynamodb.update_table",
        table_name="my-table",
        read_capacity=10,
        write_capacity=20,
    )
    ```

---

### `dynamodb.delete_table`
Delete a table and all its data.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.delete_table --dry-run --param table_name=my-table
    gravel --region ap-south-1 run dynamodb.delete_table --param table_name=my-table
    ```

=== "Python"

    ```python
    g.execute("dynamodb.delete_table", dry_run=True, table_name="my-table")
    g.execute("dynamodb.delete_table", table_name="my-table")
    ```

---

## Items

### `dynamodb.put_item`
Insert or replace an item.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.put_item \
      --param table_name=my-table \
      --param item_json='{"id": {"S": "abc123"}, "name": {"S": "hello"}}'
    ```

=== "Python"

    ```python
    import json
    item = json.dumps({
        "id": {"S": "abc123"},
        "name": {"S": "hello"},
        "count": {"N": "42"},
    })
    result = g.execute("dynamodb.put_item", table_name="my-table", item_json=item)
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `table_name` | `str` | Yes | Table name |
| `item_json` | `str` | Yes | Item data as JSON (DynamoDB typed format) |

---

### `dynamodb.get_item`
Get an item by primary key.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.get_item \
      --param table_name=my-table \
      --param key_json='{"id": {"S": "abc123"}}'
    ```

=== "Python"

    ```python
    import json
    key = json.dumps({"id": {"S": "abc123"}})
    result = g.execute("dynamodb.get_item", table_name="my-table", key_json=key)
    if result.data["found"]:
        print(result.data["item"])
    ```

---

### `dynamodb.update_item`
Partially update an item using expressions.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.update_item \
      --param table_name=my-table \
      --param key_json='{"id": {"S": "abc123"}}' \
      --param update_expression='SET #name = :val' \
      --param expression_attributes='{"#name": "status"}' \
      --param expression_values='{":val": {"S": "active"}}'
    ```

=== "Python"

    ```python
    import json
    result = g.execute(
        "dynamodb.update_item",
        table_name="my-table",
        key_json=json.dumps({"id": {"S": "abc123"}}),
        update_expression="SET #status = :val",
        expression_attributes=json.dumps({"#status": "status"}),
        expression_values=json.dumps({":val": {"S": "active"}}),
    )
    ```

---

### `dynamodb.delete_item`
Delete an item by primary key.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.delete_item \
      --param table_name=my-table \
      --param key_json='{"id": {"S": "abc123"}}'
    ```

=== "Python"

    ```python
    import json
    result = g.execute(
        "dynamodb.delete_item",
        table_name="my-table",
        key_json=json.dumps({"id": {"S": "abc123"}}),
    )
    ```

---

## Querying

### `dynamodb.query`
Query a table by key condition.

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.query \
      --param table_name=my-table \
      --param key_condition_expression='id = :val' \
      --param expression_values_json='{":val": {"S": "abc123"}}'
    ```

=== "Python"

    ```python
    import json
    result = g.execute(
        "dynamodb.query",
        table_name="my-table",
        key_condition_expression="id = :val",
        expression_values_json=json.dumps({":val": {"S": "abc123"}}),
    )
    for item in result.data["items"]:
        print(item)
    ```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `table_name` | `str` | Yes | Table name |
| `key_condition_expression` | `str` | Yes | Key condition expression |
| `expression_values_json` | `str` | Yes | Expression values (JSON) |
| `expression_names_json` | `str \| None` | `None` | Expression attribute names |
| `filter_expression` | `str \| None` | `None` | Post-query filter |
| `max_results` | `int` | `100` | Max items to return |

---

### `dynamodb.scan`
Read all items in a table (inefficient for large tables).

=== "CLI"

    ```bash
    gravel --region ap-south-1 run dynamodb.scan --param table_name=my-table
    ```

=== "Python"

    ```python
    result = g.execute("dynamodb.scan", table_name="my-table")
    print(f"Found {result.data['total_count']} items")
    for item in result.data["items"]:
        print(item)
    ```
