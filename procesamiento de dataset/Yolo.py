import argparse
import random
import shutil
from dataclasses import dataclass
from pathlib import Path

from ultralytics import YOLO


@dataclass(frozen=True)
class TrainingConfig:
	source_dir: Path
	output_dataset_dir: Path
	project_dir: Path
	run_name: str
	val_ratio: float
	seed: int
	model_name: str
	epochs: int
	image_size: int
	batch_size: int
	workers: int


def parse_args() -> TrainingConfig:
	parser = argparse.ArgumentParser(
		description="Train YOLOv8 classification model from cropped hand images."
	)
	parser.add_argument(
		"--source-dir",
		type=Path,
		default=Path(
			r"C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\data set\imagenes\train-recortado"
		),
		help="Path with class folders containing cropped images.",
	)
	parser.add_argument(
		"--output-dataset-dir",
		type=Path,
		default=Path(
			r"C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\data set\imagenes\yolo_cls_dataset"
		),
		help="Output dataset root that will contain train/ and val/ folders.",
	)
	parser.add_argument(
		"--project-dir",
		type=Path,
		default=Path(
			r"C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\proyecto\runs\clasificacion_manos"
		),
		help="Ultralytics project directory where training outputs will be saved.",
	)
	parser.add_argument("--run-name", type=str, default="yolov8n_cls_manos")
	parser.add_argument("--val-ratio", type=float, default=0.2)
	parser.add_argument("--seed", type=int, default=42)
	parser.add_argument("--model", type=str, default="yolov8n-cls.pt")
	parser.add_argument("--epochs", type=int, default=30)
	parser.add_argument("--imgsz", type=int, default=64)
	parser.add_argument("--batch", type=int, default=32)
	parser.add_argument("--workers", type=int, default=2)
	args = parser.parse_args()

	if not 0.0 < args.val_ratio < 1.0:
		raise ValueError("val-ratio must be between 0 and 1.")

	return TrainingConfig(
		source_dir=args.source_dir,
		output_dataset_dir=args.output_dataset_dir,
		project_dir=args.project_dir,
		run_name=args.run_name,
		val_ratio=args.val_ratio,
		seed=args.seed,
		model_name=args.model,
		epochs=args.epochs,
		image_size=args.imgsz,
		batch_size=args.batch,
		workers=args.workers,
	)


def list_class_dirs(source_dir: Path) -> list[Path]:
	if not source_dir.exists():
		raise FileNotFoundError(f"Source dataset path not found: {source_dir}")

	class_dirs = sorted([p for p in source_dir.iterdir() if p.is_dir()])
	if not class_dirs:
		raise ValueError(f"No class folders were found in: {source_dir}")

	return class_dirs


def list_images(class_dir: Path) -> list[Path]:
	valid_suffixes = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
	return sorted(
		[p for p in class_dir.iterdir() if p.is_file() and p.suffix.lower() in valid_suffixes]
	)


def split_images(images: list[Path], val_ratio: float, rng: random.Random) -> tuple[list[Path], list[Path]]:
	shuffled = images[:]
	rng.shuffle(shuffled)

	val_count = max(1, int(len(shuffled) * val_ratio)) if len(shuffled) > 1 else 0
	val_images = shuffled[:val_count]
	train_images = shuffled[val_count:]

	# Guarantee at least one train image if class has more than one image.
	if len(shuffled) > 1 and not train_images:
		train_images, val_images = shuffled[:-1], shuffled[-1:]

	return train_images, val_images


def reset_output_dirs(dataset_root: Path) -> tuple[Path, Path]:
	train_root = dataset_root / "train"
	val_root = dataset_root / "val"

	if dataset_root.exists():
		shutil.rmtree(dataset_root)

	train_root.mkdir(parents=True, exist_ok=True)
	val_root.mkdir(parents=True, exist_ok=True)
	return train_root, val_root


def copy_split_for_class(
	class_name: str,
	train_images: list[Path],
	val_images: list[Path],
	train_root: Path,
	val_root: Path,
) -> None:
	class_train_dir = train_root / class_name
	class_val_dir = val_root / class_name
	class_train_dir.mkdir(parents=True, exist_ok=True)
	class_val_dir.mkdir(parents=True, exist_ok=True)

	for image_path in train_images:
		shutil.copy2(image_path, class_train_dir / image_path.name)

	for image_path in val_images:
		shutil.copy2(image_path, class_val_dir / image_path.name)


def prepare_classification_dataset(config: TrainingConfig) -> Path:
	rng = random.Random(config.seed)
	class_dirs = list_class_dirs(config.source_dir)
	train_root, val_root = reset_output_dirs(config.output_dataset_dir)

	print(f"Preparing dataset from: {config.source_dir}")
	print(f"Output dataset root: {config.output_dataset_dir}")
	print("-" * 60)

	for class_dir in class_dirs:
		class_name = class_dir.name
		images = list_images(class_dir)
		if len(images) < 2:
			raise ValueError(
				f"Class '{class_name}' has {len(images)} image(s). "
				"At least 2 images are required to build train/val split."
			)

		train_images, val_images = split_images(images, config.val_ratio, rng)
		copy_split_for_class(class_name, train_images, val_images, train_root, val_root)

		print(
			f"Class: {class_name:35s} | total={len(images):4d} "
			f"train={len(train_images):4d} val={len(val_images):4d}"
		)

	print("-" * 60)
	return config.output_dataset_dir


def train_model(config: TrainingConfig, dataset_root: Path) -> None:
	print("Starting YOLOv8 classification training...")
	print(f"Model: {config.model_name}")
	print(f"Epochs: {config.epochs}")
	print(f"Image size: {config.image_size}")
	print(f"Batch size: {config.batch_size}")
	print(f"Project dir: {config.project_dir}")
	print(f"Run name: {config.run_name}")

	model = YOLO(config.model_name)
	model.train(
		data=str(dataset_root),
		epochs=config.epochs,
		imgsz=config.image_size,
		batch=config.batch_size,
		workers=config.workers,
		seed=config.seed,
		project=str(config.project_dir),
		name=config.run_name,
		task="classify",
	)


def main() -> None:
	config = parse_args()
	dataset_root = prepare_classification_dataset(config)
	train_model(config, dataset_root)


if __name__ == "__main__":
	main()
