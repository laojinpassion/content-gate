"""Command-line interface for Content Gate validation.

Usage:
    content-gate validate --title "..." --body "..." --brand brand_data.yaml --product wood_vitality
    content-gate check-config brand_data.yaml
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .correction import CorrectionPipeline
from .models import BrandConfig, ProductConfig, load_brand_config
from .validator import ContentValidator


def setup_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Content Gate — AI content validation toolkit"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # validate command
    val = sub.add_parser("validate", help="Validate content against brand data")
    val.add_argument("--title", required=True, help="Content title")
    val.add_argument("--body", required=True, help="Content body text")
    val.add_argument("--brand", required=True, help="Path to brand YAML file")
    val.add_argument("--product", required=True, help="Product ID")
    val.add_argument("--auto-correct", action="store_true", help="Attempt auto-correction before validation")

    # check-config command
    ck = sub.add_parser("check-config", help="Validate a brand data YAML file")
    ck.add_argument("brand_file", help="Path to brand YAML file")

    return parser


def cmd_validate(args: argparse.Namespace) -> int:
    brand = load_brand_config(args.brand)
    product = brand.get_product(args.product)
    if not product:
        print(f"Error: Product '{args.product}' not found in brand config")
        print(f"Available: {[p.id for p in brand.products]}")
        return 1

    title = args.title
    body = args.body

    if args.auto_correct:
        pipeline = CorrectionPipeline(product, brand)
        result = pipeline.run(title, body)
        title = result.title
        body = result.body
        if result.changes:
            print("Corrections applied:")
            for c in result.changes:
                print(f"  - {c['detail']}")

    validator = ContentValidator()
    result = validator.validate(title, body, product, brand)

    report = {
        "passed": result.passed,
        "score": result.score,
        "errors": result.errors,
        "warnings": result.warnings,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if result.passed else 1


def cmd_check_config(args: argparse.Namespace) -> int:
    path = Path(args.brand_file)
    if not path.exists():
        print(f"Error: File not found: {path}")
        return 1

    try:
        brand = load_brand_config(str(path))
    except Exception as e:
        print(f"Error loading config: {e}")
        return 1

    print(f"Brand: {brand.name}")
    print(f"Tagline: {brand.tagline}")
    print(f"Products ({len(brand.products)}):")
    for p in brand.products:
        print(f"  - {p.id}: {p.name} (scents: {', '.join(p.scents)})")
        print(f"    forbidden: {p.forbidden_terms}")
    return 0


def main() -> int:
    parser = setup_parser()
    args = parser.parse_args()

    if args.command == "validate":
        return cmd_validate(args)
    elif args.command == "check-config":
        return cmd_check_config(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
