"""Image sharpness assessment using Laplacian variance."""
import cv2
import numpy as np

# Tuneable default: values below this threshold are treated as potentially blurry.
BLUR_THRESHOLD = 100.0


def detect_blur(image_bytes: bytes, threshold: float = BLUR_THRESHOLD) -> dict:
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Uploaded file is not a decodable image.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    return {
        "blur_detected": score < float(threshold),
        "blur_score": round(score, 2),
        "threshold": float(threshold),
    }
