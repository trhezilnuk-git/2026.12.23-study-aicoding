# 선택 스킬의 출처 — 쓸지는 참여자가 정한다

이 폴더는 공개 스킬의 고정본이다. 스킬마다 출처의 한 커밋을 그대로 복사해 두었고, 내용은 고치지 않았다. 두 곳에서 쓴다.
- 오전 모듈의 오픈 소스 스킬 설치: 모듈 교안(문제 2 · 3)의 설치 프롬프트가 이 폴더에서 여섯 스킬을 복사한다.
- 레거시 현대화 챌린지: 교안 3부에서 만드는 하네스에 넣을지 내가 정한다. 넣으려면 `install.md`의 글을 `bakerydemo`에서 켠 Claude 창에 보낸다.

| 스킬 | 출처 · 고정본 | 라이선스 | 쓸 수 있는 곳 |
|---|---|---|---|
| `upgrade-wagtail` | Wagtail 코어 팀(Thibaud Colas) Gist https://gist.github.com/thibaudcolas/d85d8931fa59c889c38fbb253aa6a60b · rev `46dabcf9d557bc8b20f1121f158081af9d831981`(2026-02-04) · 소개 https://next.wagtail.org/blog/an-agent-skill-to-upgrade-your-wagtail-site/ | MIT(스킬 머리말 `license: MIT`) | 챌린지: 거칠 판의 순서 확인, 릴리스 노트의 고려 사항, 의존성, 보고서 |
| `tdd` · `diagnosing-bugs` · `codebase-design` · `code-review` · `grilling` | Matt Pocock https://github.com/mattpocock/skills · 커밋 `abeeaf95660ba9e8b7c753eb38f441ca707a8823`(2026-11-19) | MIT(`LICENSE-mattpocock-skills.txt`) | 깨진 곳 원인 찾기(`/diagnosing-bugs`) · 두 번째 리뷰(`/code-review`) · 테스트를 하나 먼저 쓰고 통과시키기를 되풀이하며 조금씩 고치기(`/tdd`) |
| `requesting-code-review` | superpowers(Jesse Vincent) https://github.com/obra/superpowers · 커밋 `522986dabe61efd8bee711a6ffe30df679cf6195`(v7.1.0) — 스킬 폴더만 복사(플러그인 · 시작 훅 없이) | MIT(`LICENSE-superpowers.txt`) | 두 번째 리뷰(모듈 문제 2 · 3) |

표에 쓰임을 적지 않은 둘이 하는 일:
- `/grilling`: 내 계획이나 결정을 Claude가 질문으로 끝까지 따져 묻는다(질문마다 추천 답을 붙인다). 내가 「됐다」고 할 때까지 일을 시작하지 않는다.
- `/codebase-design`: 모듈의 인터페이스를 설계하거나, 테스트를 붙일 자리(seam: 구현이 바뀌어도 그대로인 공개 지점)를 정할 때 쓰는 설계 용어와 원칙이다.

## 쓸 때 알아 둘 점

- `upgrade-wagtail`은 「브랜치를 만들고 단계마다 커밋하라」고 한다. 누가 커밋할지는 교안 3부에서 만든 하네스의 규칙(CLAUDE.md)을 따른다. 사람이 커밋하기로 했으면, 커밋할 때가 되면 멈추고 알려 달라고 프롬프트에 적는다.
- `upgrade-wagtail`은 「동작이 정말 바뀌었으면 테스트를 고치라」고 한다. 기대값을 누가 · 언제 바꿀지는 교안 3부에서 만든 하네스에서 정한다(「검증 기준」). 테스트를 고쳐서 통과시키면 동작을 지킨 것이 아니다.
- `upgrade-wagtail`은 릴리스 노트를 인터넷에서 읽는다. 이때 WebFetch 확인 창(Claude가 웹 페이지를 읽어도 되는지 묻는 창)이 뜬다. 주소가 Wagtail 문서(`docs.wagtail.org`)나 GitHub `wagtail/wagtail`이면 Yes, 그 밖은 주소를 보고 정한다.
- 스킬을 썼다는 사실만으로 결과가 옳다고 보지 않는다. 판단은 내 테스트와 화면 비교로 한다.
- mattpocock 스킬은 용어집 · 설계 결정 기록 · 이슈 트래커가 있다고 가정한다. 이 저장소에는 없다. 스킬을 쓸 때 Claude는 이 파일을 보지 않으니, 프롬프트에 「용어집 · 설계 결정 기록 · 이슈 트래커는 없으니 만들지 말고 건너뛰어 줘」라고 적는다.
