"""SlotInjector — assemble complete content from blueprint, product data, and AI output.

This module replaces regex-based injection with deterministic slot-driven assembly.
AI output contains ONLY free-slot content. All fixed fields are injected programmatically.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import BrandConfig, ProductConfig
from .template import ContentBlueprint, SlotDef


@dataclass
class InjectedContent:
    """Complete content after injection.

    Attributes:
        title: Rendered title with brand data.
        body: Complete body text with all slots filled.
        slot_contents: Mapping of slot key → rendered content for audit.
        interaction_suggestions: AI-generated interaction suggestions.
        variables: AI-generated metadata variables.
    """

    title: str
    body: str
    slot_contents: dict[str, str] = field(default_factory=dict)
    interaction_suggestions: list[dict] = field(default_factory=list)
    variables: dict[str, str] = field(default_factory=dict)


class SlotInjector:
    """Assembles complete content by injecting brand data into a blueprint.

    Usage:
        blueprint = xhs_story_blueprint()
        injector = SlotInjector(blueprint, product, brand)
        injected = injector.inject(ai_output)
    """

    def __init__(
        self, blueprint: ContentBlueprint, product: ProductConfig, brand: BrandConfig
    ):
        self.blueprint = blueprint
        self.product = product
        self.brand = brand

    def inject(self, ai_output: dict) -> InjectedContent:
        """Assemble complete content from AI output and brand data.

        Args:
            ai_output: Dict from AI generation containing only free-slot keys
                       (e.g., title_core, hook, experience, cta).

        Returns:
            InjectedContent with title, body, and per-slot audit trail.
        """
        title = self._render_title(ai_output.get("title_core", ""))

        body_parts: list[str] = []
        slot_contents: dict[str, str] = {}

        for slot in self.blueprint.slots:
            content = self._render_slot(slot, ai_output)
            if content:
                body_parts.append(content)
                slot_contents[slot.key] = content

        body = "\n\n".join(body_parts)

        return InjectedContent(
            title=title,
            body=body,
            slot_contents=slot_contents,
            interaction_suggestions=ai_output.get("interaction_suggestions", []),
            variables=ai_output.get("variables", {}),
        )

    def _render_slot(self, slot: SlotDef, ai_output: dict) -> str:
        if slot.slot_type == "free":
            return ai_output.get(slot.key, "")

        if slot.slot_type == "fixed_anchor":
            value = getattr(self.product, slot.product_field, "") if slot.product_field else ""
            return self._anchor_template(slot.key, value)

        if slot.slot_type == "fixed_content":
            return getattr(self.product, slot.product_field, "") if slot.product_field else ""

        if slot.slot_type == "fixed_computed":
            return self._compute_slot(slot)

        if slot.slot_type == "footer":
            text = slot.template_str or ""
            text = text.replace("{{BRAND_NAME}}", self.brand.name)
            text = text.replace("{{TAGLINE}}", self.brand.tagline)
            text = text.replace("{{PRODUCT_NAME}}", self.product.name)
            return text

        return ""

    def _compute_slot(self, slot: SlotDef) -> str:
        if slot.key == "scent_profile":
            return self.product.standard_phrases.get("scent_profile", "")
        if slot.key == "scene_tag":
            scene_val = self.product.standard_phrases.get("scene_profile", "")
            return f"适用场景：{scene_val}" if scene_val else ""
        return ""

    def _anchor_template(self, key: str, value: str) -> str:
        templates = {
            "product_intro": f"直到我遇到了「{value}」……",
        }
        return templates.get(key, value)

    def _render_title(self, title_core: str) -> str:
        template = self.blueprint.title_template
        if "{title_core}" in template:
            template = template.replace("{title_core}", title_core)
        template = template.replace("{{BRAND_NAME}}", self.brand.name)
        return template
