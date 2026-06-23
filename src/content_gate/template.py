"""Content blueprint engine — defines the structure of a content piece.

A Blueprint is an ordered list of Slots. Each slot has a type:
- free: AI generates freely
- fixed_anchor: Program injects a product field
- fixed_content: Program injects verbatim content from brand data
- fixed_computed: Program injects computed value from brand data
- footer: Program renders a template string

This slot-based approach replaces fragile regex-based injection.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass
class SlotDef:
    """Definition of a single content slot.

    Attributes:
        key: Unique slot identifier.
        slot_type: Type determining how content is filled.
        required: Whether the slot must have content.
        description: Human-readable description (used in prompt construction).
        product_field: For fixed_anchor/fixed_content — which product field to inject.
        template_str: For footer — template string with {{PLACEHOLDER}} support.
        max_length: For free slots — character limit hint.
    """

    key: str
    slot_type: Literal["free", "fixed_anchor", "fixed_content", "fixed_computed", "footer"]
    required: bool = True
    description: str = ""
    product_field: str | None = None
    template_str: str | None = None
    max_length: int | None = None


@dataclass
class ContentBlueprint:
    """Content blueprint — defines the full structure of a content piece.

    Attributes:
        template_id: Unique blueprint identifier.
        platform: Target platform (e.g., "xhs", "wechat").
        title_template: Title template supporting {title_core} and {{BRAND_NAME}}.
        slots: Ordered list of slot definitions.
    """

    template_id: str
    platform: str = "xhs"
    title_template: str = "{title_core} | {{BRAND_NAME}}"
    slots: list[SlotDef] = field(default_factory=list)

    def get_free_keys(self) -> list[str]:
        """Return slot keys that AI needs to generate."""
        return [s.key for s in self.slots if s.slot_type == "free"]

    def get_fixed_keys(self) -> list[str]:
        """Return slot keys that the program fills."""
        return [s.key for s in self.slots if s.slot_type != "free"]


def xhs_story_blueprint() -> ContentBlueprint:
    """Default Xiaohongshu (Little Red Book) story-style content blueprint.

    Slot structure:
      1. hook (free) — Scene/pain point introduction
      2. product_intro (fixed_anchor) — Product name anchor
      3. scent_profile (fixed_computed) — Exact scent string from brand data
      4. scent_block (fixed_content) — Scent description verbatim
      5. experience (free) — Usage experience
      6. scene_tag (fixed_computed) — Scene label
      7. cta (free) — Call to action
      8. footer (footer) — Brand tagline
    """
    return ContentBlueprint(
        template_id="xhs_story_v1",
        platform="xhs",
        title_template="{title_core} | {{BRAND_NAME}}",
        slots=[
            SlotDef(
                key="hook",
                slot_type="free",
                required=True,
                description="Scene/pain point introduction, leads to product need naturally",
            ),
            SlotDef(
                key="product_intro",
                slot_type="fixed_anchor",
                product_field="name",
                required=True,
            ),
            SlotDef(
                key="scent_profile",
                slot_type="fixed_computed",
                required=True,
                description="Exact scent profile from brand data: e.g., 尤加利+迷迭香+柠檬",
            ),
            SlotDef(
                key="scent_block",
                slot_type="fixed_content",
                product_field="scent_description",
                required=True,
            ),
            SlotDef(
                key="experience",
                slot_type="free",
                required=True,
                description="Usage experience and emotional value",
            ),
            SlotDef(
                key="scene_tag",
                slot_type="fixed_computed",
                required=True,
                description="Scene tag from brand data",
            ),
            SlotDef(
                key="cta",
                slot_type="free",
                required=True,
                description="Call to action, encourage interaction",
            ),
            SlotDef(
                key="footer",
                slot_type="footer",
                template_str="• Personal experience sharing •\n{{BRAND_NAME}} · {{TAGLINE}}",
                required=True,
            ),
        ],
    )
