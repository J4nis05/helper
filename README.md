# helper
Python Helper Package


## Installing

```sh
pip install -e git+https://github.com/J4nis05/helper.git#egg=helper
```

## Updating

```sh
pip install --upgrade --force-reinstall git+https://github.com/J4nis05/helper.git#egg=helper
```

## Inspecting objects

`Util.obj_props` returns a dictionary with `functions` and `variables` sections.
It accepts functions, classes, instances, modules, and built-in values.

```python
import json
from helper import Util

class Example:
    count = 3

    def greet(self, who="world"):
        return f"Hello, {who}"

props = Util.obj_props(Example())
print(json.dumps(props, indent=2, allow_nan=False))
# {
#   "functions": {"greet": {"signature": "(self, who='world')"}},
#   "variables": {"count": {"type": "int", "value": 3}}
# }
```

Use `include_private=True` to include underscore-prefixed names. `max_depth=3`
sets the container snapshot depth. Each container is limited to 100 entries.
Cycles, depth limits and truncation have explicit markers. Non-string dictionary
keys use a `$entries` array of key/value pairs. Non-finite floats become strings;
bytes use a bounded repr string. Other nested objects become type placeholders.
A direct built-in value is included as `variables["value"]`; its original variable
name cannot be recovered. Functions with unavailable signatures use `None`.

Properties and descriptors are not evaluated, including slot descriptors.
Method signatures retain `self` or `cls`. This is for trusted objects, not a
sandbox: `dir()` and signature inspection can execute custom code. Output may
contain secrets from public attributes; review it before logging or sharing.

## Tests

```sh
python -m unittest discover -s tests -v
```