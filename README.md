# FaceSwap Studio — frontend prototype

## Files
- `index.html` — page structure
- `style.css` — responsive styling
- `script.js` — file previews and basic form validation

## Run
Open `index.html` in a modern browser, or serve this folder with a local web server.

## Important
This is only the frontend. The Generate button does not call a face-swap API yet.
Do not put a real API key into browser JavaScript or publish it. The next stage is a
backend that accepts uploads, stores provider keys securely server-side, and routes
requests through provider-specific adapters. Different providers require different
request formats; changing the key alone will not make every API compatible.

Use face images and source videos only when you have the necessary rights and consent.
