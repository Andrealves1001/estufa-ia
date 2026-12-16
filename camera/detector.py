import cv2
import time

CLASSES = {
    1: "Pessoa",
    17: "Gato",
    18: "Cachorro",
    44: "Garrafa",
    47: "Copo",
    62: "Cadeira",
    63: "Sofa",
    64: "Planta",
    67: "Mesa",
    72: "TV",
    73: "Notebook",
    74: "Mouse",
    76: "Teclado",
    77: "Celular",
    84: "Livro"
}

net = cv2.dnn.readNetFromONNX("models/mobilenet.onnx")


def detect_objects(frame):
    height, width = frame.shape[:2]

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (300, 300))

    net.setInput(rgb[None])

    outputs = [
        "detection_boxes:0",
        "detection_scores:0",
        "detection_classes:0",
        "num_detections:0"
    ]

    start = time.perf_counter()

    boxes, scores, classes, count = net.forward(outputs)

    elapsed = (time.perf_counter() - start) * 1000

    boxes = boxes.reshape(-1, 4)
    scores = scores.flatten()
    classes = classes.flatten()

    for i in range(int(count.flatten()[0])):
        confidence = float(scores[i])

        if confidence < 0.3:
            continue

        class_id = int(classes[i])
        label = CLASSES.get(class_id, f"Classe {class_id}")

        ymin, xmin, ymax, xmax = boxes[i]

        x1 = int(xmin * width)
        y1 = int(ymin * height)
        x2 = int(xmax * width)
        y2 = int(ymax * height)

        cv2.rectangle(
            frame, (x1, y1), (x2, y2),
            (0, 255, 0), 2
        )

        text = f"{label}: {confidence:.1%}"

        cv2.putText(
            frame, text,
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (0, 255, 0), 2
        )

        print(text)

    print(f"Inferencia: {elapsed:.2f} ms")

    return frame


if __name__ == "__main__":
    image = cv2.imread("/home/pi/teste.jpg")

    if image is None:
        raise RuntimeError("Imagem nao encontrada")

    result = detect_objects(image)

    cv2.imwrite("resultado.jpg", result)

    print("Resultado salvo em resultado.jpg")
