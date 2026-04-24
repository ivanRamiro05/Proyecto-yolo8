import cv2
import mediapipe as mp
import os
import urllib.request

# ==========================================
# 1. CONFIGURACIÓN DEL SCRIPT
# ==========================================
INPUT_DIR = r"C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\data set\imagenes\train\mano paz-sample"
OUTPUT_DIR = r"C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\data set\imagenes\train\mano paz-sample-recortadas"
TARGET_SIZE = (64, 64)
PADDING = 20
MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")

# Descargar el modelo si no existe
if not os.path.exists(MODEL_PATH):
    print("Descargando modelo hand_landmarker.task ...")
    url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    urllib.request.urlretrieve(url, MODEL_PATH)
    print("Modelo descargado.")

# Crear la carpeta de salida si no existe
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

if not os.path.exists(INPUT_DIR):
    raise FileNotFoundError(f"No existe la carpeta de entrada: {INPUT_DIR}")

# ── Nueva API de MediaPipe Tasks ──────────────────────────────────────────────
BaseOptions        = mp.tasks.BaseOptions
HandLandmarker     = mp.tasks.vision.HandLandmarker
HandLandmarkerOpts = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode  = mp.tasks.vision.RunningMode

options = HandLandmarkerOpts(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.5
)

# ==========================================
# 2. PROCESAMIENTO DE IMÁGENES
# ==========================================
procesadas = 0
omitidas = 0

print(f"Iniciando procesamiento en: {INPUT_DIR}")

with HandLandmarker.create_from_options(options) as detector:
    for filename in os.listdir(INPUT_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue

        img_path = os.path.join(INPUT_DIR, filename)
        image = cv2.imread(img_path)
        if image is None:
            continue

        h, w, c = image.shape

        # La nueva API usa mp.Image en formato RGB
        img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)

        results = detector.detect(mp_image)

        if results.hand_landmarks:  # ← antes era results.multi_hand_landmarks
            for hand_landmarks in results.hand_landmarks:
                x_min, y_min = w, h
                x_max, y_max = 0, 0

                for lm in hand_landmarks:  # ← ya no tiene .landmark, es iterable directo
                    x, y = int(lm.x * w), int(lm.y * h)
                    x_min = min(x_min, x)
                    y_min = min(y_min, y)
                    x_max = max(x_max, x)
                    y_max = max(y_max, y)

                x_min = max(0, x_min - PADDING)
                y_min = max(0, y_min - PADDING)
                x_max = min(w, x_max + PADDING)
                y_max = min(h, y_max + PADDING)

                roi = image[y_min:y_max, x_min:x_max]
                if roi.size == 0:
                    omitidas += 1
                    continue

                roi_resized = cv2.resize(roi, TARGET_SIZE)
                out_path = os.path.join(OUTPUT_DIR, filename)
                cv2.imwrite(out_path, roi_resized)
                procesadas += 1
        else:
            omitidas += 1

print("==========================================")
print(f"Proceso completado.")
print(f"Imágenes recortadas exitosamente: {procesadas}")
print(f"Imágenes omitidas (no se detectó mano): {omitidas}")
print("==========================================")