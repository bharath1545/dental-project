# DentalSurface AI

An academic prototype for **AI-Based Dental Surface Identification and Abnormality Detection**, developed for ECE at AJ Institute of Engineering and Technology. It runs two independent YOLO models: one detects dental findings and the other detects permanent teeth using FDI numbering. Finding centres are associated with the smallest containing tooth box; unmatched findings remain unassigned.

> **Important:** Results and tooth associations are preliminary candidates, not diagnoses. Validation metrics are limited and every result requires review by a qualified dental professional. This project is not a medical device.

## Features

- FastAPI API with upload validation, SQLite scan history, image variants, annotated PNG and PDF report.
- Image enhancement pipeline: grayscale, CLAHE, denoising, normalization and model-size resize.
- FDI permanent-tooth helpers and geometry-based mesial/distal mapping. Orientation assumes a standard panoramic view where patient right appears on the image left.
- Separate YOLO disease and FDI models, per-image inference, bounding-box association and annotated PNG output.
- Responsive React/TypeScript interface: upload, interactive annotated results, history, evaluation and methodology.
- Uploaded data is re-encoded to PNG before local persistence to remove embedded EXIF metadata; original filenames are not used in storage paths.

## Requirements

- Python 3.11 (recommended; backend dependencies are declared in `backend/requirements.txt`)
- Node.js 22.12+ (or 20.19+) and npm

## Run locally (trained models)

Open two terminals from the project root.

### 1. Backend

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

The default model paths point to `fdi_best.pt` and `disease_best.pt` in the project root. Override them with `MODEL_PATH` and `DISEASE_MODEL_PATH` when storing weights elsewhere. Set `MODEL_MODE=mock` only to use synthetic demo detections.

## Deployment

Deploy the Vite frontend to Vercel and deploy `backend/app.main:app` to a Python service that supports the Ultralytics/PyTorch dependencies. The inference service must have both model files available and be configured with:

- `MODEL_MODE=real`
- `MODEL_PATH` set to the FDI model file
- `DISEASE_MODEL_PATH` set to the disease model file
- `CORS_ORIGINS` set to the Vercel site origin

Set the Vercel environment variable `VITE_API_URL` to the public base URL of the Python service (without a trailing slash). Vercel serves only the frontend; the full YOLO inference pipeline does not run in Vercel serverless functions. The two weight files currently live in the local repository root and must also be made available to the deployed Python service through its image, mounted storage, or model storage.

The backend stores scan images and history on its configured filesystem/SQLite database. Hosted instances with ephemeral filesystems will not provide durable or shared history; configure managed database and object storage before relying on persistence. Do not use this prototype with real patient information.

For local development, the existing separate-terminal workflow (`uvicorn` plus `npm run dev`) remains supported.

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). Vite proxies `/api` requests to `http://127.0.0.1:8000`.

### Run tests and build

```powershell
cd backend
python -m pytest
```

```powershell
cd frontend
npm test
npm run build
```

## Screenshots

The interface includes the overview, upload, results, history, evaluation and about pages. Capture and place project screenshots in `docs/screenshots/` when preparing the college submission.

## API

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Model mode, load state and API version |
| `POST` | `/api/analyze` | Multipart X-ray upload and full analysis JSON |
| `GET` | `/api/scans` | Recent scan history |
| `GET` | `/api/scans/{scan_id}` | Full stored analysis |
| `GET` | `/api/scans/{scan_id}/image?variant=original\|annotated\|preprocessed\|before` | Image asset |
| `GET` | `/api/scans/{scan_id}/report.pdf` | Downloadable PDF |
| `DELETE` | `/api/scans/{scan_id}` | Delete scan record and its stored images |
| `GET` | `/api/metrics` | Clearly labelled sample evaluation metrics |

Supported uploads are PNG/JPEG up to `MAX_UPLOAD_MB`. DICOM is not enabled in this prototype. The backend re-encodes images and stores no submitted filename or patient-identifying metadata. Scan results and images are persisted locally under `backend/data/` by default; deleting a scan removes its assets.

## Model classes and validation

The disease model's class metadata maps to Impacted, Caries, Periapical Lesion and Deep Caries. The FDI model's 32 classes map to permanent teeth 11-18, 21-28, 31-38 and 41-48. Each model sees the same preprocessed X-ray; bounding boxes are converted back to original-image pixel coordinates. The annotated results show detected disease boxes, confidence scores and FDI numbers only for candidate tooth matches. Unmatched disease detections are shown as unassigned.

The described association rule compares each disease-box centre with detected tooth boxes and selects the smallest containing box. It is a candidate match and must be clinically validated. Reported validation figures supplied with the models are disease precision 34.74%, recall 43.23%, mAP@50 37.93%; FDI precision 72.77%, recall 78.46%, mAP@50 82.05%. They are not guarantees for new scans.

Validate against a held-out, clinically labelled dataset before use. `backend/scripts/evaluate.py <labelled_folder>` evaluates FDI bounding boxes stored beside each image as `.txt` files (`FDI x_center y_center width height`, normalized to `[0,1]`).

The current surface mapper is geometry-based rather than model-based. Its orientation convention is appropriate for a standard panoramic display and may need a validated orientation transform for differently oriented input images.

## Project team

- Bharath Bhat — 4JK24EC010
- Mithun — 4JK24EC054
- Poojitha R Sanil — 4JK24EC070
- Guide: Dr. Jennifer Charlotte Saldanha
- Electronics & Communication Engineering, AJ Institute of Engineering and Technology
