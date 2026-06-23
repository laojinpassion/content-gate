"""Brand data models — load and validate brand/product configuration from YAML.

All brand fixed data lives in structured YAML files, never in AI prompts.
This ensures brand facts are immutable and auditable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ProductConfig:
    """Single product's brand-fixed data.

    All fields here are treated as ground truth.
    AI output is validated against these values — not the other way around.
    """

    id: str
    name: str
    wuxing: str
    scents: list[str]
    scent_description: str
    energy: str
    scenes: list[str]
    audience: str
    price: str
    format: str
    forbidden_terms: list[str]
    standard_phrases: dict[str, str]


@dataclass
class BrandConfig:
    """Brand-level configuration containing one or more products."""

    name: str
    tagline: str
    products: list[ProductConfig] = field(default_factory=list)

    def get_product(self, product_id: str) -> Optional[ProductConfig]:
        for p in self.products:
            if p.id == product_id:
                return p
        return None


def load_brand_config(path: str | Path) -> BrandConfig:
    """Load brand configuration from a YAML file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        BrandConfig with loaded products.

    Raises:
        FileNotFoundError: If the YAML file doesn't exist.
        KeyError: If required fields are missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Brand config not found: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    brand_raw = raw.get("brand", {})
    products_raw = raw.get("products", [])

    products = []
    for p in products_raw:
        products.append(ProductConfig(
            id=p["id"],
            name=p["name"],
            wuxing=p["wuxing"],
            scents=list(p.get("scents", [])),
            scent_description=p.get("scent_description", ""),
            energy=p.get("energy", ""),
            scenes=list(p.get("scenes", [])),
            audience=p.get("audience", ""),
            price=p.get("price", ""),
            format=p.get("format", ""),
            forbidden_terms=list(p.get("forbidden_terms", [])),
            standard_phrases=dict(p.get("standard_phrases", {})),
        ))

    return BrandConfig(
        name=brand_raw.get("name", ""),
        tagline=brand_raw.get("tagline", ""),
        products=products,
    )
