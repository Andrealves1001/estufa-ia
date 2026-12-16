from flask import Flask, Response, send_file
from datetime import datetime
from pathlib import Path
from threading import Lock
import cv2
from detector import detect_objects

app = Flask(__name__)

CAPTURE_DIR = Path(__file__).resolve().parent / "captures"
CAPTURE_DIR.mkdir(exist_ok=True)

camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

camera.set(cv2.CAP_PROP_FOURCC,
           cv2.VideoWriter_fourcc(*"MJPG"))

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
camera.set(cv2.CAP_PROP_FPS, 15)

lock = Lock()


def read_frame():
    with lock:
        return camera.read()


def generate_frames():
    while True:
        success, frame = read_frame()

        if not success:
            break

        frame = detect_objects(frame)
        success, buffer = cv2.imencode(".jpg", frame)

        if not success:
            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + buffer.tobytes()
            + b"\r\n"
        )


@app.route("/")
def index():
    return """
    <html>
        <head>
            <title>Camera Raspberry Pi</title>
            <style>
                body {
                    background: #121212;
                    color: white;
                    font-family: Arial;
                    text-align: center;
                }

                img {
                    width: 90%;
                    max-width: 1280px;
                    border-radius: 10px;
                }

                button {
                    padding: 12px 25px;
                    cursor: pointer;
                    margin: 20px;
                }
            </style>
        </head>

        <body>
            <h1>Raspberry Pi Camera</h1>

            <img src="/video">

            <br>

            <button onclick="window.open('/capture')">
                Capturar imagem
            </button>
        </body>
    </html>
    """


@app.route("/video")
def video():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/capture")
def capture():
    success, frame = read_frame()

    if not success:
        return "Erro na captura", 500

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S_%f"
    )

    filename = CAPTURE_DIR / f"{timestamp}.jpg"

    if not cv2.imwrite(str(filename), frame):
        return "Erro ao salvar imagem", 500

    return send_file(filename, mimetype="image/jpeg")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
