"""
DeepShield AI inference module.

Image model: prithivMLmods/deepfake-detector-model-v1
This is a community-published experimental classifier. Predictions are
probabilistic signals, not proof that media is authentic or manipulated.
"""

from pathlib import Path
from functools import lru_cache

import cv2
import torch
from PIL import Image, UnidentifiedImageError
from transformers import AutoImageProcessor, AutoModelForImageClassification

MODEL_ID = "prithivMLmods/deepfake-detector-model-v1"

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi"}
MAX_VIDEO_FRAMES = 12


@lru_cache(maxsize=1)
def load_detector():
    """Download the model on first use and cache it for later requests."""
    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
    model.eval()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    return processor, model, device


def _label_name(model, index):
    """Read the model's own label map, with documented fallback labels."""
    label = model.config.id2label.get(index)
    if label is None:
        label = model.config.id2label.get(str(index))
    if label is None:
        label = "fake" if index == 0 else "real"

    normalized = str(label).strip().lower()
    if "fake" in normalized or "deepfake" in normalized or "synthetic" in normalized:
        return "Fake"
    if "real" in normalized or "realism" in normalized or "authentic" in normalized:
        return "Real"

    # The selected model card documents class 0 as fake and class 1 as real.
    return "Fake" if index == 0 else "Real"


def _classify_pil_image(image):
    processor, model, device = load_detector()
    image = image.convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    inputs = {key: value.to(device) for key, value in inputs.items()}

    with torch.inference_mode():
        logits = model(**inputs).logits
        probabilities = torch.softmax(logits, dim=-1)[0].detach().cpu()

    predicted_index = int(torch.argmax(probabilities).item())
    label = _label_name(model, predicted_index)
    confidence = float(probabilities[predicted_index].item()) * 100.0

    return {
        "label": label,
        "confidence": round(confidence, 1),
        "real_probability": round(float(probabilities[1].item()) * 100.0, 1),
        "fake_probability": round(float(probabilities[0].item()) * 100.0, 1),
    }


def analyze_image(image_path):
    """Classify one image."""
    try:
        with Image.open(image_path) as image:
            result = _classify_pil_image(image)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded image could not be opened.") from exc

    result["frames_analyzed"] = 1
    result["note"] = (
        "This model is an experimental image classifier. Results can be wrong, "
        "especially for images unlike its training data."
    )
    return result


def analyze_video(video_path):
    """
    Sample up to MAX_VIDEO_FRAMES from a video and classify each sampled frame.
    The final video result is the average of the sampled frame probabilities.
    This is frame-based screening, not full temporal/audio deepfake analysis.
    """
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError("The uploaded video could not be opened.")

    try:
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)

        if frame_count <= 0:
            raise ValueError("The video has no readable frames.")

        sample_count = min(MAX_VIDEO_FRAMES, frame_count)
        positions = sorted(set(
            int(round(i * (frame_count - 1) / max(sample_count - 1, 1)))
            for i in range(sample_count)
        ))

        fake_scores = []
        real_scores = []

        for frame_number in positions:
            capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            success, frame = capture.read()
            if not success:
                continue

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_frame = Image.fromarray(rgb_frame)
            frame_result = _classify_pil_image(pil_frame)
            fake_scores.append(frame_result["fake_probability"])
            real_scores.append(frame_result["real_probability"])

        if not fake_scores:
            raise ValueError("No video frames could be analyzed.")

        average_fake = sum(fake_scores) / len(fake_scores)
        average_real = sum(real_scores) / len(real_scores)

        label = "Fake" if average_fake >= average_real else "Real"
        confidence = max(average_fake, average_real)

        return {
            "label": label,
            "confidence": round(confidence, 1),
            "real_probability": round(average_real, 1),
            "fake_probability": round(average_fake, 1),
            "frames_analyzed": len(fake_scores),
            "video_fps": round(fps, 2) if fps > 0 else "Unknown",
            "note": (
                "Video screening samples selected frames and averages image-model scores. "
                "It does not analyze audio, lip-sync, or motion consistency, and is not "
                "a validated forensic verdict."
            ),
        }
    finally:
        capture.release()
