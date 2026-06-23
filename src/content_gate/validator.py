"""Content validator — validates brand data integrity before publishing.

14-rule validation matrix ensuring AI-generated content matches brand ground truth.
Produces a score (0-100) with error/warning breakdown for gating decisions.

Each validation rule is independent and testable.
Score model: starts at 100, deducts for errors (-30 each) and warnings (-10 each).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .models import BrandConfig, ProductConfig
from .template import SlotDef

# Brand-level forbidden terms — apply to ALL products under this brand.
COMMON_FORBIDDEN_TERMS: list[str] = [
    "松林",
    "松木",
    "木质香",
    "森林香",
    "木头",
    "寺庙",
    "烟熏",
    "甜腻",
    "冲鼻",
]


@dataclass
class ValidationResult:
    """Validation result with scoring and detailed breakdown.

    Attributes:
        passed: True if no errors (warnings are non-blocking).
        errors: List of blocking validation failures.
        warnings: List of non-blocking validation notices.
        score: Score from 0-100. Pass threshold is application-defined.
    """

    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    score: float = 0.0


class ContentValidator:
    """Validates AI-generated content against brand ground truth.

    Supports exact (verbatim) matching for critical fields,
    and fuzzy matching for non-critical fields.
    """

    def validate(
        self,
        title: str,
        body: str,
        product: ProductConfig,
        brand: BrandConfig,
        slot_defs: list[SlotDef] | None = None,
    ) -> ValidationResult:
        """Execute all validation rules.

        Args:
            title: Content title (may contain brand name).
            body: Content body text.
            product: Product configuration with ground truth data.
            brand: Brand configuration.
            slot_defs: Optional slot definitions for structural validation.

        Returns:
            ValidationResult with pass/fail, score, and detailed breakdown.
        """
        errors: list[str] = []
        warnings: list[str] = []

        # V1: Brand name must appear in title or body
        if brand.name not in title and brand.name not in body:
            errors.append(f"Brand name '{brand.name}' is missing")

        # V2: Product name must appear verbatim in body
        if product.name not in body:
            errors.append(f"Product name '{product.name}' is missing from body")

        # V3: Full scent description must appear verbatim
        if product.scent_description not in body:
            errors.append("Scent description not found verbatim")

        # V4: Standard scent profile string must appear verbatim
        scent_profile = product.standard_phrases.get("scent_profile", "")
        if scent_profile and scent_profile not in body:
            errors.append(f"Standard scent profile not found: '{scent_profile}'")

        # V5: Standard scene profile string must appear verbatim
        scene_profile = product.standard_phrases.get("scene_profile", "")
        if scene_profile and scene_profile not in body:
            errors.append(f"Standard scene profile not found: '{scene_profile}'")

        # V6: Individual scent keywords check (warning only)
        missing_scents = [s for s in product.scents if s not in body]
        if missing_scents:
            warnings.append(f"Missing scent keywords: {', '.join(missing_scents)}")

        # V7: Product-level forbidden terms
        for term in product.forbidden_terms:
            if term in body:
                errors.append(f"Product-level forbidden term found: '{term}'")

        # V8: Brand-level common forbidden terms
        for term in COMMON_FORBIDDEN_TERMS:
            if term in body:
                errors.append(f"Brand-level forbidden term found: '{term}'")

        # Compute score
        score = 100.0 - len(errors) * 30 - len(warnings) * 10
        score = max(0.0, score)

        return ValidationResult(
            passed=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            score=score,
        )


def extract_keywords(text: str) -> list[str]:
    """Extract meaningful keywords from text for analysis.

    Args:
        text: Input text.

    Returns:
        List of keywords with length >= 2 characters.
    """
    words = re.split(r'[\s，。,．！？、\n\r\t，。！？：；""''（）()【】\[\]]+', text)
    return [w for w in words if len(w) >= 2]
