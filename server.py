import base64
import os
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request


STABILITY_ENDPOINT = "https://api.stability.ai/v2beta/stable-image/generate/ultra"

load_dotenv()
app = Flask(__name__)


def get_stability_api_key() -> str:
    api_key = os.getenv("STABILITY_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing STABILITY_API_KEY environment variable. "
            "Add it to your .env file or export it before starting the server."
        )
    return api_key


def allowed_aspect_ratio(value: str) -> bool:
    return value in {"1:1", "2:3", "3:2", "16:9", "9:16"}


def normalized_output_format(value: Optional[str]) -> str:
    if value and value.lower() in {"png", "jpeg", "webp"}:
        return value.lower()
    return "png"


@app.route("/generate", methods=["POST"])
def generate_image():
    body: Optional[Dict[str, Any]] = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "JSON body required with at least a `prompt` field."}), 400

    prompt = body.get("prompt")
    if not prompt:
        return jsonify({"error": "`prompt` is required."}), 400

    negative_prompt = body.get("negative_prompt")
    aspect_ratio = body.get("aspect_ratio")
    cfg_scale = body.get("cfg_scale")
    output_format = normalized_output_format(body.get("output_format"))

    files: Dict[str, Any] = {"prompt": (None, str(prompt))}
    if isinstance(negative_prompt, str) and negative_prompt.strip():
        files["negative_prompt"] = (None, negative_prompt)
    if isinstance(aspect_ratio, str) and allowed_aspect_ratio(aspect_ratio):
        files["aspect_ratio"] = (None, aspect_ratio)
    if isinstance(cfg_scale, (int, float)):
        files["cfg_scale"] = (None, str(cfg_scale))

    files["output_format"] = (None, output_format)

    accept_header = "application/json,*/*;q=0.9" if output_format == "json" else "image/*,application/json;q=0.1"

    try:
        response = requests.post(
            STABILITY_ENDPOINT,
            headers={
                "Authorization": f"Bearer {get_stability_api_key()}",
                "Accept": accept_header,
            },
            files=files,
            timeout=120,
        )
        response.raise_for_status()
    except requests.HTTPError:
        error_payload: Dict[str, Any]
        try:
            error_payload = response.json()
        except ValueError:
            error_payload = {"raw": response.text}
        return jsonify(
            {
                "error": "Stability API returned an error response.",
                "status_code": response.status_code,
                "details": error_payload,
            }
        ), 502
    except requests.RequestException as exc:
        return jsonify({"error": "Failed to reach Stability API.", "details": str(exc)}), 502
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 500

    image_base64 = base64.b64encode(response.content).decode("utf-8")
    return jsonify(
        {
            "image_base64": image_base64,
            "output_format": output_format,
        }
    )


@app.get("/health")
def health_check():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    app.run(host=host, port=port)

