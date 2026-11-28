"""Conservative enhancement for soft soil-sample images."""
import cv2
import numpy as np


def enhance_image(image_bytes: bytes, output_extension: str = ".jpg") -> bytes:
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Uploaded file is not a decodable image.")

    # Mild denoising, local contrast improvement, then unsharp masking.
    denoised = cv2.fastNlMeansDenoisingColored(image, None, 3, 3, 7, 21)
    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    lightness, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lightness = clahe.apply(lightness)
    contrasted = cv2.cvtColor(cv2.merge((lightness, a, b)), cv2.COLOR_LAB2BGR)
    blurred = cv2.GaussianBlur(contrasted, (0, 0), 1.2)
    sharpened = cv2.addWeighted(contrasted, 1.65, blurred, -0.65, 0)

    ext = output_extension.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    params = [cv2.IMWRITE_JPEG_QUALITY, 94] if ext in {".jpg", ".jpeg"} else []
    success, encoded = cv2.imencode(ext, sharpened, params)
    if not success:
        raise RuntimeError("Could not encode enhanced image.")
    return encoded.tobytes()
