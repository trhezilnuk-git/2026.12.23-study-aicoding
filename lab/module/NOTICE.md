# 출처와 라이선스

## 이 실습 패키지에서 새로 만든 것

- 실습 앱 「오늘의 빵」(`app\`)과 교안(교안 묶음 `lab-교안.zip`의 `module-*` · `assets\`)은 이 강의를 위해 새로 작성했습니다.
- 빵집·상품·매장·리뷰 데이터는 모두 가상이며, `manage.py seed`가 고정 seed(42)로 만듭니다.
- 세 문제(상품 목록의 N+1 쿼리, 여러 화면에 복사된 회원가 규칙, 웹·DB·현재 시각에 묶인 픽업 판단)는 **강의용으로 일부러 넣은 구조**입니다. 실제 제품이나 오픈소스의 결함이 아닙니다.
- 교안 테마(어두운 고대비 색, 글꼴 설정)는 같은 과정의 종합 실습 교안에서 가져왔습니다.

## 함께 배포하는 패키지 (`wheels\`, `app\requirements.txt`)

| 패키지 | 버전 | 라이선스 |
|---|---|---|
| Django | 6.0.10 | BSD-3-Clause |
| asgiref | 3.13.0 | BSD-3-Clause |
| sqlparse | 0.6.1 | BSD-3-Clause |
| tzdata | 2026.6 | Apache-2.0 |

## 참고한 자료

- Claude Code 문서(code.claude.com/docs): skills(`.claude/skills/<이름>/SKILL.md`, `$ARGUMENTS`, `disable-model-invocation` · `model` · `effort`), settings(`language` · `model` · `plansDirectory` · `showClearContextOnPlanAccept`, 권한 `allow` · `deny`, `settings.local.json`), plan mode(common-workflows, permission-modes), sub-agents(`.claude/agents/`의 `tools` · `model`), 검증 명령과 증거 요구(best-practices). 2026-12-01에 Claude Code 2.1.333으로 확인.
- 교안의 Claude Code 화면 그림은 Claude Code 2.1.333을 실제로 실행해 잘라 낸 것입니다. 계정·버전에 따라 문구가 다를 수 있습니다.
- Django 문서: `select_related`, `prefetch_related`, `Subquery`, `CaptureQueriesContext`, `override_settings`, `SimpleTestCase`, `unittest.mock.patch`, 시간대(`timezone.localtime`).
- 우아한형제들 기술 블로그 아키텍처 규칙 검증 글(techblog.woowahan.com/26835): 설계 규칙을 실패하는 테스트로 바꾸는 방법. 교안에서 원리만 인용.
- mattpocock/skills(MIT): tdd 스킬의 "mock으로 대체(테스트 더블)는 시스템 경계에서만", code-review 스킬의 리뷰 두 축(규칙 준수 · 요구 충족) 원칙을 짧게 인용(스킬 파일은 배포하지 않음).
