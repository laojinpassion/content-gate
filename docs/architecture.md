# Architecture Overview

Content Gate uses a layered pipeline architecture. Each layer has a single responsibility,
and data flows through them in sequence.

## Pipeline Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ Layer 0: Brand Data (YAML)                                      │
│  Structured ground truth — never modified by AI                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│ Layer 1: Template Engine (template.py)                          │
│  ContentBlueprint + SlotDef — defines content structure          │
│  Each slot: free (AI) / fixed_anchor / fixed_content / footer   │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│ Layer 2: AI Generation (external)                               │
│  Produces RawContent — ONLY free slots, NO brand data           │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│ Layer 3: SlotInjector (injector.py)                             │
│  Assembles complete content: brand data + AI output             │
│  Deterministic — no regex, no pattern matching                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│ Layer 4: CorrectionPipeline (correction.py)                     │
│  Auto-corrects: forbidden terms → brand standard terms          │
│  Appends missing brand/product names                            │
│  Max 2 rounds, then detailed failure report                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│ Layer 5: ContentValidator (validator.py)                        │
│  14-rule validation matrix                                      │
│  Score: 0-100 (errors=-30, warnings=-10)                         │
│  Gate decision: pass / flag-for-review / reject                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌───────▼───────┐
                    │  Final Output  │
                    │  or Rejection  │
                    └───────────────┘
```

## Design Principles

### 1. Data over Prompt
Brand facts (product names, scent descriptions, forbidden terms) live in structured YAML
files, never in AI prompts. This guarantees consistency regardless of AI model or version.

### 2. Program over AI
If a rule can be enforced programmatically (e.g., "product name must appear verbatim"),
the program enforces it. AI only generates creative content in bounded free-slot zones.

### 3. Layered Defense
Each layer has exactly one job:
- Template → structure
- Injector → assembly
- Corrector → cleanup
- Validator → gate

### 4. Fail Safe
When uncertain, reject with a detailed report. Never guess, never approximate.

## Key Design Decisions

### Why slots instead of regex?
Regex injection was fragile — AI output variations broke 30% of matches.
Slots provide deterministic assembly: the program controls exactly where brand data goes.

### Why YAML for brand data?
YAML is human-readable, version-controllable, and requires no database.
A non-technical brand manager can edit product data directly.

### Why max 2 correction rounds?
After 2 rounds, if issues persist, the content fundamentally doesn't match
brand guidelines. Better to reject and regenerate than to force-fit corrections.

### Why a score (0-100) instead of pass/fail?
A score allows nuanced gating: perfect = auto-publish, 60-89 = flag for human review,
below 60 = reject. Production systems need this granularity.
