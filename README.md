# DeepShield AI – Deepfake Detection Web App

DeepShield AI is an educational Flask application that screens uploaded images and videos for signs of AI-generated or manipulated visual content.

## Features

- Upload JPG, JPEG, PNG, and WEBP images.
- Upload MP4, MOV, and AVI videos.
- Image classification using a pretrained Hugging Face image-classification model.
- Video screening by sampling up to 12 frames and averaging the frame-level model scores.
- Displays Real/Fake estimate, confidence, and probability breakdown.
- Temporary uploads are deleted after analysis.
- Responsive dark-themed web interface.

## Technology

- Python and Flask
- PyTorch and Hugging Face Transformers
- Pillow
- OpenCV
- HTML, CSS, JavaScript

## Model

This project uses `prithivMLmods/deepfake-detector-model-v1` from Hugging Face.

Model page: https://huggingface.co/prithivMLmods/deepfake-detector-model-v1

The model card describes it as an experimental image classifier with two labels: class 0 = Fake and class 1 = Real. The model files are downloaded automatically the first time a user submits media. An internet connection is required for the initial download. The model is several hundred MB depending on file format and runtime.

Please read the model card and its license/limitations before redistribution or deployment.

## Requirements

- Python 3.10 or 3.11 recommended.
- Internet connection for the first model download.
- At least 4 GB free disk space recommended for Python packages and model cache.
- CPU inference works but may be slow. A compatible NVIDIA GPU can speed up inference.

## Setup on Windows

Open Command Prompt or PowerShell inside the `DeepShield_AI` folder.

### 1. Create a virtual environment

```bash
py -3.11 -m venv .venv
```

### 2. Activate it

Command Prompt:

```bash
.venv\\Scripts\\activate
```

PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead.

### 3. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

PyTorch is a large dependency. Installation may take several minutes. If PyTorch installation fails, use the official selector at https://pytorch.org/get-started/locally/ and choose the correct Windows/Pip/CPU or CUDA command, then run `pip install -r requirements.txt` again.

### 5. Start the application

```bash
python app.py
```

### 6. Open in your browser

Visit:

http://127.0.0.1:5000

The first analysis downloads the model. Keep the terminal open while using the application.

## How video analysis works

The application samples up to 12 frames from the video and sends each frame through the image classifier. It averages the Real and Fake probabilities to create a video-level estimate.

This is **not** full video deepfake detection. It does not analyze audio, lip-sync, temporal inconsistencies, or every frame.

## Important limitations

- This is an academic prototype, not a forensic tool.
- The model is community-published and experimental. Its reported metrics are not independently verified by this application.
- Model performance can change across datasets, camera types, compression, lighting, and new generative methods.
- A confidence score is the model's probability output, not a guarantee of correctness.
- Do not use the result alone for legal, financial, employment, identity, or other high-stakes decisions.
- Always verify important media through trusted sources and human review.

## Project structure

```text
DeepShield_AI/
│
├── app.py
├── detector.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   └── result.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── uploads/
    └── .gitkeep
```

## GitHub

Suggested repository name: `DeepShield-AI`

Suggested description: `Flask-based deepfake screening prototype using a pretrained image-classification model for image and sampled-video analysis.`

Do not upload private media, model cache files, virtual environments, or secrets.
