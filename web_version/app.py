"""
숫자 인식 프로그램 - 웹 버전 (Flask 백엔드)
브라우저 캔버스에 그린 숫자 이미지를 받아 학습된 모델로 0~9를 예측한다.
"""
import base64
import io
import os

import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "digit_model.pkl")
IMG_SIZE = 8  # 모델 입력 크기 (sklearn digits 데이터셋과 동일한 8x8)


def ensure_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    from train_model import train_and_save
    return train_and_save()


app = Flask(__name__)
model = ensure_model()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    data_url = payload.get("image", "")
    if "," not in data_url:
        return jsonify({"error": "invalid image data"}), 400

    _, encoded = data_url.split(",", 1)
    image_bytes = base64.b64decode(encoded)
    img = Image.open(io.BytesIO(image_bytes)).convert("L")

    small = img.resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
    arr = np.array(small, dtype=np.float64)

    # 캔버스는 흰 배경(255)에 검은 획(0). sklearn digits 데이터셋은
    # 어두운 배경(0)에 밝은 획(0~16)이므로 반전 후 스케일을 맞춘다.
    arr = 255.0 - arr
    arr = arr / 255.0 * 16.0
    features = arr.reshape(1, -1)

    prediction = int(model.predict(features)[0])
    confidence = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(features)[0]
        confidence = round(float(proba[prediction] * 100), 1)

    return jsonify({"prediction": prediction, "confidence": confidence})


if __name__ == "__main__":
    app.run(debug=True)
