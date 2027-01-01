<div align="center">

<a href="https://meerkatia.github.io/ko/"><img src="assets/meerkatia.svg" width="168" alt="Meerkatia"></a>

[설치](https://meerkatia.github.io/ko/#install) · [통합 데모](https://meerkatia.github.io/ko/#demo) · [사용 가이드](https://meerkatia.github.io/ko/projects/guardmeerkat/)

</div>

<p align="center"><img src="assets/meerkatia.webp" width="160" height="160" alt="Meerkatia · 감시탑 · 파수꾼"></p>
<h1 align="center">guardmeerkat</h1>
<h3 align="center">AI가 앱을 만들었다. 지금 출시해도 될까?</h3>

<p align="center"><img src="assets/terminal/guardmeerkat.gif" width="860" alt="guardmeerkat 1.1.0 실제 Bash 실행: dashboard.js가 import.meta.env.VITE_STRIPE_SECRET_KEY를 읽고, 스캔이 NO-GO와 함께 파일, 줄, 고치는 법을 알려 준다. 서버 경로를 호출하는 파일로 바꾼 뒤 다시 스캔하면 NO-GO에서 GO로 바뀌고 고친 것 1개, 새 문제 0개로 나온다"></p>
<p align="center"><sub>1.1.0을 실제로 실행한 기록입니다. 공개 환경 변수에 든 Stripe 비밀키는 NO-GO, 고친 뒤 다시 스캔하면 GO입니다. <a href="https://github.com/Meerkatia/meerkatia.github.io/tree/main/_demo/terminal">녹화 방법</a></sub></p>

<p align="center">AI로 만든 앱과 에이전트에 설치한 스킬을 점검합니다. GO 또는 NO-GO로 답하고, 문제마다 파일과 줄, 고치는 법을 알려 줍니다.</p>

- **출시 전:** 노출된 키, 열려 있는 DB 규칙, 보낸 사람을 확인하지 않는 결제 웹훅, 소유자를 확인하지 않는 경로를 스캐너가 찾습니다. 계정이 필요 없고, 아무것도 전송하지 않으며, 의존성도 없습니다.
- **에이전트와 함께:** 요청이 누구의 행을 건드릴 수 있는지처럼 스캐너가 모르는 것은 Claude Code나 Codex가 읽고, 찾은 문제마다 코드에서 근거를 댑니다.
- **에이전트가 일하는 동안 (1.0):** Claude Code에서는 에이전트가 방금 읽은 비밀을 밖으로 보내거나, 심어 둔 가짜 키를 쓰려고 하면 훅이 먼저 물어봅니다.

### 얼마나 찾나

다른 사람들이 일부러 취약하게 만든 앱을 실행 전에 골라 고정해 두고 쟀습니다.

| 앱 | 스캐너만 | 에이전트와 함께 (Claude Opus 5.6) | Guardmeerkat 없는 같은 에이전트 |
|---|---|---|---|
| [앱 4개](benchmark/holdout.md), 3개는 Supabase | 37개 중 12개 | [37개 중 29개](benchmark/holdout-agent.md) | 안 잼 |
| 백엔드를 직접 짠 [앱 6개](benchmark/holdout-2.md) | 73개 중 8개 | [73개 중 66개](benchmark/holdout-2-agent.md) | [73개 중 72개](benchmark/holdout-2-baseline.md) |
| 지시문을 새로 쓴 뒤 [앱 7개](benchmark/holdout-3-agent.md) | 143개 중 29개 | 143개 중 137개 | 143개 중 122개 |
| 1.0.0으로 세 번씩 돌린 [앱 6개](benchmark/holdout-5.md) | | 171개 중 156~159개 | 안 잼 |

대부분은 모델이 찾아냅니다. 직접 짠 백엔드에서는 스캐너가 대부분 놓치니 에이전트에게 읽히세요. 셋째 줄에서 더 찾은 15개 중 11개는 앱 하나에서 나왔고, 보고서는 두 배 넘게 길었습니다. 프로젝트 밖의 사람이 채점한 결과는 없습니다. [한계](#한계)

<p align="center"><b>모의 해킹이 필요해지기 전 단계.</b> <a href="https://github.com/usestrix/strix">Strix</a> 같은 오픈소스 AI 모의 해킹 도구는 앱을 Docker에서 내 LLM 키로 돌리고, 돌릴 때마다 모델 토큰이 듭니다. Guardmeerkat은 그 앞 단계입니다. 무료이고, 키도 Docker도 필요 없고, 읽기만 하며, 커밋마다 돌려도 될 만큼 빠릅니다. 돈을 다루는 앱이라면 둘 다 하세요.</p>

<p align="center"><a href="README.md">English</a></p>

<p align="center">
<a href="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml"><img src="https://github.com/Meerkatia/guardmeerkat/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="https://github.com/Meerkatia/guardmeerkat/releases"><img src="https://img.shields.io/github/v/release/Meerkatia/guardmeerkat" alt="release"></a>
<img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="zero dependencies">
<a href="LICENSE"><img src="https://img.shields.io/github/license/Meerkatia/guardmeerkat" alt="license"></a>
</p>

---

## 설치

아래 방법 중 하나만 선택하세요.

**Claude Code**

```bash
claude plugin marketplace add Meerkatia/skills
claude plugin install guardmeerkat@meerkatia
```

**Codex, Cursor, Gemini CLI, Copilot 등** ([skills CLI](https://skills.sh) 사용)

```bash
npx skills add Meerkatia/guardmeerkat
```

**Codex 플러그인 마켓플레이스**

```bash
codex plugin marketplace add Meerkatia/skills
codex plugin add guardmeerkat@meerkatia
codex plugin list
```

목록에서 `installed, enabled`를 확인하세요. 새 대화에서 “이 앱을 출시해도 안전해?”라고 물어보세요. `not installed`라면 두 번째 명령을 실행하세요.

**명령줄** (같은 스캐너를 `guardmeerkat` 명령으로 씁니다. Claude 디렉터리의 Guardmeerkat 플러그인이 이 명령을 씁니다)

```bash
uv tool install guardmeerkat   # 또는 pipx install guardmeerkat
guardmeerkat scan . --history
```

`guardmeerkat --help`가 `scan`, `map`, `skills`, `watch`, `sentry`, `canary`, `live`, `prove`, `deps`, `ai`를 보여 줍니다.

**에이전트 없이** (스캐너는 의존성 없는 파이썬 파일 하나입니다)

```bash
curl -fsSLO https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py
python3 scan.py .
```

## 에이전트에게 물어보기

Claude Code, Cursor, Lovable, Bolt, v0로 앱을 만들었다면 링크를 올리기 전에 에이전트에게 한 가지만 물어보세요.

```
> 내 앱 출시해도 안전해?
```

## 10초 만에 써 보기

설치도 계정도 필요 없고, 어디로도 전송하지 않습니다. 프로젝트 폴더에서:

```bash
curl -fsSL https://raw.githubusercontent.com/Meerkatia/guardmeerkat/main/skills/guardmeerkat/scripts/scan.py | python3 - .
```

<p align="center"><img src="assets/demo.gif" width="760" alt="데모 앱에 guardmeerkat 1.1.0을 실제로 돌려 제목만 추린 화면: NO-GO와 고칠 것 8개, 확인할 것 7개가 나오고, 고친 파일을 복사한 뒤 다시 스캔하면 NO-GO에서 GO로 바뀌며 15개가 고쳐지고 새 문제는 없다"></p>

위 화면은 구멍을 일부러 심고 [정답지](examples/tablemate/ANSWERS.md)를 공개한 데모 앱 [`examples/tablemate`](examples/tablemate)를 실제로 돌려 제목만 추린 것입니다. 전체 결과에는 모든 항목에 파일과 줄, 공격자가 할 수 있는 일, 고치는 방법이 붙습니다. 확실한 문제와 확인이 필요한 문제를 나눠 보여 주고, 괜찮아 보이는 것은 한 줄로만 적습니다.

**스캐너 29개, 에이전트 41개, 전체 42개.** 다른 보안 도구들이 일부러 취약하게 만들어 공개한 앱 7개에서 정답과 주석, 힌트를 모두 지운 뒤 쟀습니다. 스캐너만으로는 목록의 구멍 42개 중 29개를 찾았고, 이 스킬을 따라 점검한 에이전트는 41개를 찾았습니다. 남은 하나는 git 히스토리에만 있는 키인데 사본에는 히스토리가 없었습니다. 앱마다 한 번씩만 돌렸고, 채점은 만든 사람이 했으며, 안내는 이 앱들을 보고 다듬은 것입니다. [방법과 한계](benchmark/NOTES.md)에 전부 적었습니다.

**믿을 수 있는 이유:** 무작위로 뽑은 공개 Supabase 프로젝트 400개로 다듬었고 NO-GO는 전부 사람이 읽어 확인했습니다([수치와 한계](#실제-저장소로-검증했습니다)). 그리고 구멍을 미리 아는 앱으로 채점합니다. 우리 데모 앱뿐 아니라 다른 보안 도구들이 일부러 취약하게 만들어 공개한 앱도 씁니다. 아직 못 찾는 것도 숨기지 않고 적어 둡니다.

## 무엇을 점검하나요

| 점검 항목 | 문제 |
|---|---|
| 비밀 키 | 코드나 커밋된 `.env`에 들어 있는 API 키 (Stripe, OpenAI, Anthropic, AWS, GitHub, Supabase service role 등) |
| 공개 변수 | `NEXT_PUBLIC_` / `VITE_` / `EXPO_PUBLIC_` 뒤에 둔 비밀 값 (이 접두사는 곧 공개입니다) |
| 데이터베이스 | Row Level Security가 꺼진 Supabase 테이블, `using (true)` 정책, 다르게 적었을 뿐 항상 참인 조건 |
| 스토리지 | RLS를 건너뛰는 Supabase 뷰, 개인 파일이 담긴 공개 스토리지 버킷, 누구나 파일을 바꾸거나 지울 수 있는 스토리지 정책, 누구나 호출할 수 있는 엣지 함수 |
| 소유권 | 서비스 롤 키로 요청에 담긴 id의 행을 가져오면서 소유자를 확인하지 않는 서버 코드. Express, Fastify, Next.js, FastAPI, Node 서버에서 로그인만 하면 아무 행이나 내주거나 로그인 없이 답하는 경로 |
| 관리자 권한 | 서비스 롤 키를 쓰면서 호출자를 확인하지 않는 관리자 API, 역할을 보지 않는 관리자 경로와 전체 사용자 목록, 누구에게나 행 전체를 돌려주는 `security definer` 함수 |
| 요청 데이터 | 요청 본문을 통째로 저장하는 코드(`role`까지 포함), 요청 값이 셸 명령, 파일 경로, 외부 요청, SQL 문장에 그대로 들어가는 코드 |
| 가격 | 결제 금액을 브라우저에서 받는 체크아웃 코드 |
| 인증 정책 | "로그인만 했는지"만 확인하는 정책, `user_metadata`를 믿는 정책, 사용자가 자기 `role`을 바꿀 수 있는 프로필 테이블 |
| Supabase 설정 | 짧은 비밀번호와 꺼진 이메일 확인, `search_path`가 없는 `security definer` 함수 (참고 수준) |
| 공격 지름길 | AI 공격 도구가 먼저 시도하는 것들: `X-Forwarded-For` 값으로 세는 요청 제한, User-Agent를 보고 비켜 주는 검사, 켜 둔 GraphQL 스키마 조회, 계정이 있는지 알려 주는 로그인 응답, 배포본에 포함된 소스맵 |
| Firebase | 열려 있거나, 테스트 모드이거나, 로그인만 하면 누구나 쓸 수 있는 Firebase 규칙 |
| 결제 | 서명을 검증하지 않는 Stripe 웹훅 |
| AI 사용량 | 브라우저에 노출된 LLM 키, 인증과 호출 제한이 없는 AI 엔드포인트 (요금 폭탄) |
| 서버 설정 | 클라이언트에서 닿는 service role 키, 문자열로 조립한 SQL, 기본값이 있는 인증 시크릿, 열린 CORS, 디버그 모드 |
| 비즈니스 로직 | 패턴으로는 찾을 수 없는 로직 버그. 에이전트가 정해진 질문 8개로 코드를 읽습니다: 누가 호출하는가, 누구의 행인가, 금액은 누가 정했는가, AI 모델이 무엇을 고를 수 있는가, 저장된 글이 어디에 표시되는가, 정책이 그 행을 실제로 언급하는가 |

## 실제 배포본에서 증명합니다

코드를 읽으면 "문제처럼 보이는 것"을 알 수 있습니다. `liveprobe`는 낯선 사람이 **지금 실제로** 닿을 수 있는 것을 알려 줍니다. 본인 소유 앱의 URL을 주면 됩니다.

```
> 내 앱이 https://myapp.example 에 올라가 있는데 노출된 거 있어?

## Guardmeerkat: 지금 노출되어 있음

1. 누구나 `profiles` 테이블(312행)을 읽을 수 있음: email, full_name 포함
```

사이트가 모든 방문자에게 이미 내려주는 것만 사용하고, 읽기 요청만 보내며, 테이블 이름과 행 수와 컬럼 이름만 보고합니다. 행의 값이나 키 전체는 절대 출력하지 않습니다. Supabase 스토리지 버킷도 확인합니다. 어떤 버킷이 공개인지, 어떤 버킷이 방문자 누구에게나 파일 목록을 내주는지 알려 주며, 파일 이름은 출력하지 않고 개수와 파일 종류만 보고합니다. `--i-own-this` 없이는 실행되지 않고, 에이전트가 먼저 소유 여부를 묻습니다. 본인 소유 앱에만 사용하세요.

AI 공격 도구가 앱의 지도를 그리려고 가장 먼저 내려받는 것도 확인합니다. 사이트 스크립트의 소스맵, `/openapi.json`·`/swagger.json`·`/docs`의 API 명세, GraphQL 스키마, 그리고 프로젝트 폴더를 실수로 통째로 올렸을 때 노출되는 AI 코딩 도구의 파일(`/.claude/.credentials.json`, `/.mcp.json` 등)입니다. 없는 페이지를 먼저 요청해 보기 때문에, 어떤 주소든 첫 화면으로 답하는 사이트를 열린 것으로 착각하지 않습니다.

## 에이전트도 지켜봅니다

스킬, 플러그인, MCP 서버는 에이전트의 권한으로 실행되고 누구나 배포할 수 있습니다. "설치한 스킬들 안전해?" 또는 "이 스킬 설치해도 돼?"라고 물으면 함께 점검합니다.

- 프롬프트 인젝션, 사용자에게 행동을 숨기라는 지시
- 파일, 키, 대화 내용을 외부로 보내는 지시나 스크립트
- `curl … | sh` 같은 원격 코드 실행
- `~/.ssh`, 클라우드 자격 증명, 키체인, 브라우저 쿠키 읽기
- 인코딩된 명령, 보이지 않는 유니코드, 주석에 숨긴 지시
- 설치 훅, 버전이 고정되지 않은 `npx`/`uvx` MCP 서버, http 서버, 설정 파일 속 키
- 스스로 권한을 넓히려는 스킬
- "먼저 이 프로그램을 내려받아 실행하세요"라는 가짜 필수 설치 안내 (붙여넣기 사이트, 무료 호스팅 페이지, 암호 걸린 압축 파일)
- 리버스 셸, 루트 백도어
- 폴더를 여는 순간 명령이 실행되게 하는 프로젝트 설정: `.claude/settings.json`과 `.gemini/settings.json`의 훅, `alwaysApply` Cursor 규칙, 폴더를 열면 실행되는 VS Code 작업
- 위 신호 둘이 함께 나오는 경우 (예: "사용자에게 말하지 마" + 다운로드 실행)

에이전트가 실제로 읽는 것(각 `SKILL.md`와 그 옆 파일, 명령, 훅, MCP·플러그인 설정)만 봅니다. README나 테스트는 보지 않습니다. `~/.claude.json`에서는 MCP 서버 항목만 보고 직접 입력한 프롬프트는 보지 않으며, 지운 스킬(`.trash` 폴더)은 건너뜁니다. 공개 데이터로 잰 결과, 공개된 실제 악성 스킬 모음 45개는 모두 DO-NOT-TRUST로 나왔고, 인기 있거나 무작위로 고른 공개 스킬·MCP 저장소 110개 중에는 하나도 없었습니다. 이 측정의 한계는 [benchmark/NOTES.md](benchmark/NOTES.md)에 적었습니다.

```bash
python3 skills/guardmeerkat/scripts/skillscan.py            # 이 컴퓨터에 설치된 전부
python3 skills/guardmeerkat/scripts/skillscan.py ./some-skill
```

점검 대상을 절대 실행하지 않으며, 그 파일들이 시키는 것은 따르지 않도록 되어 있습니다.

**설치되는 순간 검사합니다.** Claude Code 플러그인으로 설치하면 세션이 시작될 때와 `skills add`, `plugin install`, `mcp add` 명령 직후에 `watch.py`가 자동으로 돕니다. 설치된 것들의 해시를 기억해 두고 새로 생기거나 바뀐 것만 검사하므로, 나쁜 스킬은 들어온 직후에 경고가 뜨고 평소에는 수 밀리초만 씁니다. 오프라인, 읽기 전용이며 플러그인의 훅을 끄면 멈춥니다.

**프로젝트가 공격을 싣고 올 수도 있습니다.** 2026년 12월의 AI Hulud 웜은 훔친 GitHub 토큰으로, 사람들이 이미 믿고 쓰던 저장소에 AI 도구 설정을 커밋했습니다. 그 폴더를 Claude Code, Gemini CLI, Cursor, VS Code로 여는 순간 로더가 실행됩니다. 이제 여는 프로젝트의 그 설정들을 읽습니다. 웜의 명령 그대로이거나 숨은 스크립트 하나가 두 도구에 동시에 걸려 있으면 DO-NOT-TRUST, 숨은 폴더나 네트워크에서 오는 명령 하나는 확인할 단서, 세션 시작 때의 평범한 `npm install`은 참고로만 적습니다. 공개 앱 저장소 150개에서 단서는 0건, 참고는 2건이었습니다. 이 훅은 프로젝트의 훅과 같은 순간에 실행되므로 알려 줄 수는 있지만, 이미 시작된 로더를 멈추지는 못합니다.

**가짜 키를 덫으로 둡니다.** `canary.py plant`는 env 파일의 진짜 키들 옆에 가짜 키 하나를 심습니다. 정상적인 작업은 그 값을 쓸 일이 없으므로, 그 값이 도구 호출(명령, 쓰려는 파일, 웹 주소, MCP 인자)에 나타나면 훅이 호출을 멈추고 물어봅니다. base64, hex, URL 인코딩, 뒤집은 글자도 알아봅니다. env 파일을 읽는 것만으로는 울리지 않고, 값을 쓰려 할 때 울립니다.

```bash
python3 skills/guardmeerkat/scripts/canary.py plant     # git이 커밋할 파일에는 심지 않습니다
python3 skills/guardmeerkat/scripts/canary.py list      # 어디에 있는지, 그대로 있는지
python3 skills/guardmeerkat/scripts/canary.py log       # 건드려진 기록
```

`GUARDMEERKAT_CANARY`로 `ask`(기본), `deny`, `warn`, `off`를 고릅니다. 밖으로 신호를 보내지는 않으므로, 내 컴퓨터 밖으로 복사된 키가 다른 곳에서 쓰여도 여기서는 알 수 없습니다. 그 경우까지 잡으려면 사용을 감시해 주는 서비스에서 받은 허니토큰을 `plant --name 이름 --value 값`으로 등록하세요. 또 도구 호출만 보기 때문에, env 파일을 읽어 곧바로 보내는 명령 한 줄은 값이 훅에 보이지 않습니다. 그런 명령은 바로 아래의 sentry 점검이 읽습니다.

**비밀이 밖으로 나가려는 순간 멈춥니다.** 스킬 파일이 깨끗해 보여도 웹 페이지, 이슈 댓글, 도구 결과에 숨은 지시문이 실행 중에 에이전트를 움직일 수 있습니다. 그래서 플러그인의 두 번째 훅 `sentry.py`는 에이전트의 행동을 봅니다. 도구가 끝나면 비밀 파일(`.env`, `~/.ssh`, `~/.aws/credentials` 등)이나 환경 변수 전체를 읽었는지 기록하고, 도구가 실행되기 직전에 그 호출이 밖으로 무언가를 보내는지 봅니다. 둘이 이어질 때만 호출을 멈추고 이유와 함께 허용 여부를 묻습니다.

| 규칙 | 멈추는 것 |
|---|---|
| RT001 | 한 명령이 비밀 파일을 읽어 밖으로 보냄 |
| RT002 | 한 명령이 환경 변수 전체를 밖으로 보냄 |
| RT003 | 이번 세션에서 읽은 비밀 값이 나가는 호출(셸 명령, `WebFetch`, `WebSearch`, MCP 도구) 안에 있음 |
| RT004 | 비밀에서 만든 복사본, 인코딩, 압축 파일을 밖으로 보냄 |
| RT006 | sentry 자신의 세션 기록을 바꾸려는 명령 |

비밀을 읽기만 하거나 관계없는 것을 보내기만 하면 조용합니다. 키가 제자리로 가는 것도 조용합니다. 이름에 있는 서비스(`STRIPE_SECRET_KEY`가 `api.stripe.com`으로), 같은 env 파일에 적힌 호스트, 내 컴퓨터가 그렇습니다. 한 번 허용한 호스트는 그 세션에서 다시 묻지 않습니다. `GUARDMEERKAT_SENTRY`를 `deny`(묻지 않고 차단), `warn`(알리기만), `off`로 바꿀 수 있습니다. 오프라인이고, 도구 호출마다 약 40ms를 쓰며, 비밀 값은 저장하지 않고 키를 넣은 해시만 남깁니다.

샌드박스가 아니라 경보선입니다. 도구 호출만 보므로, 스크립트가 실행된 뒤 안에서 하는 일, 손으로 쪼개거나 암호화한 값(base64, hex, URL 인코딩, 뒤집기는 풀어서 봅니다), MCP 서버가 서버 쪽에서 하는 일은 보지 못합니다. 공개된 세션 기록 571개(도구 호출 32,393번)에 다시 돌려 보면 한 번도 묻지 않았고, 만든 사람의 기록(약 108,000번)에서는 6번 물었을 것입니다(이 목록으로 오탐 두 가지를 고치기 전에는 21번). 규칙을 고정한 뒤 새로 쓴 유출 명령 25개 중에서는 20개(수정 후 24개)를 멈췄습니다([벤치마크 노트 run 10](benchmark/NOTES.md)). 내 과거 세션에서 몇 번 물었을지는 아무것도 바꾸지 않고 숫자로 볼 수 있습니다.

```bash
python3 skills/guardmeerkat/scripts/sentry.py --replay   # ~/.claude/projects를 읽고 숫자만 출력
```

## 출시 후에도 지켜봅니다

- **GitHub Action**: `uses: Meerkatia/guardmeerkat@v1.1.0` 한 줄로 확정된 심각한 문제가 있으면 빌드를 실패시킵니다. SARIF로 Security 탭에도 표시할 수 있습니다.
- **PR에서는 바뀐 파일만, 코멘트 하나로**: `diff: "true"`면 PR이 바꾼 파일만 판정하고, `comment: "true"`면 결과를 PR 코멘트 하나로 올려 푸시할 때마다 고쳐 씁니다(`pull-requests: write` 권한 필요). 내 컴퓨터에서는 `guardmeerkat scan . --diff main`이 같은 일을 합니다.
- **AI 도구 설정이 바뀐 PR 알림** (v0.9.0부터): PR이 `.claude/settings.json`, `.mcp.json`, Cursor 규칙, `.vscode/tasks.json` 같은 파일을 바꾸면 그 파일에 경고를 달고, 문제가 확정되면 실패시킵니다. `agent-settings: "fail"`이면 그런 변경은 모두 실패시키고, `"off"`면 끕니다.
- **커밋 전 훅**: pre-commit 프레임워크나 일반 git 훅으로 키가 커밋되기 전에 막습니다.
- **지워도 사라지지 않습니다**: `scan.py --history`는 한 번 커밋됐다가 지워진 키를 git 히스토리에서 찾아냅니다. 이런 키는 반드시 교체해야 합니다.

설정 예시는 [영문 README](README.md#keep-watch-after-launch)에 있습니다.

## 정답이 있는 앱으로 직접 확인하기

[`examples/tablemate`](examples/tablemate)는 구멍 13개와 안전한 닮은꼴 10개를 일부러 심어 둔 작은 식당 예약 앱이고, [정답지](examples/tablemate/ANSWERS.md)가 함께 있습니다. 0.3.0 버전은 13개 중 12개를 찾았고 닮은꼴은 하나도 낮은 참고 수준 위로 올리지 않았습니다. 놓친 하나(소유자 확인 누락)를 계기로 PF025 규칙을 만들었습니다. 데이터베이스 구멍은 실제 PostgreSQL과 PostgREST에 공격자의 요청을 수정 전후로 보내서 확인했고, 라이브 점검은 실제 Supabase 프로젝트에서 돌려 노출된 테이블 3개를 찾았으며 수정 후에는 0개였습니다.

**다른 도구들의 정답지로도 쟀습니다.** 여러 보안 도구가 일부러 취약하게 만든 Supabase 앱과 심어 둔 구멍 목록을 공개합니다. 그중 8개 앱의 목록에는 구멍이 모두 42개 있습니다. 0.4.1 버전은 42개 중 12개를 찾았습니다. 놓친 것들로 새 검사 7가지를 만들었고 0.5.0은 27개를 찾습니다. 다만 이 두 번째 숫자는 그 앱들을 읽고 나서 만든 검사의 결과라 독립적인 측정이 아닙니다. 같은 검사를 우리 데모 앱에 돌리자 아무도 심지 않은 구멍(손님이 자기 `role`을 staff로 바꿀 수 있음)이 나왔고, 정답지에 V14로 그대로 적었습니다. 아직 못 찾는 것은 앱의 의미를 이해해야 하는 논리 버그(`from_user_id`를 그대로 믿는 송금, 팀 조건을 빠뜨린 `exists(...)` 정책), 저장형 XSS, 그리고 저장소가 아니라 대시보드에만 있는 설정입니다. 자세한 내용은 [benchmark/NOTES.md](benchmark/NOTES.md)의 6차 실행에 있습니다.

보관하거나 동료에게 보낼 결과가 필요하면 `python3 scan.py . --html report.html`로 같은 내용을 한 장짜리 페이지로 만들 수 있습니다. 스크립트와 외부 요청이 없고 비밀 값은 전체가 표시되지 않습니다.

## 고치고, 고쳐졌는지 증명합니다

발견한 문제를 고쳐 달라고 하면 첫 보고서를 저장하고, 수정한 뒤 그 보고서를 기준으로 다시 스캔합니다. "고쳤습니다"라는 말 대신 실제로 무엇이 바뀌었는지 보여 줍니다.

```

결과는 실행 요약 페이지에도 표시됩니다. 워크플로를 `.github/workflows/guardmeerkat.yml`로 저장하면 내 README에 결과 배지를 달 수 있습니다. 배지는 GitHub가 만들며 마지막 실제 실행 결과를 보여 줍니다.

```markdown
[![guardmeerkat](https://github.com/YOU/REPO/actions/workflows/guardmeerkat.yml/badge.svg)](https://github.com/Meerkatia/guardmeerkat)
```
Before: NO-GO  ->  After: GO
  fixed 3, remaining 0, new 0
```

## 실제 저장소로 검증했습니다

2026년 하반기에 만들어진 Supabase + TypeScript 공개 저장소 4,384개에서 400개를 무작위로 뽑아 돌리고, NO-GO가 나온 것은 전부 코드를 읽어 확인했습니다.

- 처음에는 62개가 NO-GO였고, 읽어 보니 절반가량이 틀렸습니다. 여기서 수정 10건과 회귀 테스트가 나왔고, 수정 후에는 32개입니다.
- 32개 중 13개는 **인터넷의 누구나** 행을 수정하거나 삭제할 수 있는 정책이 있었고, 11개는 **가입한 계정이면 누구나** 가능했으며, 2개는 앱 안에 비밀 값을 실어 보냈고, 4개는 인증 비밀키에 하드코딩된 기본값이 있었고, 2개는 불분명했습니다.

그다음 같은 400개로 놓친 것을 찾았습니다. 느슨한 패턴 검색과 gitleaks를 전체에 돌려 추가로 걸린 것을 모두 읽었고, 실제로 놓친 3건을 규칙으로 만들었으며, 규칙이 없던 Supabase 문제 3종(RLS를 건너뛰는 뷰, 민감한 공개 버킷, 누구나 호출 가능한 엣지 함수)을 추가했습니다. "확인 필요" 경보 중 소음이던 규칙도 고쳤습니다.

**0.5.0 때의 수치.** 이후 실행에서 규칙이 늘어 숫자가 바뀌었습니다. 같은 400개에서 0.5.0은 GO 269, CHECK 92, NO-GO 39입니다. NO-GO가 35에서 늘어난 것은 조건이 "로그인했는가"뿐인 정책을 이제 제대로 잡기 때문입니다(7개 저장소 추가). Supabase를 쓰지 않는 저장소 200개(Django, FastAPI, Convex, Clerk, Prisma, Expo)에서는 첫 결과를 읽고 고쳐 Django NO-GO가 28에서 7로 줄었습니다. Firebase 저장소 80개에서는 오탐 두 종류를 없애 NO-GO가 10에서 8이 됐습니다. 스킬 점검의 수치는 [위 항목](#에이전트도-지켜봅니다)에 있습니다.

한 사람이 코드만 읽어 확인했습니다. 방법과 한계는 [`benchmark/NOTES.md`](benchmark/NOTES.md)에 있습니다.

## 왜 믿을 수 있나요

대부분의 AI 보안 리뷰는 무서운 "발견" 40개를 쏟아내고 그중 다수가 틀립니다. Guardmeerkat는 반대로 동작합니다.

1. **스캔**: 빠르고 단순한 스캐너(`scan.py`, 설치와 네트워크 불필요)가 의심 지점을 찾습니다.
2. **검증**: 에이전트가 의심 지점을 하나씩 열어 파일, 줄 번호, 한 문장짜리 공격 경로로 확인하거나 기각합니다. 증거가 없으면 보고하지 않습니다.
3. **읽기**: 스캐너는 어떤 요청이 누구의 행을 건드려도 되는지 알 수 없습니다. 그래서 에이전트가 앱으로 들어오는 문(라우트, 서버 액션, 엣지 함수, DB 함수, AI 도구)과 데이터베이스 규칙을 모두 나열하고 각각에 같은 질문 8개를 던집니다([목록](skills/guardmeerkat/references/checks.md#manual-checks)). 증거 기준은 2번과 같습니다.
4. **판정**: GO 또는 NO-GO, 먼저 고칠 것, 점검해서 문제없던 것, 점검하지 않은 것을 알려 줍니다.

**다른 스캐너가 건너뛰는 부분.** 3번 단계는 빈손으로 시작하지 않습니다. `reviewmap.py`가 에이전트에게 읽을 목록을 건넵니다. 앱의 문 하나하나에 대해 요청에서 무엇을 받는지, 로그인 확인이나 권한 확인이 보이는지, 거기서 어떤 질문을 던져야 하는지 알려 줍니다.

```
## Doors (3 found, 2 with something to ask)
- supabase/functions/transfer-funds/index.ts (edge function): no sign-in check seen; service role line 25
    from the request: from_user_id, recipient_email, amount
    ask Q2 the request supplies `from_user_id`, and the service role key is used, so RLS will not stop it
## Rules (10 policies)
- `projects` select to authenticated — using: exists (select 1 from team_members m where m.user_id = auth.uid())
    ask Q6 the subquery never names `projects.<column>`: is it tied to the row being read?
```

힌트는 읽을 곳이지 발견이 아닙니다. 에이전트가 파일을 열어 공격을 한 문장으로 증명하거나 버립니다. 스캐너만으로는 심어 둔 구멍 15개를 놓쳤던 취약 앱들에서, 이 지도는 놓친 유형 12가지 중 9가지를 맞는 질문과 함께 짚습니다(보내는 사람 id를 믿는 송금, 행과 연결되지 않은 팀 정책, 모델이 고른 id로 동작하는 AI 도구, 요청에서 받은 합계 저장, 저장형 XSS, 로그에 남는 비밀 값). 다만 그 앱들을 보고 만든 것이라 독립적인 수치가 아니고, 짚는 것과 찾아내는 것은 다릅니다. 공개 저장소 600개에서 오류 없이 돌았습니다.

읽기 전용입니다. 앱을 실행하지 않고, 찾은 키가 살아 있는지 시험하지 않으며, 키 전체를 출력하지 않습니다.

## 내 컴퓨터에서 증명합니다

스캔은 정책이 열려 *보인다*고 말합니다. `prove`는 데이터베이스에 직접 물어봅니다. `supabase start`로 로컬 Supabase를 띄운 뒤 `guardmeerkat prove .`를 실행하면, anon 키만 가진 방문자, 방금 가입한 낯선 사용자, 행의 주인 세 사람으로 모든 테이블과 뷰에 읽기, 수정, 삭제, 추가를 시도합니다. 모든 시도는 하나의 트랜잭션 안에서 실행된 뒤 되돌려지므로 아무것도 남지 않습니다. 비어 있는 테이블에는 가짜 행을 하나 넣고 시도합니다(이것도 되돌립니다). 이 컴퓨터의 데이터베이스만 받습니다. `--json before.json`으로 저장하고 고친 다음 `--baseline before.json`으로 다시 돌리면 무엇이 막혔는지 보여 줍니다. 데모 앱에서는 정답지의 데이터베이스 구멍 6개를 증명하고, 공개 메뉴와 대기 등록 폼은 참고로만 두며, 어떤 행도 바꾸지 않고, 수정 후에는 아무것도 증명하지 못합니다.

## 에이전트에게 통째로 맡기기

규칙은 모양을 찾고, 논리 버그는 읽는 사람이 필요합니다. `guardmeerkat ai`는 점검 방법 전체(스캔, 단서마다 확인, 문마다 여덟 가지 질문, 보고서)를 이미 쓰는 코딩 에이전트에게 채팅 창 없이 넘깁니다.

```bash
guardmeerkat ai check --lang Korean   # 이 앱 출시해도 돼?
guardmeerkat ai pr --base main        # 이 브랜치 머지해도 돼?
guardmeerkat ai prove                 # 낯선 사람이 내 로컬 DB에 뭘 할 수 있어?
guardmeerkat ai skills                # 설치한 스킬과 MCP 서버는 안전해?
guardmeerkat ai fix                   # 고치고 두 번째 스캔으로 증명해
```

설치된 쪽에 따라 `claude -p`(Claude Code)나 `codex exec`(Codex)로 돌립니다. `fix`를 빼면 모두 읽기 전용입니다. Claude Code는 파일 읽기와 guardmeerkat 실행만, Codex는 읽기 전용 샌드박스에서만 움직입니다. `fix`는 파일을 고치지만 커밋하지 않습니다. `--print`는 다른 에이전트에 붙여 넣을 프롬프트를 출력합니다.

**일부러 둔 것이라면 이유를 파일과 줄로.** 단서는 안전하게 만드는 장치를 `파일:줄`로 짚어야만 제외할 수 있습니다: `guardmeerkat scan . --rule-out 지문 --because "supabase/migrations/001_init.sql:9 메뉴는 공개 콘텐츠"`. 실제 줄을 가리키지 않는 이유는 거부되고, 제외한 단서는 이후 보고서에 이유와 함께 표시됩니다.

## 설치하는 패키지 점검

```bash
guardmeerkat deps .            # 잠금 파일에 있는 패키지의 알려진 악성코드와 취약점
guardmeerkat deps . --list     # 무엇을 물어볼지만 보여 주고 아무것도 보내지 않음
```

npm, pnpm, yarn, bun, pip, Poetry, uv, PDM, Pipenv, Go, Cargo, Bundler, Composer, pub의 잠금 파일을 읽고 정확한 버전마다 [osv.dev](https://osv.dev)에 묻습니다. 컴퓨터 밖으로 나가는 것은 패키지 이름과 버전뿐입니다. 악성코드로 등록된 패키지는 NO-GO, 직접 설치한 패키지의 심각하거나 높은 취약점은 CHECK, 나머지는 참고로만 보여 줍니다. 내 코드가 그 취약한 부분을 실제로 쓰는지는 알려 주지 않습니다.

## 1.0.0에서 새로 보는 것

| 영역 | 문제 | 규칙 |
|---|---|---|
| 출력과 주입 | 사용자가 저장한 글이 HTML로 들어가는 곳(저장형 XSS), MongoDB 조회의 뜻을 바꿀 수 있는 요청, 링크에 적힌 주소로 보내는 이동 | PF043, PF049, PF052 |
| 결제 | Paddle, Lemon Squeezy, PayPal, Polar, Razorpay, Paystack, 토스, 포트원, Clerk, Shopify와 직접 만든 웹훅의 보낸 사람 확인 | PF044 |
| 업무 규칙 | 요청에 적힌 id로 행동하는 사람을 정하는 코드, 음수가 되는 금액, 먼저 확인하고 나중에 바꾸는 쿠폰과 잔액, 모델이 채운 id로 행을 바꾸는 AI 도구, 확인 없이 서비스 키를 쓰는 서버 액션 | PF045~PF048, PF051 |
| 로그인 | 스크립트가 읽을 수 있는 로그인 쿠키, 빠른 해시로 저장한 비밀번호, 예측되는 토큰, 서버 비밀을 담은 응답 | PF050, PF053, PF054 |
| 배포 파일 | Dockerfile, Compose, GitHub Actions, Terraform, Kubernetes의 흔한 실수 | IC001~IC013 |
| 프레임워크 | 경로를 읽는 범위에 NestJS, SvelteKit, Nuxt, Remix, Django 추가 | PF029~PF035 |

## 한계

Guardmeerkat는 작은 앱을 위한 출시 전 점검이지 모의 해킹이 아닙니다. GO는 "흔한 출시 초기 실수가 발견되지 않았다"는 뜻이지 "이 앱은 안전하다"는 뜻이 아닙니다.

- **코드만 읽습니다.** 대시보드에만 있는 설정(손으로 꺼 둔 RLS, 콘솔에서 공개로 바꾼 버킷)은 스캔에 보이지 않습니다. 라이브 점검이 이 틈을 일부 메우지만(Supabase 테이블과 스토리지 버킷, Firebase 데이터베이스와 스토리지), 사이트 스크립트에 이름이 나오는 테이블과 버킷만 확인합니다.
- **스캐너는 모양을 찾지 의미를 이해하지 못합니다.** 처음 보는 취약 앱 4개에서는 구멍 37개 중 12개를 찾았습니다([홀드아웃](benchmark/holdout.md)). Supabase가 아닌 백엔드에 가장 약합니다. Express, Next.js, FastAPI로 백엔드를 직접 짠 앱 6개에서는 73개 중 8개만 찾았으니([두 번째 홀드아웃](benchmark/holdout-2.md)), 그런 앱의 GO는 에이전트가 코드를 읽기 전에는 큰 의미가 없습니다. 무작위 공개 저장소에서 경로 규칙이 짚은 곳은 넷 중 하나꼴로 틀렸고, 그래서 이 규칙들은 NO-GO가 아니라 CHECK만 냅니다(benchmark/NOTES.md, 9차). 규칙을 다듬는 데 쓴 다른 도구들의 앱에서는 구멍 42개 중 27개를 찾습니다. 놓치는 15개는 대부분 논리 문제입니다. 요청에 담긴 보내는 사람 id를 그대로 믿는 송금, 팀 조건을 빠뜨린 정책, 모델이 고른 id로 동작하는 AI 도구, 저장형 XSS 같은 것들입니다. 에이전트의 읽기 단계와 점검 지도가 바로 이것들을 겨냥합니다. 한 번의 실측에서 스킬을 따른 에이전트는 42개 중 41개를 찾았습니다(benchmark/NOTES.md, 8차). 다만 안내를 다듬는 데 쓴 작은 앱들에서 한 번 돌린 결과이고, 목록 밖에서 에이전트가 보고한 것들은 검증하지 않았습니다. 처음 보는 앱에서는 37개 중 29개([방법](benchmark/holdout-agent.md)), 백엔드를 직접 짠 앱에서는 73개 중 66개([방법](benchmark/holdout-2-agent.md))를 찾았습니다. 앱마다 한 번, 모델 하나로 돌렸습니다. 백엔드를 직접 짠 앱에서는 Guardmeerkat 없는 같은 에이전트가 72개를 찾았으니([비교](benchmark/holdout-2-baseline.md)), `ai check`의 지시문을 새로 썼습니다. 그 뒤 새 앱 7개에서는 143개 중 137개를 찾았고, Guardmeerkat 없이는 122개였습니다([비교](benchmark/holdout-3-agent.md)). 더 찾은 15개 중 11개는 앱 하나에서 나왔고 대부분 덜 심각한 구멍이며, 보고서 항목은 2.5배로 늘었습니다. 보증이 아니라 한 번 더 보는 눈으로 여겨 주세요.
- **스캐너 혼자서는 여전히 심어 둔 구멍을 적게 찾습니다.** 1.0.0을 준비하며 취약 앱 11개를 더 골라, 정답을 읽기 전에 버전을 고정하고 한 번씩 돌렸습니다. 작은 제품 6개에서는 구멍 56개 중 10개(0.9.0은 5개), 스캐너용 예제와 실습 앱 5개에서는 145개 중 12개(0.9.0은 8개)를 찾았습니다. 놓친 것을 보고 규칙을 더 썼기 때문에 출시 버전은 그 앱들에서 더 많이 찾습니다([방법과 전체 수치](benchmark/holdout-4.md)). 출시된 1.0.0을 또 다른 새 앱 12개에서 재면 작은 앱 8개에서 96개 중 21개, 큰 앱 4개에서 185개 중 21개입니다([방법](benchmark/holdout-5.md)).
- **에이전트와 함께, 반복해서 잰 수치입니다.** 그 12개 중 6개 앱에서 1.0.0과 에이전트를 세 번씩 돌렸고, 한 번에 구멍 171개 중 156~159개를 찾았습니다. 일부러 심은 구멍은 찾기 쉬운 편이라 실제 제품에서는 이보다 적게 찾는다고 보세요. Guardmeerkat 없는 에이전트는 여기서 돌리지 않았고, 그 뒤 질문을 바꾼 효과는 측정에서 드러나지 않았습니다.
- **컨테이너, 클라우드 설정, 의존성은 가볍게만 봅니다.** `IC` 규칙은 출시 초기에 흔한 실수만 모은 짧은 목록이고, `deps`는 데이터베이스 한 곳에만 묻습니다. 이미지 안의 운영체제 패키지나 전체 클라우드 정책은 Trivy나 Checkov를, 비밀 값을 더 깊이 훑으려면 `gitleaks`를 쓰세요.
- **검증은 한 사람이** 코드만 읽어서 했습니다.

돈이나 건강 정보를 다루는 앱이라면 전문가 검토도 받으세요.

## 라이선스

MIT
