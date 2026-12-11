"""검수 JSON과 원본 사진으로 팀원용 관절 재검수 화면을 열어 준다."""

import argparse
import hashlib
import json
import webbrowser
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.preprocessing.check_review import check_frames


def build_editor(review_path: Path, image_dir: Path, output_dir: Path) -> Path:
    """입력 사진을 확인하고 검수본별 오프라인 HTML을 원자적으로 생성한다."""
    raw = review_path.read_bytes()
    review = json.loads(raw)
    _, images = check_frames(review, image_dir)
    if not images:
        raise ValueError("검수할 사진이 없습니다.")
    for frame in review["frames"]:
        if (frame["status"] not in ("미검수", "검수 중", "검수 완료", "판단 보류")
                or not isinstance(frame["note"], str)
                or type(frame["person"]) is not int or frame["person"] < -1):
            raise ValueError(f"검수 상태, 메모 또는 작업자 번호 오류: {frame['id']}")

    digest = hashlib.sha256(raw).hexdigest()
    payload = json.dumps({
        "review": review, "digest": digest,
        "images": [path.resolve().as_uri() for path in images],
    }, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    assets = Path(__file__).with_name("editor")
    html = (assets / "editor.html").read_text(encoding="utf-8")
    js = (assets / "editor.js").read_text(encoding="utf-8")
    html = html.replace('<script src="editor.js"></script>', f"<script>{js}</script>")
    html = html.replace("__REVIEW_DATA__", payload, 1)
    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / f"review-{digest[:16]}.html"
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output_dir, delete=False) as tmp:
        tmp.write(html)
    Path(tmp.name).replace(dest)
    return dest


def main() -> None:
    """저장소 루트에서 로컬 경로를 받아 에디터를 생성하고 기본 브라우저를 연다."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path, help="받은 최종 검수 JSON")
    parser.add_argument("images", type=Path, help="원본 JPG가 있는 상위 폴더")
    parser.add_argument("--no-open", action="store_true", help="브라우저 실행 생략")
    args = parser.parse_args()
    try:
        dest = build_editor(args.review, args.images, Path("outputs/team_review"))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"검수 에디터 생성 실패: {error}\n")
    print(dest.resolve())
    if not args.no_open:
        webbrowser.open(dest.resolve().as_uri())


if __name__ == "__main__":
    main()
