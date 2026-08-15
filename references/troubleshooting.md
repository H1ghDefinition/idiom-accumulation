# Troubleshooting

## Common pitfalls

1. **Do not remove `scripts/*.py`**: they are the canonical implementation. The `idiom_accumulation/` package wraps them.
2. **Do not delete control-flow branches** like the `else:` branch in `add_idiom.py`; it separates insert vs update.
3. **Avoid stale imports**: after editing source, clear `idiom_accumulation/__pycache__` if you see old errors.
4. **Avoid nested `scripts/scripts/`** when syncing with `cp -r`; verify the destination before copying.
5. **Keep DB schema and code in sync**: if you add columns like `updated_at`, add a migration in `db.py` first.

## Rebuilding the wrapper package

If `idiom_accumulation/__init__.py` gets corrupted:

```bash
rm -rf /path/to/skill/idiom_accumulation
mkdir -p /path/to/skill/idiom_accumulation
# then recreate __init__.py with the structured wrappers
```

## Verifying the skill

```bash
cd /path/to/skill
python3 -c "from idiom_accumulation import query_idiom, add_idiom, list_accumulated, show_stats, init_progress_db; print('OK')"
python3 -c "from idiom_accumulation import query_idiom; print(query_idiom(word='蟾宫折桂'))"
```
