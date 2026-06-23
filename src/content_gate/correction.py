"""Correction pipeline — auto-corrects content before validation.

Strategy (simple and reliable):
1. Replace product-level forbidden terms (via TermReplacer)
2. Replace brand-level common forbidden terms
3. Append missing brand name to title
4. Append missing product name to body
5. Repeat up to 2 rounds

If still failing after 2 rounds, returns a detailed failure report
with specific error categories for debugging.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import BrandConfig, ProductConfig
from .replacer import TermReplacer
from .validator import COMMON_FORBIDDEN_TERMS

# Corrections for brand-level common forbidden terms
_COMMON_FORBIDDEN_REPLACEMENTS: dict[str, str] = {
    "木质香": "木质调",
    "森林香": "清新植物气息",
}


@dataclass
class CorrectionResult:
    """Result of the correction pipeline.

    Attributes:
        passed: True if content passed all checks after correction.
        title: Corrected title.
        body: Corrected body text.
        changes: List of change descriptions for audit.
        rounds: Number of correction rounds executed.
        failed_rules: List of rules that still fail (only when passed=False).
        missing_required_terms: Terms required but not found (only when passed=False).
        forbidden_terms_found: Forbidden terms still present (only when passed=False).
    """

    passed: bool
    title: str
    body: str
    changes: list[dict] = field(default_factory=list)
    rounds: int = 0
    failed_rules: list[str] = field(default_factory=list)
    missing_required_terms: list[str] = field(default_factory=list)
    forbidden_terms_found: list[str] = field(default_factory=list)


class CorrectionPipeline:
    """Auto-correction pipeline with 2-round max and detailed failure reporting.

    Usage:
        pipeline = CorrectionPipeline(product, brand)
        result = pipeline.run(title, body)
        if result.passed:
            print(f"Corrected in {result.rounds} round(s)")
        else:
            print(f"Failed rules: {result.failed_rules}")
    """

    def __init__(self, product: ProductConfig, brand: BrandConfig):
        self.product = product
        self.brand = brand
        self.replacer = TermReplacer(product)

    def run(
        self, title: str, body: str, slot_contents: dict | None = None
    ) -> CorrectionResult:
        """Execute the correction pipeline (up to 2 rounds).

        Args:
            title: Title text (potentially missing brand name).
            body: Body text (potentially containing forbidden terms).
            slot_contents: Optional per-slot content map (for debugging).

        Returns:
            CorrectionResult with corrected content and audit trail.
        """
        changes: list[dict] = []

        for round_num in range(1, 3):
            round_changes: list[dict] = []

            # C1: Product-level forbidden term replacement
            body, rep_changes = self.replacer.replace(body)
            for c in rep_changes:
                round_changes.append({"rule": "forbidden_term", "detail": c})

            # C2: Brand-level common forbidden term replacement
            for old_word, replacement in _COMMON_FORBIDDEN_REPLACEMENTS.items():
                if old_word in body:
                    body = body.replace(old_word, replacement)
                    round_changes.append({
                        "rule": "common_forbidden_term",
                        "detail": f"Replaced common forbidden term: '{old_word}' → '{replacement or '(deleted)'}'",
                    })

            # C3: Missing brand name → append to title
            if self.brand.name not in body and self.brand.name not in title:
                title = title.rstrip() + f" | {self.brand.name}"
                round_changes.append({
                    "rule": "brand_name_missing",
                    "detail": f"Appended brand name to title: {self.brand.name}",
                })

            # C4: Missing product name → append to body
            if self.product.name not in body:
                body = body + f"\n\n「{self.product.name}」就是这样一款产品。"
                round_changes.append({
                    "rule": "product_name_missing",
                    "detail": f"Appended product name to body: {self.product.name}",
                })

            changes.extend(round_changes)

            # No changes this round → early success
            if not round_changes:
                return CorrectionResult(
                    passed=True,
                    title=title,
                    body=body,
                    changes=changes,
                    rounds=round_num,
                )

        # After 2 rounds, check what's still failing
        failed_rules: list[str] = []
        missing_terms: list[str] = []
        found_forbidden: list[str] = []

        if self.brand.name not in body and self.brand.name not in title:
            failed_rules.append("brand_name_missing")
            missing_terms.append(f"Brand name '{self.brand.name}'")

        if self.product.name not in body:
            failed_rules.append("product_name_missing")
            missing_terms.append(f"Product name '{self.product.name}'")

        for term in self.product.forbidden_terms:
            if term in body:
                failed_rules.append("forbidden_term_remaining")
                found_forbidden.append(term)

        for term in COMMON_FORBIDDEN_TERMS:
            if term in body:
                if "common_forbidden_remaining" not in failed_rules:
                    failed_rules.append("common_forbidden_remaining")
                found_forbidden.append(term)

        return CorrectionResult(
            passed=False,
            title=title,
            body=body,
            changes=changes,
            rounds=2,
            failed_rules=failed_rules,
            missing_required_terms=missing_terms,
            forbidden_terms_found=found_forbidden,
        )
