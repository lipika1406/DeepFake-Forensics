# DEEPTRACE – Deepfake Forensics

An AI-powered deepfake detection application designed to analyze images and videos and identify potential manipulated media using deep learning.

## 🚀 Live Demo

**Try DEEPTRACE:** (https://deepfake-forensics-lipika1406.streamlit.app/)

## 📌 Project Overview

DEEPTRACE is a deepfake forensics application that uses a pretrained deep learning model to classify images as Real or Fake. It also supports video analysis by extracting selected frames and analyzing them individually.

The application provides prediction labels and confidence scores through an interactive Streamlit interface.

## ✨ Features

- **Image Detection:** Upload images to classify them as Real or Fake.
- **Video Analysis:** Extract and analyze sampled video frames.
- **Confidence Scores:** View prediction confidence for detected classes.
- **Interactive Dashboard:** User-friendly Streamlit interface.
- **Theme Switching:** Dark and light mode support.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| PyTorch | Deep learning inference |
| Hugging Face Transformers | Pretrained classification model |
| OpenCV | Video frame extraction |
| Streamlit | Web application interface |
| Pillow | Image processing |
| Plotly | Data visualization |
| Git & GitHub | Version control |

## 🧠 Model

Uses the pretrained Hugging Face model:

`dima806/deepfake_vs_real_image_detection`

The model is loaded using `AutoImageProcessor` and `AutoModelForImageClassification`.

## 📂 Project Structure

```text
DeepFake-Forensics/
│
├── .streamlit/
│   └── config.toml
│
├── src/
│   ├── __init__.py
│   ├── detector.py
│   └── video_analysis.py
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── data/
├── models/
├── outputs/
└── screenshots/
```

## ⚙️ Run Locally

1. Clone the repository:

```bash
git clone https://github.com/lipika1406/DeepFake-Forensics.git
```

2. Navigate into the project:

```bash
cd DeepFake-Forensics
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the environment:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
streamlit run app.py
```

## ⚠️ Disclaimer

DEEPTRACE is an AI-assisted detection tool. Predictions and confidence scores are model outputs and should not be treated as definitive proof of authenticity or manipulation.

## 👩‍💻 Developer

**Lipika B M**

B.E., Robotics and Artificial Intelligence, Bangalore Institute of Technology

GitHub: [@lipika1406](https://github.com/lipika1406)

LinkedIn: [Lipika B M](https://www.linkedin.com/in/lipika-b-m-0a23a72a4/)
