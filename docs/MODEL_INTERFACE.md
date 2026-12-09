# 공통 모델 인터페이스

`PoseEstimator.predict(frame, *, timestamp)`는 OpenCV 방식의 원본 H×W×3 BGR uint8 프레임을 받아 `list[PoseResult]`를 반환한다. 영상 파일과 실시간 스트림은 프레임과 시각을 전달하는 단계만 다르다. 결과 없음은 빈 리스트이고, 사람이 여러 명이면 결과를 각각 반환할 수 있다. 시연에서 한 명을 선택하는 정책은 상위 영상 처리 단계에 둔다.

| 필드 | 규격 |
| --- | --- |
| bbox | 원본 프레임의 픽셀 xyxy. 바깥쪽 경계는 프레임 크기까지 허용하고 박스 면적은 양수 |
| keypoints | (K, 2), 원본 프레임의 픽셀 x, y. 미검출 관절은 NaN 쌍 |
| keypoint_scores | (K,), 유한한 0~1. 미검출 관절은 0 |
| detection_score | 0~1 또는 제공되지 않으면 None |
| timestamp | 원본 세션 기준 경과 초. 파일은 영상 타임라인, 라이브는 첫 수신 프레임 기준 단조 시계 |
| model_name | 비어 있지 않은 결과 생성 모델 이름 |

어댑터가 resize·letterbox·crop 좌표를 원본 기준으로 역변환하고 프레임 크기에 맞춰 박스를 정리한다. 낮은 신뢰도의 유한 관절과 결측 관절을 구분한다. 모델 점수의 의미와 보정 특성이 다르므로 임계값을 그대로 공유하지 않는다. 점수를 제공하지 않는 모델의 처리 방식은 해당 모델 도입 시 문서화한다.

초기 공통 관절은 코드의 `COCO_KEYPOINTS` 순서다. AI-Hub 데이터 확인 후 매핑과 평가 교집합을 확정한다. 네 어댑터의 파일을 각각 마련했으며 이후 필요한 라이브러리는 어댑터 런타임에서 지연 import한다. Top-down 세 모델은 같은 검출기 설정과 박스 선택 방식을 사용한다.

환경을 분리할 경우 후보 경로는 `environments/mmpose/`의 독립 pyproject.toml, uv.lock, .python-version, .venv다. 저장소 루트에서 `uv run --project environments/mmpose python main.py ...`로 공통 소스를 실행하는 방식을 검증한다. 별도 실행 결과를 교환할 때는 미검출 좌표를 JSON null로 기록하고 좌표 규격과 스키마 버전을 함께 저장한다.
