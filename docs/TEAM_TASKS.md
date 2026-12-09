# 공동 개발

| 영역 | 작업 위치 | 브랜치 예시 |
| --- | --- | --- |
| 데이터 EDA·전처리 | src/preprocessing, notebooks | feature/data-preprocessing |
| YOLO | src/models/yolo_pose.py, src/training | feature/yolo-pose |
| MMPose 모델 | src/models의 top-down 어댑터, src/training | feature/mmpose |
| 공통 평가 | src/evaluation | feature/evaluation |
| 시계열 | src/timeseries | feature/timeseries |
| 부담 자세 | src/posture | feature/posture |
| 휴대폰 스트리밍 | src/streaming | feature/realtime |
| 통합·시각화 | main.py, src/visualization | feature/integration |
| 결과 문서 | docs, results의 경량 요약표 | feature/report |

담당자와 인터페이스 변경은 팀이 합의한다. main을 통합 브랜치로 사용하고 작업 브랜치에서 검증한 후 PR에 변경 이유, 재현 명령, 검증 결과와 제약을 기록한다. 의존성을 변경할 때 pyproject.toml과 uv.lock을 함께 갱신한다.

검증된 잠금 파일이 공유된 뒤 uv가 있는 PowerShell에서 실행한다.

```powershell
git clone 저장소_URL
cd 저장소명
uv sync --locked
uv run python scripts/check_environment.py
code .
```

VS Code에서 Python: Select Interpreter로 저장소의 `.venv/Scripts/python.exe`를 선택한다.
