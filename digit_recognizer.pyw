"""
숫자 인식 프로그램
캔버스에 마우스로 숫자를 그리면 학습된 모델이 0~9 중 어떤 숫자인지 인식한다.
윈도우 탐색기에서 이 파일(또는 실행.bat)을 더블클릭하면 실행된다.
"""
import os
import sys
import tkinter as tk
from tkinter import font as tkfont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "digit_model.pkl")

CANVAS_SIZE = 280   # 화면에 보이는 캔버스 크기(px)
IMG_SIZE = 8         # 모델 입력 크기 (sklearn digits 데이터셋과 동일한 8x8)
BRUSH_WIDTH = 18


def ensure_model():
    """모델 파일이 없으면 학습해서 만든다."""
    if os.path.exists(MODEL_PATH):
        import joblib
        return joblib.load(MODEL_PATH)
    else:
        from train_model import train_and_save
        return train_and_save()


class DigitRecognizerApp:
    def __init__(self, root, model):
        self.root = root
        self.model = model

        root.title("숫자 인식 프로그램")
        root.resizable(False, False)

        title_font = tkfont.Font(family="맑은 고딕", size=14, weight="bold")
        result_font = tkfont.Font(family="맑은 고딕", size=48, weight="bold")
        info_font = tkfont.Font(family="맑은 고딕", size=11)

        tk.Label(root, text="마우스로 숫자를 그려보세요 (0~9)", font=title_font).pack(pady=(12, 4))

        self.canvas = tk.Canvas(
            root, width=CANVAS_SIZE, height=CANVAS_SIZE,
            bg="white", cursor="pencil", highlightthickness=2,
            highlightbackground="#888",
        )
        self.canvas.pack(padx=12, pady=8)

        from PIL import Image, ImageDraw
        self.pil_image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), color=255)
        self.pil_draw = ImageDraw.Draw(self.pil_image)

        self.last_x, self.last_y = None, None
        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=4)

        tk.Button(
            btn_frame, text="인식하기", width=12, height=2,
            command=self.recognize, bg="#4a86e8", fg="white",
            font=info_font,
        ).grid(row=0, column=0, padx=6)

        tk.Button(
            btn_frame, text="지우기", width=12, height=2,
            command=self.clear_canvas, font=info_font,
        ).grid(row=0, column=1, padx=6)

        self.result_var = tk.StringVar(value="?")
        tk.Label(root, textvariable=self.result_var, font=result_font, fg="#4a86e8").pack(pady=(6, 0))

        self.confidence_var = tk.StringVar(value="")
        tk.Label(root, textvariable=self.confidence_var, font=info_font, fg="#555").pack(pady=(0, 12))

    def on_press(self, event):
        self.last_x, self.last_y = event.x, event.y

    def on_drag(self, event):
        x, y = event.x, event.y
        if self.last_x is not None:
            self.canvas.create_line(
                self.last_x, self.last_y, x, y,
                width=BRUSH_WIDTH, fill="black",
                capstyle=tk.ROUND, smooth=True, joinstyle=tk.ROUND,
            )
            self.pil_draw.line(
                [self.last_x, self.last_y, x, y],
                fill=0, width=BRUSH_WIDTH,
            )
        self.last_x, self.last_y = x, y

    def on_release(self, event):
        self.last_x, self.last_y = None, None

    def clear_canvas(self):
        self.canvas.delete("all")
        self.pil_draw.rectangle([0, 0, CANVAS_SIZE, CANVAS_SIZE], fill=255)
        self.result_var.set("?")
        self.confidence_var.set("")

    def recognize(self):
        import numpy as np
        from PIL import Image

        small = self.pil_image.resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
        arr = np.array(small, dtype=np.float64)

        # 캔버스는 흰 배경(255)에 검은 획(0). sklearn digits 데이터셋은
        # 어두운 배경(0)에 밝은 획(0~16)이므로 반전 후 스케일을 맞춘다.
        arr = 255.0 - arr
        arr = arr / 255.0 * 16.0
        features = arr.reshape(1, -1)

        prediction = self.model.predict(features)[0]
        self.result_var.set(str(prediction))

        if hasattr(self.model, "predict_proba"):
            proba = self.model.predict_proba(features)[0]
            confidence = proba[prediction] * 100
            self.confidence_var.set(f"신뢰도: {confidence:.1f}%")
        else:
            self.confidence_var.set("")


def main():
    model = ensure_model()
    root = tk.Tk()
    DigitRecognizerApp(root, model)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # 더블클릭 실행 시 오류가 조용히 사라지지 않도록 메시지 박스로 표시
        import traceback
        import tkinter.messagebox as mb
        err_text = traceback.format_exc()
        try:
            root = tk.Tk()
            root.withdraw()
            mb.showerror("오류 발생", err_text)
        except Exception:
            print(err_text, file=sys.stderr)
        sys.exit(1)
