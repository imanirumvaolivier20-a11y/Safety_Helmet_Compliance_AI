import cv2
from ultralytics import YOLO

class HelmetDetector:
    def __init__(self, model_path="models/best.pt"):
        self.model = YOLO(model_path)
        self.class_names = self.model.names
        print(f"✅ Model loaded. Classes: {self.class_names}")

    def detect(self, frame):
        results = self.model(frame, conf=0.4, iou=0.45)[0]
        helmet_count = 0
        no_helmet_count = 0
        annotated = frame.copy()

        for box in results.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = self.class_names[cls_id]

            if label not in ["With Helmet", "Without Helmet"]:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            if label == "With Helmet":
                helmet_count += 1
                color = (0, 200, 0)
                display = f"Helmet {conf:.0%}"
            else:
                no_helmet_count += 1
                color = (0, 0, 220)
                display = f"NO HELMET {conf:.0%}"

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            (tw, th), _ = cv2.getTextSize(
                display, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1
            )
            cv2.rectangle(
                annotated,
                (x1, y1 - th - 8),
                (x1 + tw + 4, y1),
                color, -1
            )
            cv2.putText(
                annotated, display,
                (x1 + 2, y1 - 4),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 1
            )

        return annotated, helmet_count, no_helmet_count