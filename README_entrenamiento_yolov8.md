# Entrenamiento YOLOv8 para clasificacion de manos

Este documento resume todo lo realizado en este bloque para entrenar un modelo YOLOv8 con imagenes ya recortadas.

## 1. Objetivo

Entrenar un modelo de clasificacion de gestos de mano usando las imagenes en:

- `C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\data set\imagenes\train-recortado`

## 2. Dependencias instaladas

Se configuro el entorno Python del proyecto y se instalaron:

- `ultralytics`
- `scikit-learn`

El script tambien usa modulos estandar de Python (`argparse`, `pathlib`, `shutil`, `random`).

## 3. Script creado

Se implemento el archivo:

- `procesamiento de dataset/Yolo.py`

### Que hace este script

1. Lee las clases desde `train-recortado` (una carpeta por clase).
2. Crea un dataset YOLO de clasificacion en:
   - `data set/imagenes/yolo_cls_dataset/train`
   - `data set/imagenes/yolo_cls_dataset/val`
3. Hace split reproducible por clase (por defecto 80% train / 20% val).
4. Entrena un modelo YOLOv8 de clasificacion (por defecto `yolov8n-cls.pt`).
5. Guarda resultados de entrenamiento en:
   - `runs/clasificacion_manos/yolov8n_cls_manos`

## 4. Calidad de codigo aplicada

Se aplicaron criterios de calidad solicitados:

- Separacion de responsabilidades:
  - parseo de argumentos
  - preparacion de dataset
  - split por clase
  - entrenamiento
- Validaciones defensivas:
  - ruta de entrada existente
  - clases detectadas
  - validacion de `val_ratio`
  - minimo de imagenes por clase
- Reproducibilidad:
  - semilla configurable (`seed`)
- Legibilidad:
  - funciones pequenas y nombres descriptivos
- Sin codigo muerto ni bloques vacios

## 5. Comando de entrenamiento

Ejecuta desde la raiz del proyecto:

```powershell
& "c:/Users/Ivan Ramiro Suarez/Desktop/Octavo semestre/Inteligencia Artificial II/proyecto/.venv-1/Scripts/python.exe" "procesamiento de dataset/Yolo.py"
```

## 6. Argumentos opcionales utiles

Puedes personalizar el entrenamiento, por ejemplo:

```powershell
& "c:/Users/Ivan Ramiro Suarez/Desktop/Octavo semestre/Inteligencia Artificial II/proyecto/.venv-1/Scripts/python.exe" "procesamiento de dataset/Yolo.py" --epochs 50 --batch 16 --imgsz 96 --model yolov8s-cls.pt
```

Argumentos disponibles:

- `--source-dir`
- `--output-dataset-dir`
- `--project-dir`
- `--run-name`
- `--val-ratio`
- `--seed`
- `--model`
- `--epochs`
- `--imgsz`
- `--batch`
- `--workers`

## 7. Salidas esperadas

Al finalizar, debes tener:

1. Dataset listo para YOLOv8:
   - `data set/imagenes/yolo_cls_dataset/train/<clase>`
   - `data set/imagenes/yolo_cls_dataset/val/<clase>`
2. Pesos y metricas del entrenamiento en:
   - `runs/clasificacion_manos/yolov8n_cls_manos`
3. Mejor modelo en:
   - `runs/clasificacion_manos/yolov8n_cls_manos/weights/best.pt`

## 8. Notas

- El script usa **YOLOv8 clasificacion** porque tu dataset esta organizado en carpetas por clase (no en formato de deteccion con etiquetas `.txt`).
- Si quieres, en un siguiente bloque puedo agregarte un script de inferencia para probar imagen por imagen con `best.pt`.
