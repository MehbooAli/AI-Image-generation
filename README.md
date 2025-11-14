# AI Image Generation Backend

A Flask backend server that generates images using Stability AI's API. This backend acts as a secure proxy between your Android app and the Stability AI service, keeping your API keys safe on the server side.

## Features

- 🖼️ Image generation using Stability AI's Stable Image Ultra API
- 🔒 Secure API key management (keys stored in `.env` file, never committed)
- 🚀 Simple REST API endpoint for Android apps
- 📦 Returns base64-encoded images or raw image data
- ⚙️ Configurable parameters (aspect ratio, CFG scale, output format)

## Setup

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:

```env
STABILITY_API_KEY=your_stability_api_key_here
```

**Important:** Never commit your `.env` file to version control!

### 3. Run the Server

```bash
python server.py
```

The server will start on `http://0.0.0.0:5000` (accessible from your local network).

## API Endpoints

### POST `/generate`

Generate an image from a text prompt.

**Request Body:**
```json
{
  "prompt": "A cute baby sea otter",
  "negative_prompt": "blurry, low quality",  // optional
  "aspect_ratio": "1:1",                     // optional: "1:1", "2:3", "3:2", "16:9", "9:16"
  "cfg_scale": 7.0,                          // optional: guidance scale (1-35)
  "output_format": "png"                     // optional: "png", "jpeg", "webp"
}
```

**Response:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANS...",
  "output_format": "png"
}
```

### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

## Testing

Use the included test script:

```bash
python test_generate.py "A cute baby sea otter"
```

This will:
1. Send a request to the backend
2. Save the generated image as `test_output.png`

## Android Integration

Update your Android app's Retrofit base URL to point to your server:

```kotlin
private const val BASE_URL = "http://YOUR_IP_ADDRESS:5000/"
```

For emulator testing, use:
```kotlin
private const val BASE_URL = "http://10.0.2.2:5000/"
```

## Environment Variables

- `STABILITY_API_KEY` (required): Your Stability AI API key
- `HOST` (optional): Server host (default: `0.0.0.0`)
- `PORT` (optional): Server port (default: `5000`)

## Security Notes

- ⚠️ This is a development server. For production, use a proper WSGI server (e.g., Gunicorn, uWSGI)
- ⚠️ Always use HTTPS in production
- ⚠️ Never commit `.env` files or API keys to version control
- ⚠️ Consider adding rate limiting and authentication for production use

## License

MIT

