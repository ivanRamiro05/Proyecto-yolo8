import argparse
import time
from pathlib import Path

import cv2
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    script_dir = Path(__file__).resolve().parent
    default_model = (
        script_dir.parent
        / "runs"
        / "clasificacion_manos"
        / "yolov8n_cls_manos"
        / "weights"
        / "best.pt"
    )

    parser = argparse.ArgumentParser(
        description="Predict hand gesture classes from webcam using YOLOv8 classification model."
    )
    parser.add_argument("--model", type=Path, default=default_model, help="Path to YOLOv8 .pt model.")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0).")
    parser.add_argument("--imgsz", type=int, default=64, help="Inference image size.")
    parser.add_argument(
        "--min-conf",
        type=float,
        default=0.0,
        help="Minimum confidence to display a class label.",
    )
    return parser.parse_args()


def load_model(model_path: Path) -> YOLO:
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")
    return YOLO(str(model_path))


def open_camera(camera_index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open webcam with index {camera_index}")
    return cap


def predict_frame(model: YOLO, frame, imgsz: int) -> tuple[str, float]:
    result = model(frame, imgsz=imgsz, verbose=False)[0]
    probs = result.probs

    if probs is None:
        return "sin prediccion", 0.0

    top1_idx = int(probs.top1)
    confidence = float(probs.top1conf)

    names = model.names if isinstance(model.names, dict) else {}
    class_name = names.get(top1_idx, str(top1_idx))
    return class_name, confidence


def draw_overlay(frame, class_name: str, confidence: float, fps: float, min_conf: float) -> None:
    if confidence >= min_conf:
        label = f"Clase: {class_name} | Confianza: {confidence:.2%}"
    else:
        label = f"Clase: no confiable (< {min_conf:.0%})"

    cv2.putText(frame, label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2)
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    cv2.putText(frame, "Salir: tecla Q", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1)


def run_webcam_inference(model: YOLO, camera_index: int, imgsz: int, min_conf: float) -> None:
    cap = open_camera(camera_index)
    prev_time = time.perf_counter()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("No se pudo leer un frame de la webcam.")
                break

            class_name, confidence = predict_frame(model, frame, imgsz)

            now = time.perf_counter()
            fps = 1.0 / max(now - prev_time, 1e-6)
            prev_time = now

            draw_overlay(frame, class_name, confidence, fps, min_conf)
            cv2.imshow("YOLOv8 Clasificacion - Webcam", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def main() -> None:
    args = parse_args()
    model = load_model(args.model)

    print(f"Modelo cargado: {args.model}")
    print(f"Webcam index: {args.camera}")
    print("Presiona Q para salir.")

    run_webcam_inference(model, args.camera, args.imgsz, args.min_conf)


if __name__ == "__main__":
    main()