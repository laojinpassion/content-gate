# Content Gate — AI-Generated Content Validation & Correction Toolkit

Content Gate is a Python toolkit that ensures AI-generated brand content is **accurate, consistent, and safe to publish**. It catches hallucinations, fixes non-standard terminology, and enforces brand rules — **before** content goes live.

## Why Content Gate?

AI models hallucinate. They invent product names, swap scents, and create pricing that doesn't exist. In brand content production, every mistake costs trust.

Content Gate solves this with a **zero-deviation pipeline**:

```
AI Output → Slot Injection → Auto-Correction → Validation → Gate Decision
```

Instead of asking AI to "be more careful," Content Gate treats brand data as immutable — code, not prompt.

## Core Components

| Module | Lines | Responsibility |
|--------|-------|---------------|
| `template.py` | 117 | Slot-based content blueprint engine |
| `injector.py` | 112 | Programmatic brand data injection |
| `validator.py` | 121 | 14-rule content validation with scoring |
| `correction.py` | 145 | 2-round auto-correction pipeline |
| `replacer.py` | 64 | Non-standard term replacement |
| **Total** | **~1000 lines** | **Pure Python, zero external LLM dependency** |

## Quick Start

```bash
pip install content-gate
```

```python
from content_gate import ContentValidator, CorrectionPipeline
from content_gate.models import load_brand_config

# Load brand data
brand = load_brand_config("examples/brand_data.yaml")
product = brand.get_product("wood_vitality")

# Validate content
validator = ContentValidator()
result = validator.validate(
    title="下午3点的清醒秘诀 | 蕴时",
    body="... your AI-generated content here ...",
    product=product,
    brand=brand,
)

print(f"Score: {result.score}/100")
print(f"Errors: {result.errors}")

# Auto-correct issues
pipeline = CorrectionPipeline(product, brand)
corrected = pipeline.run(title, body)
print(f"Corrected: {corrected.passed}")
```

## What It Validates

- **Brand name** must appear in title or body
- **Product name** must match exactly (no paraphrasing)
- **Scent profile** must match brand data verbatim
- **Forbidden terms** are blocked (both product-level and brand-level)
- **Scene tags** must use official vocabulary
- **Content structure** must match the defined slot blueprint

Each validation produces a **score** (0-100) with clear error/warning breakdown.

## Use Cases

- **Brands** — Ensure AI-generated product descriptions never misrepresent your products
- **Content teams** — Automate quality review before publishing AI-assisted copy
- **AI tool builders** — Add a quality gate to your content generation pipeline
- **E-commerce** — Validate product listings at scale

## Design Philosophy

1. **Data over Prompt** — Brand facts live in code, not in AI instructions
2. **Program over AI** — If a rule can enforce correctness, never let AI decide
3. **Layered Defense** — Each layer (slot → inject → correct → validate → gate) has one job
4. **Fail Safe** — Reject, don't guess. When uncertain, block and report

## Documentation

- [Architecture Overview](docs/architecture.md) — system design and pipeline flow
- [CONTRIBUTING.md](CONTRIBUTING.md) — development setup and guidelines
- [CHANGELOG.md](CHANGELOG.md) — version history
- [SECURITY.md](SECURITY.md) — security policy

## License

MIT
