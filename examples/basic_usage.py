"""Basic usage example for Content Gate.

This example demonstrates:
1. Loading brand data
2. Validating AI-generated content
3. Auto-correcting issues
4. Checking validation reports
"""

import sys
from pathlib import Path

# Add src to path for direct script usage
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from content_gate import ContentValidator, CorrectionPipeline
from content_gate.models import load_brand_config


def main():
    # 1. Load brand data
    brand_file = Path(__file__).parent / "brand_data.yaml"
    brand = load_brand_config(str(brand_file))
    product = brand.get_product("wood_vitality")

    print(f"Brand: {brand.name}")
    print(f"Product: {product.name}")
    print(f"Scents: {', '.join(product.scents)}")
    print()

    # 2. Sample AI-generated content (with known issues)
    title = "打工人续命神器"
    body = """
每天加班到凌晨，脑子像糊了一层浆糊。
试了好多提神方法都不管用，直到朋友推荐了这款香薰。

打开盖子，松木和柑橘的味道扑面而来，瞬间清醒了。
放在办公桌上，加班闻着这个味道，工作效率提升不少。

你们加班时喜欢什么味道？评论区聊聊～
    """.strip()

    print(f"Original title: {title}")
    print(f"Original body snippet: {body[:60]}...")
    print()

    # 3. Auto-correct known issues
    print("--- Correction Pipeline ---")
    pipeline = CorrectionPipeline(product, brand)
    corrected = pipeline.run(title, body)

    print(f"Rounds: {corrected.rounds}")
    for c in corrected.changes:
        print(f"  - {c['detail']}")

    print(f"Corrected title: {corrected.title}")
    print()

    # 4. Validate corrected content
    print("--- Validation ---")
    validator = ContentValidator()
    result = validator.validate(corrected.title, corrected.body, product, brand)

    print(f"Passed: {result.passed}")
    print(f"Score: {result.score:.0f}/100")
    if result.errors:
        print(f"Errors ({len(result.errors)}):")
        for e in result.errors:
            print(f"  ❌ {e}")
    if result.warnings:
        print(f"Warnings ({len(result.warnings)}):")
        for w in result.warnings:
            print(f"  ⚠️  {w}")

    print()
    if result.passed:
        print("✅ All checks passed. Content is safe to publish.")
    else:
        print("❌ Content contains issues. Review before publishing.")


if __name__ == "__main__":
    main()
