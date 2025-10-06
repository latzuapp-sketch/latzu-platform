# ✅ Latzu Platform - Checklist

## Setup (Primera vez)

```bash
□ git clone
□ cd latzu_platform
□ make setup
□ cp env.template env
□ Edit env (Neo4j credentials)
□ make migrate
□ poetry run python scripts/bootstrap_core_entities.py
□ make dev
□ Open http://localhost:8000/docs
```

## Daily Development

```bash
□ make dev                    # Start server
□ Edit code
□ make test                   # Run tests
□ git add .
□ git commit -m "..."
□ git push
```

## Before Deploy

```bash
□ make quality                # Lint + format + type-check
□ make test                   # All tests pass
□ make test-coverage          # Coverage > 80%
□ Update version in main.py
□ git tag v0.x.x
```

## Documentation

- **Quick Start** → README.md
- **Deep Dive** → SYSTEM_GUIDE.md
- **Commands** → QUICK_REFERENCE.md
- **This** → CHECKLIST.md

## Tests Status

✅ 32 tests passing (Oct 2025)

---

**Keep it simple. Keep it data-driven.**
