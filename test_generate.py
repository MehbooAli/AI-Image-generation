import base64
import json
import os
import sys
from pathlib import Path

import requests


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python test_generate.py \"your prompt here\" [base_url]", file=sys.stderr)
        return 1

    prompt = sys.argv[1]
    base_url = sys.argv[2] if len(sys.argv) > 2 else os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:5000")
    body = {"prompt": prompt}

    try:
        response = requests.post(
            f"{base_url}/generate",
            headers={"Content-Type": "application/json"},
            json=body,
            timeout=120,
        )
    except requests.RequestException as exc:
        print(f"Failed to reach backend at {base_url}: {exc}", file=sys.stderr)
        return 1

    data = response.json()
    print(json.dumps(data, indent=2) if response.status_code == 200 else data, file=sys.stdout)
    if response.status_code != 200:
        print(f"Backend responded with HTTP {response.status_code}", file=sys.stderr)
        return 1

    image_base64 = data.get("image_base64")
    output_format = data.get("output_format", "png")
    if not image_base64:
        print("No image data returned.", file=sys.stderr)
        return 1

    output_path = Path(f"test_output.{output_format}")
    output_path.write_bytes(base64.b64decode(image_base64))
    print(f"Saved image to {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

