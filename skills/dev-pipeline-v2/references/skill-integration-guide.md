# 스킬 연계 가이드

## 연계 스킬 전체 구조

```
dev-pipeline-v2
├── Phase 1: prompt-enhancer (요구사항 분석)
├── Phase 2: codex-claude-loop (구현 루프)
│   ├── Step 2-1: 계획 수립 (Claude)
│   ├── Step 2-2: 계획 검증 (Codex)
│   ├── Step 2-3: 피드백 반영
│   ├── Step 2-4: 코드 구현 (Claude)
│   ├── Step 2-5: 코드 리뷰 (Codex)
│   └── Step 2-6: 이슈 수정 → 재검증 (반복)
├── Phase 3: code-changelog (변경 기록)
└── Phase 4: workthrough-v2 (작업 요약)
```

---

## 1. prompt-enhancer

**역할**: 간단한 개발 요청을 상세한 요구사항으로 변환

**호출 시점**: Phase 1 (요구사항 분석)

**입력**: 사용자의 간단한 요청
```
"로그인 기능 만들어줘"
```

**출력**: 구조화된 요구사항 문서
```markdown
# 로그인 기능 구현 요구사항

## 프로젝트 컨텍스트
- Framework: Flutter 3.16.0
- Architecture: Clean Architecture
- State Management: Riverpod
...

## 구현 범위
### Presentation Layer
- 화면: lib/presentation/auth/login_screen.dart
...
```

**참조 파일**: `~/.claude/skills/prompt-enhancer/SKILL.md`

---

## 2. codex-claude-loop

**역할**: 이중 AI 엔지니어링 루프 - Claude가 계획/구현, Codex가 검증/리뷰

**호출 시점**: Phase 2 (구현 루프)

**핵심 철학**:
- **Claude Code**: 아키텍처, 계획, 실행
- **Codex**: 검증, 코드 리뷰
- **연속 리뷰**: 각 AI가 상대방의 작업을 리뷰
- **컨텍스트 핸드오프**: 마지막으로 정리한 쪽이 계속 진행

### 워크플로우 상세

```
┌─────────────────────────────────────────────────────────────┐
│                    CODEX-CLAUDE LOOP                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Plan (Claude) ──────────────────────────────────────────┐  │
│       │                                                  │  │
│       ▼                                                  │  │
│  Validate Plan (Codex)                                   │  │
│       │                                                  │  │
│       ├── 문제 발견 → 계획 수정 → Validate 반복 ─────────┘  │
│       │                                                     │
│       ▼ (문제 없음)                                         │
│  Implement (Claude)                                         │
│       │                                                     │
│       ▼                                                     │
│  Review Code (Codex)                                        │
│       │                                                     │
│       ├── 이슈 발견 → Fix (Claude) → Review 반복 ──────┐    │
│       │                                               │    │
│       ▼ (이슈 없음)                                   │    │
│  완료 ────────────────────────────────────────────────┘    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 명령어 패턴

| 단계 | 명령어 | 목적 |
|------|--------|------|
| 계획 검증 | `echo "[계획]" \| codex exec -m gpt-4.1 --sandbox read-only` | 로직 오류 확인 |
| 구현 | Claude Edit/Write 도구 | 파일 생성/수정 |
| 코드 리뷰 | `echo "[코드]" \| codex exec -m gpt-4.1 --sandbox read-only` | 버그/성능 확인 |
| 세션 이어가기 | `echo "[추가질문]" \| codex exec resume --last` | 컨텍스트 유지 |
| 수정 후 재검증 | `echo "[수정내용]" \| codex exec resume --last` | 이슈 해결 확인 |

**참조 파일**: `~/.claude/skills/codex-claude-loop/SKILL.md`

---

## 3. code-changelog

**역할**: 코드 변경사항 자동 문서화

**호출 시점**: Phase 3 (변경 기록)

**저장 위치**: `[프로젝트]/reviews-v2/`

**파일 형식**: `YYYYMMDD_HHMMSS_[기능명].md`

**주요 기능**:
- 마크다운 문서 자동 생성
- HTML 뷰어 제공
- Python 서버로 즉시 확인

**서버 실행**:
```bash
cd reviews-v2 && python -m http.server 4000
# http://localhost:4000 에서 확인
```

**참조 파일**: `~/.claude/skills/code-changelog/SKILL.md`

---

## 4. workthrough-v2

**역할**: 작업 요약 + 다음 단계 제안

**호출 시점**: Phase 4 (작업 요약)

**저장 위치**: `[프로젝트]/workthrough-v2/`

**파일 형식**: `YYYY-MM-DD_HH_MM_[기능명].md`

**주요 기능**:
- 간결한 작업 요약
- 다음 단계 제안
- VitePress 문서화

**문서 내용**:
```markdown
# [작업 제목]

## 개요
2-3문장 요약

## 주요 변경사항
- 개발한 것: ...
- 수정한 것: ...
- 개선한 것: ...

## 결과
- ✅ 빌드 성공
- ✅ Codex 리뷰 통과

## 다음 단계
- [ ] 다음에 구현해야 할 기능
- [ ] 개선할 수 있는 부분
```

**VitePress 서버**:
```bash
cd workthrough-v2 && pnpm dev
# 문서 사이트 확인
```

**참조 파일**: `~/.claude/skills/workthrough-v2/SKILL.md`

---

## 스킬 간 데이터 흐름

```
┌─────────────────┐
│ 사용자 요청      │
│ "기능 만들어줘"  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────────────┐
│ prompt-enhancer │────▶│ 상세 요구사항 문서        │
└─────────────────┘     └────────────┬────────────┘
                                     │
                                     ▼
                        ┌─────────────────────────┐
                        │ codex-claude-loop       │
                        │                         │
                        │  Claude: 계획 수립       │
                        │     ↓                   │
                        │  Codex: 계획 검증        │
                        │     ↓ (피드백 반복)      │
                        │  Claude: 코드 구현       │
                        │     ↓                   │
                        │  Codex: 코드 리뷰        │
                        │     ↓ (수정 반복)        │
                        │  완료                   │
                        └────────────┬────────────┘
                                     │
                                     ▼
                        ┌─────────────────────────┐
                        │ code-changelog          │
                        │ - reviews-v2/ 저장       │
                        │ - 변경 이력 기록         │
                        └────────────┬────────────┘
                                     │
                                     ▼
                        ┌─────────────────────────┐
                        │ workthrough-v2          │
                        │ - workthrough-v2/ 저장   │
                        │ - 작업 요약              │
                        │ - 다음 단계 제안         │
                        └─────────────────────────┘
```

---

## 에러 복구 전략

### Codex 실패 시 Fallback

```
Phase 2 (codex-claude-loop) 실패
  ↓
선택지:
1. Codex 없이 Claude만으로 구현 (v1 방식)
2. 파이프라인 중단
```

### 스킬 미설치 시

```
prompt-enhancer 없음 → 자체 분석 로직 실행
codex-claude-loop 없음 → Claude만 구현 + bash 검증
code-changelog 없음 → 직접 마크다운 생성
workthrough-v2 없음 → Phase 4 생략
```

### 피드백 루프 무한 반복 방지

```
Codex 리뷰 3회 연속 이슈 발견 시
  ↓
선택지:
1. 현재 상태로 진행 (이슈 무시)
2. 사용자가 직접 확인 후 결정
3. 파이프라인 중단
```

---

## 성능 최적화 팁

1. **Codex 모델 선택**
   - 복잡한 리뷰: `gpt-4.1` (정확도 우선)
   - 단순 검증: `gpt-4.1-mini` (속도 우선)

2. **빠른 모드 활용**
   ```
   dev-pipeline-v2 --fast [기능]
   ```
   - Codex: gpt-4.1-mini
   - Reasoning: low

3. **Phase 생략 옵션**
   - 빠른 작업: `--skip-codex`
   - 임시 작업: `--skip-changelog`
   - 간단 작업: `--skip-workthrough`

4. **세션 재사용**
   - `codex exec resume --last`로 컨텍스트 유지
   - API 호출 비용 절감
