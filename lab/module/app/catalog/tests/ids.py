"""기능 매핑(notes/FEATURE_MAP.md)과 테스트가 어긋나는 곳을 찾는 공통 로직."""

import ast
import re
from collections import Counter
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2]
MAP_PATH = APP_DIR / "notes" / "FEATURE_MAP.md"
DOMAIN = r"(?:CATALOG|PRICING|PICKUP|COMMON)"
FEATURE_ID = re.compile(rf"F-{DOMAIN}-\d{{3}}")
TEST_ID = re.compile(rf"T-{DOMAIN}-\d{{3}}-(?:FUNC|REG|INT|PERF)-\d{{3}}")
ENTRY = re.compile(r"(?:(T-[A-Z0-9-]+) → )?`([\w.]+\.test_\w+)`")
COMMENT_IDS = re.compile(r"(?: · [FT]-[A-Z0-9-]+)+$")


def split_comment(comment):
    """'기능: 이름 (P4) · F-… · T-…' → ('이름', ['F-…', 'T-…']). ID가 없는 주석은 그대로 이름이다."""
    tail = COMMENT_IDS.search(comment)
    if not tail:
        return comment, []
    name = re.sub(r" \([A-Z]+\d*\)$", "", comment[: tail.start()].removeprefix("기능: "))
    return name, tail.group().split(" · ")[1:]


def rows(text):
    """매핑 표의 기능 행을 [ID, 기능, 코드, 테스트, 번호] 목록으로 읽는다."""
    cells = ([c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("| "))
    return [row for row in cells if len(row) == 5 and row[0] != "기능 ID"]


def app_tests(app):
    """앱의 회귀 · 재현 테스트: {라벨: 테스트 바로 위 주석}."""
    found = {}
    files = [*(APP_DIR / app / "tests").glob("test_*_features.py"), *(APP_DIR / app / "tests").glob("test_*_problem.py")]
    for file in files:
        source = file.read_text(encoding="utf-8")
        lines = source.splitlines()
        for cls in (n for n in ast.parse(source).body if isinstance(n, ast.ClassDef)):
            for func in (n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")):
                first = min([func.lineno, *(d.lineno for d in func.decorator_list)])
                label = f"{app}.tests.{file.stem}.{cls.name}.{func.name}"
                found[label] = lines[first - 2].strip().removeprefix("#").strip()
    return found


def problems(app, text=None):
    """어긋난 곳을 사람이 읽는 문장 목록으로 돌려준다. 빈 목록이면 맞다."""
    table = rows(MAP_PATH.read_text(encoding="utf-8") if text is None else text)
    if not table:
        return ["매핑에 기능 행이 없다"]
    found = [f"기능 ID 형식이 다르다: {r[0]}" for r in table if not FEATURE_ID.fullmatch(r[0])]
    all_ids = [r[0] for r in table] + [test_id for r in table for test_id, _ in ENTRY.findall(r[3]) if test_id]
    found += [f"ID가 겹친다: {key}" for key, count in Counter(all_ids).items() if count > 1]
    tests = app_tests(app)
    mapped = set()
    for feature_id, feature, _code, cell, number in table:
        for test_id, label in ENTRY.findall(cell):  # 테스트 칸이 빈 행은 여기서 건너뛰게 된다
            if not label.startswith(f"{app}."):
                continue
            if not (TEST_ID.fullmatch(test_id) and test_id.startswith(f"T{feature_id[1:]}-")):
                found.append(f"{feature_id}: 테스트 ID가 없거나 기능 ID와 맞지 않는다 — {test_id or label}")
            mapped.add(label)
            name = label.rsplit(".", 1)[1]
            if label not in tests:
                found.append(f"{feature_id}: 매핑의 테스트가 없다 — {label}")
                continue
            comment_name, comment_ids = split_comment(tests[label])
            if comment_name != feature:
                found.append(f"{feature_id}: 테스트 주석이 기능 이름과 다르다 — {name}: {comment_name}")
            # 문제 1 테스트는 ID 규칙 전에 베이스라인이라 주석에 ID가 없다
            if comment_ids and comment_ids != [feature_id, test_id]:
                found.append(f"{feature_id}: 테스트 주석의 ID가 매핑과 다르다 — {name}: {' · '.join(comment_ids)}")
            if not name.startswith(f"test_{number.lower()}_"):
                found.append(f"{feature_id}: 테스트 이름이 검증 기준 번호 {number}로 시작하지 않는다 — {name}")
    found += [f"매핑에 없는 테스트 — {label}" for label in sorted(set(tests) - mapped)]
    return found
