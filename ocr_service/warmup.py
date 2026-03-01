"""Run at Docker build time to pre-download PaddleOCR model weights."""
import os
import tempfile

from PIL import Image
from paddleocr import PaddleOCR

ocr = PaddleOCR()
img = Image.new("RGB", (300, 60), color=(255, 255, 255))
tmp = tempfile.mktemp(suffix=".png")
img.save(tmp)
list(ocr.predict(input=tmp))
os.unlink(tmp)
print("PaddleOCR models pre-downloaded successfully.")
