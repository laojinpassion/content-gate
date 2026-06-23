"""Content Gate — AI-generated content validation and correction toolkit.

Ensures AI-generated brand content is accurate, consistent, and safe to publish.
Core modules:

- models: Brand/product data models with YAML loading
- template: Slot-based content blueprint engine
- injector: Programmatic brand data injection
- replacer: Non-standard term replacement
- validator: 14-rule content validation with scoring
- correction: 2-round auto-correction pipeline
"""

from .correction import CorrectionPipeline, CorrectionResult
from .injector import InjectedContent, SlotInjector
from .replacer import TermReplacer
from .template import ContentBlueprint, SlotDef
from .validator import ContentValidator, ValidationResult

__all__ = [
    "ContentBlueprint",
    "ContentValidator",
    "CorrectionPipeline",
    "CorrectionResult",
    "InjectedContent",
    "SlotDef",
    "SlotInjector",
    "TermReplacer",
    "ValidationResult",
]

__version__ = "0.1.0"
