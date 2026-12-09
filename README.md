# worker-pose-estimation
산업현장 작업자 자세추정 및 실시간 부담 자세 감지 시스템

## 목표

AI-Hub 산업현장 작업자 이미지 1,838장으로 네 모델의 사전학습·파인튜닝 결과를 비교하고, 선정 모델로 휴대폰 영상의 골격과 부담 자세 후보를 PC에 표시합니다.

1. 산업현장 데이터 파인튜닝 후 공통 관절의 정확도가 향상되는가?
2. 직접 촬영한 휴대폰 영상에서 자세 추정, 후보 판정, 화면 표시가 실시간으로 동작하는가?
3. 시계열 전처리가 관절 흔들림과 판정 전환을 얼마나 줄이고 얼마나 지연시키는가?

```mermaid
flowchart LR
    A["휴대폰 Wi-Fi 스트림"] --> C["PC 프레임 수신"]
    B["녹화 영상"] --> C
    C --> D["자세추정 어댑터"]
    D --> E["유효 관절 검사 · 시계열 전처리"]
    E --> F["각도 계산 · 후보 판정 · 시간 안정화"]
    F --> G["박스 · 골격 · 각도 · 판정 · 연결 상태 표시"]
```

| 모델 | 비교 목적 |
| --- | --- |
| YOLO11n-Pose | 검출과 관절 추정을 함께 수행하는 기준선과 첫 데모 |
| RTMPose-s | 경량 top-down 모델의 정확도와 속도 |
| HRNet-W32 | 고해상도 특징을 활용한 주요 관절 오차 |
| ViTPose-S | Transformer 기반 모델의 측면·부분 가림 조건 정확도 |

세 top-down 모델은 같은 검출기를 사용하고 전체 처리 시간에 검출을 포함합니다.

## 저장소 구성

| 위치 | 역할 |
| --- | --- |
| pyproject.toml, uv.lock, .python-version | 의존성 선언, 해결 결과, Python 버전 통일 |
| main.py, scripts/check_environment.py | 모드 진입점, 로컬 환경 진단 |
| configs/config.yaml | 데이터·모델·시계열·판정·입력 경로와 기준 후보 |
| src/models, src/utils | 공통 예측 결과, 어댑터 연결 지점, 설정 읽기 |
| src/preprocessing, src/training, src/evaluation | 데이터 준비, 모델 학습, 성능 평가 경계 |
| src/timeseries, src/posture, src/streaming, src/visualization | 필터링, 판정, 영상 입력, 화면 표시 경계 |
| data/{raw,processed,splits,external} | 원본, 변환본, 분할, 외부 영상 |
| notebooks, tests | 탐색 분석 공간, 합성 입력 테스트 |
| weights, results, outputs | 로컬 가중치, 실험 요약, 실행 산출물 |
| docs, AGENTS.md | 로드맵, 데이터·모델·평가·팀 기준, Codex 작업 규칙 |

## Windows에서 시작하기

저장소 루트에서 PowerShell을 엽니다. uv가 없다면 팀원 PC에서 설치 권한을 확인한 뒤 아래 명령을 실행하고 새 PowerShell을 엽니다. [uv 공식 설치 안내](https://docs.astral.sh/uv/getting-started/installation/)

```powershell
winget install --id astral-sh.uv --exact
```

```powershell
uv --version
git --version
uv python install 3.10
uv sync --locked
uv run python --version
uv run python scripts/check_environment.py
uv run python main.py --help
uv run pytest
uv run ruff check .
```

Windows 네이티브와 VS Code가 기본입니다. Python 3.10은 OpenMMLab의 Windows CPython 3.10 휠 후보가 있고 이 저장소의 공통 패키지 설치가 확인된 버전입니다. `.python-version`과 `requires-python`이 3.10 계열을 지정합니다. uv는 프로젝트에 `.venv/`를 만들며 VS Code의 Python: Select Interpreter에서 `.venv/Scripts/python.exe`를 선택합니다. WSL2는 선택 환경입니다. [OpenMMLab Windows wheel 목록](https://download.openmmlab.com/mmcv/dist/cu121/torch2.1/index.html)

NumPy는 관절 배열, Pandas는 라벨·실험 표, OpenCV는 영상, SciPy는 수치·시계열 분석, scikit-learn은 분할·평가, Matplotlib은 그래프, PyYAML은 설정에 사용합니다. 개발 그룹은 pytest·Ruff·JupyterLab·ipykernel로 구성합니다.

```powershell
uv sync
uv add 패키지명
uv add --dev 패키지명
uv remove 패키지명
uv lock
uv run python main.py
uv run python main.py --help
uv run python main.py check-environment
uv run pytest
uv run ruff check .
uv run jupyter lab
```

공유된 환경은 `uv sync --locked`를 사용합니다. 의존성을 의도적으로 변경한 경우 선언과 잠금 파일을 함께 검토합니다. 기여 규칙은 [공동 개발 가이드](docs/TEAM_TASKS.md)를 따릅니다.

### pytest 임시 경로 권한 문제

`uv run pytest`에서 Windows의 기존 `pytest-of-사용자명` 폴더에 접근할 수 없다는 오류(WinError 5)가 나면 이 실행에만 새 테스트 폴더를 지정합니다. 기존 테스트 캐시에도 접근할 수 없는 경우를 위해 캐시 플러그인을 끕니다.

```powershell
$testTemp = ".venv/pytest-" + [guid]::NewGuid().ToString("N")
uv run pytest --basetemp $testTemp -p no:cacheprovider
```

## 모델 런타임과 GPU 검증

현재 잠금 범위는 공통·개발 환경입니다. 이후 YOLO 런타임에 Ultralytics, torch, torchvision을 연결합니다. CPU PC는 공식 CPU 인덱스를, GPU PC는 장치·드라이버를 확인한 뒤 호환되는 공식 CUDA 인덱스를 사용합니다. 후보가 확정되면 `tool.uv.sources`와 `explicit = true`인 인덱스로 두 패키지의 출처를 선언하고 새로 잠급니다. CPU/GPU를 같은 프로젝트에서 제공할 경우 상호 배타적인 extras와 인덱스로 표현하고 각 조합의 잠금 동기화를 검증합니다. 서로 다른 GPU에서 필요한 빌드가 갈리면 별도 잠금 프로젝트로 관리합니다. [PyTorch 공식 설치 조합](https://pytorch.org/get-started/previous-versions/) · [uv PyTorch 가이드](https://docs.astral.sh/uv/guides/integration/pytorch/)

```powershell
nvidia-smi
uv run python scripts/check_environment.py
```

`nvidia-smi`로 GPU와 드라이버를 기록합니다. 명령이 경로에 없으면 PowerShell에서 `Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion`으로 Windows가 인식한 디스플레이 장치를 확인할 수 있습니다. 여기에 표시되는 CUDA 버전은 드라이버가 지원하는 수준이며 로컬 Toolkit은 설치된 경우 `nvcc --version`으로 확인합니다. PyTorch 설치 후에는 점검 결과에서 torch·torchvision 조합과 torch 경로, 빌드 CUDA, `torch.cuda.is_available()`, GPU 이름·메모리, 텐서가 실제 실행된 장치를 확인합니다. GPU 환경이 CPU로만 실행되면 설치 인덱스와 드라이버부터 확인합니다.

MMPose 1.x의 후보는 MMEngine과 MMCV 2.x이며 MMDetection 3.x는 검출기 선택 시 검토합니다. 예를 들어 MMDetection 3.3의 MMCV 범위는 2.0 이상 2.2 미만입니다. MMPose의 ViTPose 설정은 MMPreTrain을 요구합니다. OpenMMLab 인덱스에는 PyTorch 2.1/CUDA 12.1 대상의 MMCV 2.1.0 Windows x64 CPython 3.10 휠이 있습니다. 이 사례는 조사 출발점입니다. 해당 GPU에서 torch·torchvision·CUDA 빌드 조합, NumPy ABI, MMCV 연산 import와 각 모델 예측을 검증한 뒤 공통 환경과 합칠지 결정합니다. Windows 휠이 맞지 않으면 별도 uv 환경, 필요한 경우 네이티브 빌드 또는 선택적 WSL2를 검토합니다. [MMPose 설치 문서](https://mmpose.readthedocs.io/en/latest/installation.html) · [MMDetection 호환표](https://github.com/open-mmlab/mmdetection/blob/main/docs/en/notes/faq.md) · [ViTPose 설정](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/topdown_heatmap/coco/vitpose_coco.md) · [MMCV 휠 목록](https://download.openmmlab.com/mmcv/dist/cu121/torch2.1/index.html)

## 데이터와 다음 단계

AI-Hub 원본과 라벨은 `data/raw/`, 변환 결과는 `data/processed/`, 휴대폰 영상은 `data/external/`에 배치합니다. 분할 목록과 검수 기준은 [데이터 가이드](docs/DATA_GUIDE.md)를 참고합니다.

Phase 0에서는 환경 점검, CLI 도움말, 설정 로딩과 공통 출력 계약을 사용할 수 있습니다. CLI의 `validate-data`, `infer-image`, `infer-video`, `infer-stream`, `evaluate`는 향후 구현 위치입니다. 다음 Phase 1에서 같은 Wi-Fi의 휴대폰과 Windows PC 사이에 원본 스트림이 표시되는지 확인합니다. 이어 YOLO MVP, 데이터 준비, 4개 모델 학습과 비교, 시계열·판정 보정, 외부 평가, 최종 통합 순으로 진행합니다. [로드맵](docs/PROJECT_PLAN.md) · [공통 모델 규격](docs/MODEL_INTERFACE.md)

최종 산출물은 PC 실시간 데모, 네 모델의 파인튜닝 전후 비교표, 휴대폰 테스트 영상과 성공·실패 사례입니다. 관절 오차와 자세별 오탐·미탐·판단 불가, 처리 FPS·끊김·화면 지연을 측정합니다. [평가 계획](docs/EVALUATION.md)

시연 범위는 고정 단일 카메라와 작업자 1명입니다. 몸통 기울기는 화면에 투영된 2D 각도이며 카메라 방향과 관절 가림에 영향을 받습니다. 결과는 영상에 보이는 부담 자세 후보에 한정합니다.
