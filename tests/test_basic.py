"""Basic tests for Content Gate validator and correction pipeline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from content_gate import ContentValidator, CorrectionPipeline
from content_gate.models import BrandConfig, ProductConfig


def make_test_product() -> ProductConfig:
    return ProductConfig(
        id="test_oak",
        name="橡木·呼吸",
        wuxing="木",
        scents=["檀香", "雪松", "橙花"],
        scent_description="檀香的沉稳包裹着雪松的清新，橙花点亮了整个空间。",
        energy="宁静、沉淀、呼吸",
        scenes=["冥想", "阅读", "独处"],
        audience="追求内心平静的都市人",
        price="¥158",
        format="香薰蜡烛",
        forbidden_terms=["寺庙", "烟熏"],
        standard_phrases={
            "scent_profile": "檀香+雪松+橙花",
            "scene_profile": "冥想/独处",
        },
    )


def make_test_brand(product: ProductConfig) -> BrandConfig:
    return BrandConfig(
        name="山间集",
        tagline="在山间 · 深呼吸",
        products=[product],
    )


def test_validation_passes():
    """Content with correct brand data should pass validation."""
    product = make_test_product()
    brand = make_test_brand(product)

    title = "山间集 | 独处时光的秘密"
    body = """
直到我遇到了「橡木·呼吸」……
檀香+雪松+橙花
檀香的沉稳包裹着雪松的清新，橙花点亮了整个空间。
适用场景：冥想/独处
用了两周，每晚阅读时点一会，整个房间安静又温暖。
    """.strip()

    validator = ContentValidator()
    result = validator.validate(title, body, product, brand)

    assert result.passed, f"Expected pass, got errors: {result.errors}"
    print("✅ test_validation_passes")


def test_validation_fails_missing_brand():
    """Missing brand name should fail validation."""
    product = make_test_product()
    brand = make_test_brand(product)

    title = "独处时光的秘密"
    body = "这是一款香薰蜡烛。"
    validator = ContentValidator()
    result = validator.validate(title, body, product, brand)

    assert not result.passed
    assert any("brand name" in e.lower() for e in result.errors)
    print("✅ test_validation_fails_missing_brand")


def test_validation_fails_forbidden_term():
    """Forbidden terms should fail validation."""
    product = make_test_product()
    brand = make_test_brand(product)

    title = "山间集 | 独处时光"
    body = "这款蜡烛有寺庙的宁静感。"
    validator = ContentValidator()
    result = validator.validate(title, body, product, brand)

    assert not result.passed
    assert any("forbidden" in e.lower() for e in result.errors)
    print("✅ test_validation_fails_forbidden_term")


def test_correction_fixes_forbidden_terms():
    """Correction pipeline should replace forbidden terms."""
    product = make_test_product()
    brand = make_test_brand(product)
    pipeline = CorrectionPipeline(product, brand)

    title = "独处时光"
    body = "松林和寺庙的味道让人安静。"

    result = pipeline.run(title, body)

    # Should have replaced 松林→尤加利 and 寺庙→(deleted)
    assert "松林" not in result.body
    assert "寺庙" not in result.body
    print("✅ test_correction_fixes_forbidden_terms")


def test_correction_appends_missing_brand():
    """Missing brand name should be appended to title."""
    product = make_test_product()
    brand = make_test_brand(product)
    pipeline = CorrectionPipeline(product, brand)

    title = "独处时光的秘密"
    body = "这是一款香薰蜡烛。"

    result = pipeline.run(title, body)

    assert brand.name in result.title
    print("✅ test_correction_appends_missing_brand")


if __name__ == "__main__":
    test_validation_passes()
    test_validation_fails_missing_brand()
    test_validation_fails_forbidden_term()
    test_correction_fixes_forbidden_terms()
    test_correction_appends_missing_brand()
    print("\n🎉 All tests passed!")
