import os
import uuid
from pathlib import Path

from flask import Flask, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename

from detector import analyze_image, analyze_video, SUPPORTED_IMAGE_EXTENSIONS, SUPPORTED_VIDEO_EXTENSIONS

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("DEEPSHIELD_SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB maximum upload

ALLOWED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | SUPPORTED_VIDEO_EXTENSIONS


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    uploaded = request.files.get("media")

    if uploaded is None or uploaded.filename == "":
        flash("Please choose an image or video first.", "error")
        return redirect(url_for("index"))

    if not allowed_file(uploaded.filename):
        flash("Unsupported file type. Please upload JPG, PNG, WEBP, MP4, MOV, or AVI.", "error")
        return redirect(url_for("index"))

    original_name = secure_filename(uploaded.filename)
    extension = Path(original_name).suffix.lower()
    saved_name = f"{uuid.uuid4().hex}{extension}"
    saved_path = UPLOAD_DIR / saved_name

    try:
        uploaded.save(saved_path)

        if extension in SUPPORTED_IMAGE_EXTENSIONS:
            result = analyze_image(saved_path)
            media_type = "Image"
        else:
            result = analyze_video(saved_path)
            media_type = "Video"

        return render_template(
            "result.html",
            result=result,
            media_type=media_type,
            original_name=original_name,
        )
    except Exception as exc:
        app.logger.exception("Media analysis failed")
        flash(
            "Analysis could not be completed. Check your internet connection and model setup, "
            "then try again. Details: " + str(exc)[:250],
            "error",
        )
        return redirect(url_for("index"))
    finally:
        try:
            saved_path.unlink(missing_ok=True)
        except OSError:
            app.logger.warning("Could not remove temporary upload: %s", saved_path)


@app.errorhandler(413)
def file_too_large(_error):
    flash("File is too large. The maximum upload size is 100 MB.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Run locally only. For deployment, use a production WSGI server.
    app.run(host="127.0.0.1", port=5000, debug=False)
