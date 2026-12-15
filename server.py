import os
import uuid
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024

API_BASE = "https://api.magichour.ai"
API_KEY = os.getenv("MAGIC_HOUR_API_KEY")

ALLOWED_VIDEO = {"mp4", "m4v", "mov", "webm"}
ALLOWED_IMAGE = {"png", "jpg", "jpeg", "webp"}

def headers():
    if not API_KEY:
        raise Exception("Magic Hour API key is not configured.")
    return {"Authorization": f"Bearer {API_KEY}"}

def extension(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

def upload_to_magic_hour(file, file_type):
    ext = extension(file.filename)

    if file_type == "video" and ext not in ALLOWED_VIDEO:
        raise ValueError("Unsupported video format.")
    if file_type == "image" and ext not in ALLOWED_IMAGE:
        raise ValueError("Unsupported image format.")

    response = requests.post(
        f"{API_BASE}/v1/files/upload-urls",
        headers={**headers(), "Content-Type": "application/json"},
        json={"items": [{"type": file_type, "extension": ext}]},
        timeout=30
    )
    response.raise_for_status()

    item = response.json()["items"][0]

    upload_response = requests.put(
        item["upload_url"],
        data=file.read(),
        headers={"Content-Type": file.mimetype or "application/octet-stream"},
        timeout=180
    )
    upload_response.raise_for_status()

    return item["file_path"]

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        video = request.files.get("video")
        image = request.files.get("image")

        if not video or not image:
            return jsonify({"error": "Video and face image are required."}), 400

        start = float(request.form.get("start_seconds", 0))
        end = float(request.form.get("end_seconds", 0))

        if start < 0 or end <= start:
            return jsonify({"error": "Invalid video duration."}), 400

        video_path = upload_to_magic_hour(video, "video")
        image_path = upload_to_magic_hour(image, "image")

        job_response = requests.post(
            f"{API_BASE}/v1/face-swap",
            headers={**headers(), "Content-Type": "application/json"},
            json={
                "name": "My Face Swap",
                "start_seconds": start,
                "end_seconds": end,
                "assets": {
                    "image_file_path": image_path,
                    "video_source": "file",
                    "video_file_path": video_path,
                    "face_swap_mode": "all-faces"
                }
            },
            timeout=60
        )
        job_response.raise_for_status()
        result = job_response.json()

        return jsonify({
            "job_id": result.get("id"),
            "credits_charged": result.get("credits_charged")
        }), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except requests.RequestException as e:
        details = e.response.text[:1000] if e.response is not None else str(e)
        return jsonify({"error": "Magic Hour request failed.", "details": details}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/status/<job_id>", methods=["GET"])
def status(job_id):
    try:
        if not job_id or len(job_id) > 200:
            return jsonify({"error": "Invalid job ID."}), 400

        response = requests.get(
            f"{API_BASE}/v1/video-projects/{job_id}",
            headers=headers(),
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        return jsonify({
            "status": data.get("status"),
            "downloads": data.get("downloads", []),
            "error": data.get("error")
        })

    except requests.RequestException as e:
        details = e.response.text[:1000] if e.response is not None else str(e)
        return jsonify({"error": "Status check failed.", "details": details}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
