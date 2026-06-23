"""Non-standard term replacer — replaces AI output approximations with brand-standard terms.

AI models often use synonyms or approximations for brand-specific terminology.
This module corrects those before validation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import ProductConfig


@dataclass
class ReplacementRule:
    """A single replacement rule.

    Attributes:
        pattern: Text pattern to match (supports regex when regex=True).
        replacement: Replacement text (empty string = delete).
        regex: Whether to treat pattern as a regular expression.
    """

    pattern: str
    replacement: str
    regex: bool = False


class TermReplacer:
    """Replaces non-standard expressions with brand-standard terminology.

    Rules are dynamically built from product configuration:
    - Common scent approximations (e.g., "松林" → "尤加利")
    - Product-specific forbidden terms
    """

    def __init__(self, product: ProductConfig):
        self.product = product
        self._rules = self._build_rules()

    def _build_rules(self) -> list[ReplacementRule]:
        rules = []

        # Common scent name replacements
        scent_replacements = [
            ("松林", "尤加利"),
            ("松木", "尤加利"),
            ("柑橘调", "柠檬的明亮"),
            ("柑橘", "柠檬"),
            ("木头", "檀香"),
            ("寺庙", ""),
            ("烟熏", ""),
        ]
        for old, new in scent_replacements:
            if old not in self.product.name:
                rules.append(ReplacementRule(pattern=old, replacement=new))

        # Product-specific forbidden terms (unless they're part of product name)
        for term in self.product.forbidden_terms:
            if term not in self.product.name:
                rules.append(ReplacementRule(pattern=term, replacement=""))

        return rules

    def replace(self, text: str) -> tuple[str, list[str]]:
        """Execute all replacement rules on the text.

        Args:
            text: Input text (e.g., AI-generated body content).

        Returns:
            Tuple of (corrected_text, list_of_change_descriptions).
        """
        changes: list[str] = []
        for rule in self._rules:
            if rule.pattern in text or (rule.regex and re.search(rule.pattern, text)):
                old_text = text
                if rule.regex:
                    text = re.sub(rule.pattern, rule.replacement, text)
                else:
                    text = text.replace(rule.pattern, rule.replacement)
                if text != old_text:
                    changes.append(
                        f"Replaced '{rule.pattern}' → '{rule.replacement or '(deleted)'}'"
                    )
        return text, changes
