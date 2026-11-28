"""Compatibility wrapper used by the scan upload route."""
from services.blur_detection import detect_blur
from services.image_enhancement import enhance_image


def check_and_enhance(image_bytes, output_extension=".jpg"):
    quality = detect_blur(image_bytes)
    enhanced = quality["blur_detected"]
    result = enhance_image(image_bytes, output_extension) if enhanced else image_bytes
    return result, enhanced, quality["blur_score"]
