---
name: dev-pipeline-v2
description: 개발 자동화 파이프라인 v2. 기존 스킬(Prompt Enhancer, Codex-Claude Loop, Code Changelog, Workthrough)을 연계하여 요청 → 분석 → 구현 루프 → 기록 → 요약까지 처리합니다. reviews-v2/ 폴더에 기록됩니다.
version: 2.1.0
---

# 개발 자동화 파이프라인 V2

기존 스킬들을 **오케스트레이션**하여 고품질 개발 파이프라인을 구현합니다.

## 🔗 연계 스킬 구조

```
┌─────────────────────────────────────────────────────────────────────┐
│                    dev-pipeline-v2 (오케스트레이터)                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Phase 1: 요구사항 분석                                              │
│  └── 🔗 Skill 호출: prompt-enhancer                                 │
│                                                                     │
│  Phase 2: 구현 루프 (반복 가능)                                       │
│  └── 🔗 Skill 호출: codex-claude-loop                               │
│      ┌─────────────────────────────────────────────────────────┐    │
│      │  Plan (Claude) → Validate (Codex) → Implement (Claude)  │    │
│      │       ↑              │                    │              │    │
│      │       └──────────────┴── Review (Codex) ←─┘              │    │
│      │                           │                              │    │
│      │                      Fix if needed → Re-validate         │    │
│      └─────────────────────────────────────────────────────────┘    │
│                                                                     │
│  Phase 3: 변경 기록                                                  │
│  └── 🔗 Skill 호출: code-changelog (reviews-v2/ 폴더)               │
│                                                                     │
│  Phase 4: 작업 요약 및 제안                                          │
│  └── 🔗 Skill 호출: workthrough-v2 (workthrough-v2/ 폴더)           │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## ⚠️ 필수 요구사항

### 의존성
- **Codex CLI**: `npm install -g @openai/codex`
- **OpenAI API Key**: 환경 변수 `OPENAI_API_KEY` 설정 필요
- **Python 3**: HTML 뷰어 서버 실행용 (`python -m http.server`)

### 사전 확인 (파이프라인 시작 시 자동 실행)
```bash
# Codex 설치 확인
codex --version

# API 키 설정 확인
echo $OPENAI_API_KEY | head -c 10
```

---

## 사용법

```
사용자: "dev-pipeline-v2로 [기능] 만들어줘"
또는
사용자: "[기능] 구현해줘" (dev-pipeline-v2 skill 활성화 상태)
```

---

## Phase 1: 요구사항 분석 (🔗 prompt-enhancer)

### 스킬 호출 시점
```
┌─────────────────────────────────────────┐
│ 📍 Phase 1 시작                          │
│ 🔗 Skill 호출: prompt-enhancer          │
└─────────────────────────────────────────┘
```

### 실행 내용

1. **prompt-enhancer 스킬 활성화**
   - 프로젝트 컨텍스트 자동 수집
   - package.json / pubspec.yaml / requirements.txt 분석
   - 기존 코드 패턴 파악

2. **상세 요구사항 문서 생성**
   - prompt-enhancer가 생성한 구조화된 요구사항 문서 활용
   - 프로젝트 아키텍처에 맞는 파일 구조 제안
   - 구현 범위 명확화

3. **사용자 확인**
   ```
   [prompt-enhancer 출력 결과]

   → "위 요구사항으로 진행할까요? (수정사항 있으면 말씀해주세요)"
   ```

### Phase 1 완료 조건
- [ ] prompt-enhancer 스킬 실행 완료
- [ ] 요구사항 문서 생성됨
- [ ] 사용자 승인 받음

**⚠️ 사용자 승인 없이 Phase 2 진행 금지**

---

## Phase 2: 구현 루프 (🔗 codex-claude-loop)

### 스킬 호출 시점
```
┌─────────────────────────────────────────┐
│ 📍 Phase 2 시작                          │
│ 🔗 Skill 호출: codex-claude-loop        │
│ 🔄 반복 피드백 루프 활성화               │
└─────────────────────────────────────────┘
```

### codex-claude-loop 워크플로우

이 Phase는 **codex-claude-loop** 스킬의 전체 워크플로우를 실행합니다:

```
┌─────────────────────────────────────────────────────────────────┐
│                    CODEX-CLAUDE LOOP                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Step 2-1: 계획 수립 (Claude)                                    │
│  - Phase 1 요구사항 기반 상세 구현 계획 작성                       │
│  - 파일별 구현 내용 정리                                          │
│  - 잠재적 이슈 사전 식별                                          │
│                                                                 │
│  Step 2-2: 계획 검증 (Codex)                                     │
│  ```bash                                                        │
│  echo "[계획 내용]" | codex exec --sandbox read-only            │
│  ```                                                            │
│  - 로직 오류 확인                                                 │
│  - 엣지 케이스 검토                                               │
│  - 아키텍처 문제 확인                                             │
│  - 보안 취약점 검토                                               │
│                                                                 │
│  Step 2-3: 피드백 반영                                           │
│  - Codex 피드백이 있으면 → 계획 수정 → Step 2-2 반복              │
│  - 문제 없으면 → Step 2-4 진행                                    │
│                                                                 │
│  Step 2-4: 코드 구현 (Claude)                                    │
│  - Edit, Write 도구로 파일 생성/수정                              │
│  - 변경 파일 목록 기록                                            │
│  ```                                                            │
│  ✅ [파일1] 생성 완료                                             │
│  ✅ [파일2] 수정 완료                                             │
│  ```                                                            │
│                                                                 │
│  Step 2-5: 코드 리뷰 (Codex)                                     │
│  ```bash                                                        │
│  echo "[변경된 코드]" | codex exec --sandbox read-only          │
│  ```                                                            │
│  - 버그 가능성 확인                                               │
│  - 성능 이슈 검토                                                 │
│  - 베스트 프랙티스 준수 확인                                       │
│  - 보안 취약점 검토                                               │
│                                                                 │
│  Step 2-6: 이슈 수정 (필요시)                                     │
│  - 이슈 발견 → Claude가 수정 → Step 2-5 재검증                    │
│  - 세션 이어가기: `codex exec resume --last`                      │
│  - 문제 없으면 → Phase 3 진행                                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Codex 모델 안내

> ⚠️ **ChatGPT 계정 사용 시**: `-m` 옵션 없이 기본 모델(`gpt-5-codex`)을 사용하세요.
> `gpt-4.1`, `gpt-4.1-mini` 등은 ChatGPT 계정에서 지원되지 않습니다.

```
계정 유형별 사용법:

ChatGPT 계정 (기본):
  codex exec --sandbox read-only "프롬프트"
  → gpt-5-codex 자동 사용

OpenAI API 키 (유료):
  codex exec -m gpt-4.1 --sandbox read-only "프롬프트"
  → 모델 선택 가능
```

### 세션 재사용

이슈 수정 후 재검증 시:
```bash
# 원래 세션 이어가기 (설정 자동 유지)
echo "수정된 코드를 다시 검토해주세요" | codex exec resume --last
```

### Phase 2 완료 조건
- [ ] 계획 수립 완료 (Claude)
- [ ] 계획 검증 통과 (Codex)
- [ ] 코드 구현 완료 (Claude)
- [ ] 코드 리뷰 통과 (Codex)
- [ ] 모든 이슈 해결됨

---

## Phase 3: 변경 기록 (🔗 code-changelog)

### 스킬 호출 시점
```
┌─────────────────────────────────────────┐
│ 📍 Phase 3 시작                          │
│ 🔗 Skill 호출: code-changelog           │
│ 📁 저장 위치: ~/reviews-v2/ (통합 경로)  │
│ 🌐 HTML 뷰어 자동 생성                   │
└─────────────────────────────────────────┘
```

### ⚠️ 중요: 통합 저장 경로

**모든 프로젝트의 리뷰 기록을 단일 경로에 저장합니다:**
- Windows: `C:\Users\{username}\reviews-v2\`
- Mac/Linux: `~/reviews-v2/`

**파일명에 프로젝트명을 포함**하여 대시보드에서 프로젝트별 구분이 가능합니다.

### 실행 내용

1. **reviews-v2 폴더 확인/생성 (홈 디렉토리)**
   ```bash
   mkdir -p ~/reviews-v2
   ```

2. **변경 이력 마크다운 생성**
   - 파일명: `YYYYMMDD_[프로젝트명]_[기능명].md`
   - 위치: `~/reviews-v2/`
   - 예시: `20251210_django_project4_로그인_기능.md`

   ```markdown
   # [기능명] 구현

   ## 📋 프로젝트 정보
   - **프로젝트**: [프로젝트명] (예: django_project4, project, odin_serverless)
   - **경로**: [프로젝트 경로]

   ## 📋 요청 사항
   [사용자 원본 요청]

   ## 📅 작업 일시
   [날짜 시간]

   ## 🔗 사용된 스킬
   - prompt-enhancer: 요구사항 분석
   - codex-claude-loop: 구현 + 검증 루프
   - code-changelog: 변경 기록
   - workthrough-v2: 작업 요약

   ## 🎯 구현 내용
   [구현한 기능 요약]

   ## 📁 변경된 파일

   ### 생성된 파일
   - [파일경로]: [목적]

   ### 수정된 파일
   - [파일경로]: [변경 내용 요약]

   ## 🔍 Codex 리뷰 결과
   [Phase 2 리뷰 요약]

   ## ✅ 결과
   [최종 결과 요약]

   ---
   *🤖 Generated with Claude Code - dev-pipeline-v2*
   *🔗 Skills: prompt-enhancer → codex-claude-loop → code-changelog → workthrough-v2*
   ```

3. **HTML 뷰어 자동 생성/업데이트** ⭐ 필수

   > **중요**: 매 실행마다 `index.html`을 자동으로 생성/업데이트합니다.

   **Step 3-1: index.html 존재 확인**
   ```bash
   # reviews-v2/index.html 확인
   ls [프로젝트경로]/reviews-v2/index.html
   ```

   **Step 3-2: index.html 생성 (최초 1회) 또는 업데이트 (매회)**

   `reviews-v2/index.html` 파일을 생성/업데이트합니다:

   ```html
   <!DOCTYPE html>
   <html lang="ko">
   <head>
       <meta charset="UTF-8">
       <meta name="viewport" content="width=device-width, initial-scale=1.0">
       <title>Dev Pipeline V2 - 변경 기록</title>
       <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
       <style>
           * { margin: 0; padding: 0; box-sizing: border-box; }
           body {
               font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #0d1117;
               color: #c9d1d9;
               display: flex;
               min-height: 100vh;
           }
           /* 사이드바 */
           .sidebar {
               width: 280px;
               background: #161b22;
               border-right: 1px solid #30363d;
               padding: 20px;
               overflow-y: auto;
               position: fixed;
               height: 100vh;
           }
           .sidebar h2 {
               color: #58a6ff;
               font-size: 14px;
               margin-bottom: 16px;
               padding-bottom: 8px;
               border-bottom: 1px solid #30363d;
           }
           .sidebar ul { list-style: none; }
           .sidebar li { margin-bottom: 4px; }
           .sidebar a {
               color: #8b949e;
               text-decoration: none;
               font-size: 13px;
               display: block;
               padding: 6px 10px;
               border-radius: 6px;
               transition: all 0.2s;
           }
           .sidebar a:hover { background: #21262d; color: #c9d1d9; }
           .sidebar a.active { background: #1f6feb; color: #fff; }
           /* 메인 콘텐츠 */
           .content {
               flex: 1;
               margin-left: 280px;
               padding: 40px;
               max-width: 900px;
           }
           .content h1 { color: #58a6ff; margin-bottom: 24px; }
           .content h2 { color: #c9d1d9; margin: 24px 0 16px; padding-bottom: 8px; border-bottom: 1px solid #30363d; }
           .content h3 { color: #8b949e; margin: 16px 0 12px; }
           .content p { line-height: 1.6; margin-bottom: 16px; }
           .content ul, .content ol { margin: 16px 0; padding-left: 24px; }
           .content li { margin-bottom: 8px; line-height: 1.5; }
           .content code {
               background: #161b22;
               padding: 2px 6px;
               border-radius: 4px;
               font-family: 'Consolas', monospace;
               font-size: 14px;
           }
           .content pre {
               background: #161b22;
               padding: 16px;
               border-radius: 8px;
               overflow-x: auto;
               margin: 16px 0;
           }
           .content pre code { background: none; padding: 0; }
           /* 반응형 */
           @media (max-width: 768px) {
               .sidebar { width: 100%; height: auto; position: relative; }
               .content { margin-left: 0; padding: 20px; }
           }
       </style>
   </head>
   <body>
       <nav class="sidebar">
           <h2>📋 변경 기록 목록</h2>
           <ul id="file-list"></ul>
       </nav>
       <main class="content">
           <div id="markdown-content">
               <h1>Dev Pipeline V2 - 변경 기록</h1>
               <p>좌측 목록에서 문서를 선택하세요.</p>
           </div>
       </main>
       <script>
           // 파일 목록 (자동 생성됨)
           const files = [
               // FILE_LIST_PLACEHOLDER
           ];

           const fileList = document.getElementById('file-list');
           const content = document.getElementById('markdown-content');

           // 파일 목록 렌더링
           files.forEach((file, index) => {
               const li = document.createElement('li');
               const a = document.createElement('a');
               a.href = '#';
               a.textContent = file.replace('.md', '').replace(/_/g, ' ');
               a.onclick = (e) => {
                   e.preventDefault();
                   loadMarkdown(file);
                   document.querySelectorAll('.sidebar a').forEach(el => el.classList.remove('active'));
                   a.classList.add('active');
               };
               if (index === 0) a.classList.add('active');
               li.appendChild(a);
               fileList.appendChild(li);
           });

           // 마크다운 로드
           async function loadMarkdown(filename) {
               try {
                   const response = await fetch(filename);
                   const text = await response.text();
                   content.innerHTML = marked.parse(text);
               } catch (error) {
                   content.innerHTML = '<p>파일을 불러올 수 없습니다.</p>';
               }
           }

           // 첫 번째 파일 자동 로드
           if (files.length > 0) loadMarkdown(files[0]);
       </script>
   </body>
   </html>
   ```

   **Step 3-3: 파일 목록 자동 업데이트**

   새 마크다운 파일 생성 후, `index.html`의 `files` 배열을 업데이트합니다:

   ```javascript
   // 예시: 파일 추가 시
   const files = [
       "20251202_143000_사용자_프로필_수정.md",  // 최신 파일이 맨 위
       "20251201_100000_로그인_기능.md",
       // ... 이전 파일들
   ];
   ```

   > **구현 방법**: 마크다운 파일 생성 후, `index.html`의 `FILE_LIST_PLACEHOLDER` 주석을
   > 실제 파일 목록으로 교체합니다. 최신 파일이 배열 맨 앞에 오도록 정렬합니다.

4. **README.md 생성** (최초 1회)

   `reviews-v2/README.md` 파일 생성:
   ```markdown
   # Dev Pipeline V2 - 변경 기록

   이 폴더는 `dev-pipeline-v2` 스킬로 생성된 코드 변경 기록을 보관합니다.

   ## 문서 확인 방법

   ```bash
   cd [프로젝트_전체_경로]/reviews-v2
   python -m http.server 4000
   ```

   브라우저에서 http://localhost:4000 접속

   ## 파일 구조

   - `index.html`: HTML 뷰어 (자동 생성/업데이트)
   - `YYYYMMDD_HHMMSS_[기능명].md`: 변경 기록 파일
   ```

   > **참고**: `[프로젝트_전체_경로]`는 실제 프로젝트 절대 경로로 대체됩니다.
   > 예: `C:\Users\username\project` 또는 `/home/username/project`

### Phase 3 완료 조건
- [ ] reviews-v2 폴더 존재 확인
- [ ] 변경 이력 .md 파일 생성
- [ ] index.html 생성/업데이트 완료 ⭐
- [ ] 파일 목록 자동 갱신 완료

---

## Phase 4: 작업 요약 및 제안 (🔗 workthrough-v2)

### 스킬 호출 시점
```
┌─────────────────────────────────────────┐
│ 📍 Phase 4 시작                          │
│ 🔗 Skill 호출: workthrough-v2           │
│ 📁 저장 위치: ~/workthrough-v2/ (통합)   │
└─────────────────────────────────────────┘
```

### ⚠️ 중요: 통합 저장 경로

**모든 프로젝트의 작업 요약을 단일 경로에 저장합니다:**
- Windows: `C:\Users\{username}\workthrough-v2\`
- Mac/Linux: `~/workthrough-v2/`

### 실행 내용

1. **workthrough-v2 폴더 확인/생성 (홈 디렉토리)**
   ```bash
   mkdir -p ~/workthrough-v2
   ```

2. **작업 요약 문서 생성**
   - 파일명: `YYYY-MM-DD_[프로젝트명]_[기능명].md`
   - 위치: `~/workthrough-v2/`
   - 예시: `2025-12-10_django_project4_로그인_기능.md`

   ```markdown
   # [기능명] 작업 요약

   ## 프로젝트 정보
   - **프로젝트**: [프로젝트명]
   - **경로**: [프로젝트 경로]

   ## 개요
   2-3문장으로 무엇을 했는지 요약

   ## 주요 변경사항
   - 개발한 것: XXX 기능 추가
   - 수정한 것: YYY 버그 수정
   - 개선한 것: ZZZ 성능 향상

   ## 핵심 코드 (필요시만)
   ```typescript
   // 핵심 로직만 간단히
   const key = value
   ```

   ## 결과
   - ✅ 빌드 성공
   - ✅ Codex 리뷰 통과

   ## 다음 단계 (제안)
   - [ ] 다음에 구현해야 할 기능
   - [ ] 다음에 수정해야 할 부분
   - [ ] 개선할 수 있는 부분
   ```

3. **HTML 뷰어 생성** (첫 실행 시)
   - workthrough-v2 폴더에 index.html 생성 (reviews-v2와 동일한 형식)
   - Python 서버로 확인: `python -m http.server 4001`

### Phase 4 완료 조건
- [ ] workthrough-v2 폴더 존재 확인
- [ ] 작업 요약 .md 파일 생성
- [ ] 다음 단계 제안 포함

---

## 최종 완료 보고

```
┌─────────────────────────────────────────────────────────────────┐
│                    🎉 파이프라인 V2 완료                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ✅ Phase 1: 요구사항 분석 (🔗 prompt-enhancer)                  │
│  ✅ Phase 2: 구현 루프 (🔗 codex-claude-loop)                    │
│     - 계획 검증: 통과                                            │
│     - 코드 리뷰: 통과                                            │
│     - 수정 횟수: N회                                             │
│  ✅ Phase 3: 변경 기록 (🔗 code-changelog)                       │
│     - HTML 뷰어: 자동 생성/업데이트 완료 ⭐                       │
│  ✅ Phase 4: 작업 요약 (🔗 workthrough-v2)                       │
│                                                                 │
│  📁 산출물 (통합 경로):                                          │
│  - 변경 이력: ~/reviews-v2/[프로젝트명]_[기능명].md              │
│  - 작업 요약: ~/workthrough-v2/[프로젝트명]_[기능명].md          │
│                                                                 │
│  🌐 통합 리포트 대시보드:                                        │
│  → http://localhost:5500 접속                                   │
│  → /report-server start 로 서버 시작                            │
│                                                                 │
│  💡 다음 단계 제안:                                              │
│  - [workthrough-v2에서 제안한 내용]                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 옵션

### 전체 스킬 연계 모드 (기본)
```
dev-pipeline-v2 [기능]
→ 모든 스킬 연계 실행 (4 Phases)
```

### 특정 Phase 생략
```
dev-pipeline-v2 --skip-codex [기능]
→ Phase 2의 Codex 검증/리뷰 생략 (Claude만 구현)

dev-pipeline-v2 --skip-changelog [기능]
→ Phase 3 생략 (변경 기록 생략)

dev-pipeline-v2 --skip-workthrough [기능]
→ Phase 4 생략 (작업 요약 생략)
```

### 단계별 확인 모드
```
dev-pipeline-v2 --step-by-step [기능]
→ 각 Phase/Step마다 사용자 확인 후 진행
```

### 빠른 모드
```
dev-pipeline-v2 --fast [기능]
→ 기본 모델 사용, 간소화된 리뷰 (ChatGPT 계정 호환)
```

---

## 기존 dev-pipeline과의 차이점

| 항목 | dev-pipeline (v1) | dev-pipeline-v2 |
|------|-------------------|-----------------|
| **구조** | 단일 파일, 모든 로직 내장 | 스킬 오케스트레이션 |
| **요구사항 분석** | 자체 분석 | 🔗 prompt-enhancer |
| **계획 검증** | ❌ 없음 | 🔗 codex-claude-loop |
| **코드 구현** | Claude 직접 | 🔗 codex-claude-loop |
| **코드 리뷰** | bash 명령어 | 🔗 codex-claude-loop |
| **피드백 루프** | ❌ 없음 | ✅ 자동 수정 → 재검증 |
| **변경 기록** | 직접 md 생성 | 🔗 code-changelog |
| **HTML 뷰어** | ✅ index.html 자동 생성 | ✅ index.html 자동 생성 ⭐ |
| **작업 요약** | ❌ 없음 | 🔗 workthrough-v2 |
| **다음 단계 제안** | ❌ 없음 | ✅ 자동 제안 |
| **저장 위치** | reviews/ | reviews-v2/, workthrough-v2/ |
| **의존성** | 없음 | Codex CLI, OpenAI API |

---

## 에러 처리

### Codex 모델 지원 오류 시
```
⚠️ 모델 지원 오류
ERROR: The 'gpt-4.1-mini' model is not supported when using Codex with a ChatGPT account.

원인: ChatGPT 계정에서는 gpt-4.1, gpt-4.1-mini 등 모델 사용 불가

해결: -m 옵션 없이 기본 모델 사용
  codex exec --sandbox read-only "프롬프트"
```

### Codex 연결 실패 시
```
⚠️ Codex 연결 실패
원인: [에러 메시지]

선택:
1. Codex 없이 계속 진행 (v1 방식으로 fallback)
2. 파이프라인 중단
```

### API 키 미설정 시
```
⚠️ OpenAI API 키가 설정되지 않았습니다.

설정 방법:
- Windows: set OPENAI_API_KEY=sk-...
- Mac/Linux: export OPENAI_API_KEY=sk-...

설정 후 다시 시도해주세요.
```

### 피드백 루프 무한 반복 방지
```
⚠️ Codex 리뷰 3회 연속 이슈 발견

선택:
1. 현재 상태로 진행 (리뷰 이슈 무시)
2. 사용자가 직접 확인 후 결정
3. 파이프라인 중단
```

---

## 실행 예시

### 입력
```
dev-pipeline-v2로 사용자 프로필 수정 기능 만들어줘
```

### 출력 흐름
```
┌─────────────────────────────────────────┐
│ 📍 Phase 1 시작                          │
│ 🔗 Skill 호출: prompt-enhancer          │
└─────────────────────────────────────────┘

[prompt-enhancer 출력: 상세 요구사항 문서]

→ 이대로 진행할까요?

---
(사용자 승인 후)
---

┌─────────────────────────────────────────┐
│ 📍 Phase 2 시작                          │
│ 🔗 Skill 호출: codex-claude-loop        │
│ 🔄 반복 피드백 루프 활성화               │
└─────────────────────────────────────────┘

Codex 설정: gpt-4.1, reasoning=medium

Step 2-1: 계획 수립 중...
Step 2-2: Codex 계획 검증 중...
✅ 계획 검증 완료 - 문제 없음

Step 2-4: 코드 구현 중...
✅ profile_screen.dart 생성 완료
✅ profile_provider.dart 수정 완료
✅ profile_repository.dart 생성 완료

Step 2-5: Codex 코드 리뷰 중...
⚠️ 이슈 발견: null 체크 누락 (profile_screen.dart:42)

Step 2-6: 이슈 수정 중...
✅ profile_screen.dart 수정 완료

Step 2-5: Codex 재검증 중... (resume --last)
✅ 코드 리뷰 완료 - 이슈 없음

---

┌─────────────────────────────────────────┐
│ 📍 Phase 3 시작                          │
│ 🔗 Skill 호출: code-changelog           │
│ 📁 저장 위치: reviews-v2/               │
│ 🌐 HTML 뷰어 자동 생성                   │
└─────────────────────────────────────────┘

📄 reviews-v2/20251202_143000_사용자_프로필_수정.md 생성 완료
🌐 reviews-v2/index.html 업데이트 완료

---

┌─────────────────────────────────────────┐
│ 📍 Phase 4 시작                          │
│ 🔗 Skill 호출: workthrough-v2           │
│ 📁 저장 위치: workthrough-v2/           │
└─────────────────────────────────────────┘

📄 workthrough-v2/2025-12-02_14_30_사용자_프로필_수정.md 생성 완료

---

┌─────────────────────────────────────────────────────────────────┐
│                    🎉 파이프라인 V2 완료                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ✅ Phase 1: 요구사항 분석 (🔗 prompt-enhancer)                  │
│  ✅ Phase 2: 구현 루프 (🔗 codex-claude-loop)                    │
│     - 계획 검증: 통과                                            │
│     - 코드 리뷰: 통과 (수정 1회)                                  │
│  ✅ Phase 3: 변경 기록 (🔗 code-changelog)                       │
│     - HTML 뷰어: 자동 업데이트 완료 ⭐                            │
│  ✅ Phase 4: 작업 요약 (🔗 workthrough-v2)                       │
│                                                                 │
│  📁 산출물:                                                      │
│  - reviews-v2/20251202_143000_사용자_프로필_수정.md              │
│  - reviews-v2/index.html (HTML 뷰어) ⭐                         │
│  - workthrough-v2/2025-12-02_14_30_사용자_프로필_수정.md         │
│                                                                 │
│  🌐 문서 확인:                                                   │
│  - cd [프로젝트_전체_경로]/reviews-v2 && python -m http.server 4000│
│  - → http://localhost:4000 접속                                │
│                                                                 │
│  💡 다음 단계 제안:                                              │
│  - 프로필 이미지 업로드 기능 추가                                 │
│  - 프로필 수정 히스토리 기능 구현                                 │
│  - 단위 테스트 추가                                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```
