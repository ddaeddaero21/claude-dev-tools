# dev-pipeline-v2

개발 자동화 파이프라인 V2 - 기존 스킬들을 연계하여 고품질 개발 워크플로우를 구현합니다.

## 버전

**v2.2.0** - Phase 0(사전진단), Phase 2.5(체크포인트), Phase 5(롤백안전망), Multi-Agent 리뷰, 테스트 통합, 지식 베이스, 실시간 대시보드 추가

## 특징

### 새로운 기능 (v2.2)
- **Phase 0: 사전 진단** - 테스트/빌드 상태, 의존성 건강 검진, 구현 난이도 예측
- **Phase 2 고도화** - Multi-Agent 리뷰 (Codex + Claude), 테스트 자동 실행 (린트/타입체크/단위테스트)
- **Phase 2.5: 체크포인트** - 파일 3개 이상 변경 시 중간 확인
- **Phase 4 고도화** - 지식 베이스 연동 (유사 작업 검색, 패턴 학습)
- **Phase 5: 롤백 안전망** - Git stash/브랜치, 체크포인트, 자동 롤백 제안
- **실시간 대시보드** - http://localhost:5500/pipeline/

### 기존 기능
- **스킬 오케스트레이션**: 4개 스킬 연계
  - prompt-enhancer (요구사항 분석)
  - codex-claude-loop (구현 + 검증 루프)
  - code-changelog (변경 기록)
  - workthrough-v2 (작업 요약 + 제안)
- **이중 AI 루프**: Claude 구현 + Codex 검증/리뷰
- **자동 피드백 루프**: 이슈 발견 → 수정 → 재검증
- **다음 단계 제안**: 작업 완료 후 개선점 자동 제안

## 요구사항

```bash
# Codex CLI 설치
npm install -g @openai/codex

# API 키 설정 (Windows)
set OPENAI_API_KEY=sk-your-api-key

# API 키 설정 (Mac/Linux)
export OPENAI_API_KEY=sk-your-api-key

# Git (롤백 안전망 기능용, 선택)
git --version
```

> ⚠️ **ChatGPT 계정 사용 시**: 기본 모델(`gpt-5-codex`)만 지원됩니다.

## 사용법

```
dev-pipeline-v2로 [기능] 만들어줘
```

### 옵션

```bash
# 빠른 모드 (Phase 0, 2.5, 5 생략)
dev-pipeline-v2 --fast [기능]

# Phase 생략
dev-pipeline-v2 --skip-preflight [기능]    # Phase 0 생략
dev-pipeline-v2 --skip-codex [기능]        # Codex 검증 생략
dev-pipeline-v2 --no-checkpoint [기능]     # Phase 2.5 생략
dev-pipeline-v2 --skip-changelog [기능]    # Phase 3 생략
dev-pipeline-v2 --skip-workthrough [기능]  # Phase 4 생략
dev-pipeline-v2 --no-safety-net [기능]     # Phase 5 생략

# 강제 활성화
dev-pipeline-v2 --checkpoint [기능]        # 체크포인트 강제 활성화
dev-pipeline-v2 --force-safety-net [기능]  # 롤백 안전망 강제 활성화

# 단계별 확인
dev-pipeline-v2 --step-by-step [기능]
```

## 파이프라인 흐름

```
Phase 0: 사전 진단 (Pre-flight Check) 🆕
    ├── 프로젝트 상태 스캔 (테스트/빌드)
    ├── 의존성 건강 검진 (취약점/버전충돌)
    └── 구현 난이도 예측
    ↓
Phase 1: 요구사항 분석 (🔗 prompt-enhancer)
    ↓
Phase 2: 구현 루프 (🔗 codex-claude-loop) - 고도화
    ┌─────────────────────────────────────────┐
    │  Plan (Claude) → Validate (Codex)       │
    │       ↓                                 │
    │  Implement (Claude) → Review (Multi-Agent) 🆕
    │       ↓                                 │
    │  + 테스트 자동 실행 (lint/typecheck/test) 🆕
    │       ↓                                 │
    │  Fix if needed → Re-validate (반복)     │
    └─────────────────────────────────────────┘
    ↓
Phase 2.5: 사용자 확인 포인트 (Checkpoint) 🆕
    └── 파일 3개 이상 변경 시 중간 확인
    ↓
Phase 3: 변경 기록 (🔗 code-changelog → ~/reviews-v2/)
    ↓
Phase 4: 작업 요약 + 지식 축적 (🔗 workthrough-v2) - 고도화
    ├── 작업 요약 (→ ~/workthrough-v2/)
    └── 지식 베이스 연동 (유사 작업 검색, 패턴 학습) 🆕
    ↓
Phase 5: 롤백 안전망 (Safety Net) 🆕
    ├── Git: stash/브랜치 + 체크포인트 커밋
    └── Non-Git: 파일 백업
```

## 대시보드

```bash
# 대시보드 서버 시작
cd ~/.claude/scripts
python report-server.py start

# 접속 URL
http://localhost:5500/           # 메인 대시보드
http://localhost:5500/pipeline/  # 파이프라인 실시간 진행률 🆕
http://localhost:5500/guardian/  # Guardian 대시보드
```

## 파일 구조

```
dev-pipeline-v2/
├── SKILL.md                           # 메인 스킬 파일
├── README.md                          # 이 파일
├── backup-v1.0/                       # v1.0 백업
│   ├── SKILL.md
│   ├── README.md
│   └── references/
└── references/
    ├── skill-integration-guide.md     # 스킬 연계 가이드
    └── codex-commands.md              # Codex 명령어 레퍼런스
```

## 산출물

| 산출물 | 위치 | 용도 |
|--------|------|------|
| 변경 이력 | `~/reviews-v2/YYYYMMDD_*.md` | 상세 변경 기록 |
| 작업 요약 | `~/workthrough-v2/YYYY-MM-DD_*.md` | 요약 + 다음 단계 |
| 지식 베이스 | `~/workthrough-v2/.knowledge/` | 패턴/통계 (JSON) |

## 버전 히스토리

| 버전 | 날짜 | 변경 내용 |
|------|------|----------|
| v2.2.0 | 2024-12-11 | Phase 0, 2.5, 5 추가, Multi-Agent 리뷰, 테스트 통합, 지식 베이스, 실시간 대시보드 |
| v2.1.1 | 2024-12-10 | Codex 모델 호환성 수정, 에러 처리 개선 |
| v2.1.0 | 2024-12-02 | 통합 저장 경로, HTML 뷰어 자동 생성 |
| v2.0.0 | 2024-12-01 | 초기 버전, 4단계 파이프라인 |

## 연계 스킬

- **prompt-enhancer**: 간단한 요청 → 상세 요구사항
- **codex-claude-loop**: 이중 AI 구현/검증 루프
- **code-changelog**: 변경 이력 문서화
- **workthrough-v2**: 작업 요약 + 개선 제안

## 라이선스

MIT
