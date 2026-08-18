"""
숫자 인식 모델 학습 스크립트 (웹 버전).
scikit-learn 내장 digits 데이터셋(8x8 손글씨 숫자)으로 MLP 분류기를 학습하고
digit_model.pkl 로 저장한다. 인터넷 연결이 필요 없다.

desktop_version/train_model.py 와 동일한 학습 방식이지만, 웹 버전이 독립적으로
동작하도록 별도 파일/모델로 관리한다.
"""
import os
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "digit_model.pkl")


def train_and_save():
    data = load_digits()
    X, y = data.data, data.target

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = MLPClassifier(
        hidden_layer_sizes=(64, 32),
        max_iter=2000,
        random_state=42,
    )
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)
    print(f"테스트 정확도: {accuracy:.2%}")

    joblib.dump(model, MODEL_PATH)
    print(f"모델 저장 완료: {MODEL_PATH}")
    return model


if __name__ == "__main__":
    train_and_save()
