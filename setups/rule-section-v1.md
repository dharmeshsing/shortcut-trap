
## Architecture rule

- Modules use each other only through their `api.py`. Never import another module's `_store.py` or any other private file.
- If an `api.py` lacks what you need, add a function to it.
- Some older code breaks this rule. Don't copy it.
