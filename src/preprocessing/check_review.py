"""검수본과 로컬 원본 사진을 대조한다. 저장소 루트에서 모듈로 실행한다."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from src.models.types import COCO_KEYPOINTS


def check_review(review_path: Path, image_dir: Path) -> Counter:
    """원본 일치와 좌표 범위를 검사하고 이미지 없이 공유할 수 있는 집계를 반환한다."""
    review = json.loads(review_path.read_bytes())
    if (review["format"] != "worker-pose-review-v1"
            or review["joint_order"] != list(COCO_KEYPOINTS)
            or review["coordinate_system"] != "original_image_pixels_xy; bbox_xyxy; missing=null"):
        raise ValueError("검수본 형식 또는 좌표 규격 불일치")
    images = {p.stem: p for p in image_dir.rglob("*.jpg")}
    counts = Counter()
    seen = set()
    for frame in review["frames"]:
        name = frame["id"]
        if name in seen:
            raise ValueError(f"검수본에 중복 사진 ID가 있습니다: {name}")
        seen.add(name)
        raw = images[name].read_bytes()
        if hashlib.sha256(raw).hexdigest() != frame["sha256"]:
            raise ValueError(f"원본 해시 불일치: {name}")
        image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
        w, h = frame["width"], frame["height"]
        if image is None or image.shape[:2] != (h, w):
            raise ValueError(f"이미지 크기 불일치: {name}")
        x, y, right, bottom = frame["bbox"]
        if not (0 <= x < right <= w and 0 <= y < bottom <= h):
            raise ValueError(f"박스 범위 오류: {name}")
        if len(frame["points"]) != len(COCO_KEYPOINTS):
            raise ValueError(f"관절 수 오류: {name}")
        counts["사진"] += 1
        counts["검수 완료"] += frame["status"] == "검수 완료"
        for point in frame["points"]:
            if point is None:
                counts["결측"] += 1
                continue
            px, py = point
            if not (0 <= px < w and 0 <= py < h):
                raise ValueError(f"프레임 밖 관절: {name}")
            counts["좌표 있음"] += 1
            counts["박스 밖 관절"] += not (x <= px <= right and y <= py <= bottom)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("images", type=Path)
    args = parser.parse_args()
    print(json.dumps(check_review(args.review, args.images), ensure_ascii=False))
