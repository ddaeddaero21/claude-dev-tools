# dev-pipeline-v2

개발 자동화 파이프라인 V2 - 기존 스킬들을 연계하여 고품질 개발 워크플로우를 구현합니다.

## 버전

**v2.1.1** - Codex 모델 호환성 수정, 에러 처리 개선

## 특징

- **스킬 오케스트레이션**: 4개 스킬 연계
  - prompt-enhancer (요구사항 분석)
  - codex-claude-loop (구현 + 검증 루프)
  - code-changelog (변경 기록)
  - workthrough-v2 (작업 요약 + 제안)
- **이중 AI 루프**: Claude 구현 + Codex 검증/리뷰
- **자동 피드백 루프**: 이슈 발견 → 수정 → 재검증
- **다음 단계 제안**: 작업 완료 후 개선점 자동 제안
- **별도 저장소**: `reviews-v2/`, `workthrough-v2/`

## 요구사항

```bash
# Codex CLI 설치
npm install -g @openai/codex

# API 키 설정 (Windows)
set OPENAI_API_KEY=sk-your-api-key

# API 키 설정 (Mac/Linux)
export OPENAI_API_KEY=sk-your-api-key
```

> ⚠️ **ChatGPT 계정 사용 시**: 기본 모델(`gpt-5-codex`)만 지원됩니다.
> `gpt-4.1`, `gpt-4.1-mini` 등은 OpenAI API 키(유료) 필요.

## 사용법

```
dev-pipeline-v2로 [기능] 만들어줘
```

### 옵션

```bash
# 빠른 모드 (간소화된 리뷰)
dev-pipeline-v2 --fast [기능]

# Codex 검증 생략
dev-pipeline-v2 --skip-codex [기능]

# 변경 기록 생략
dev-pipeline-v2 --skip-changelog [기능]

# 작업 요약 생략
dev-pipeline-v2 --skip-workthrough [기능]

# 단계별 확인
dev-pipeline-v2 --step-by-step [기능]
```

## 파이프라인 흐름

```
Phase 1: 요구사항 분석 (🔗 prompt-enhancer)
    ↓
Phase 2: 구현 루프 (🔗 codex-claude-loop)
    ┌─────────────────────────────────────────┐
    │  Plan (Claude) → Validate (Codex)       │
    │       ↓                                 │
    │  Implement (Claude) → Review (Codex)    │
    │       ↓                                 │
    │  Fix if needed → Re-validate (반복)     │
    └─────────────────────────────────────────┘
    ↓
Phase 3: 변경 기록 (🔗 code-changelog → reviews-v2/)
    ↓
Phase 4: 작업 요약 (🔗 workthrough-v2 → workthrough-v2/)
```

## 파일 구조

```
dev-pipeline-v2/
├── SKILL.md                           # 메인 스킬 파일
├── README.md                          # 이 파일
└── references/
    ├── skill-integration-guide.md     # 스킬 연계 가이드
    └── codex-commands.md              # Codex 명령어 레퍼런스
```

## 산출물

| 산출물 | 위치 | 용도 |
|--------|------|------|
| 변경 이력 | `reviews-v2/YYYYMMDD_HHMMSS_*.md` | 상세 변경 기록 |
| 작업 요약 | `workthrough-v2/YYYY-MM-DD_*.md` | 요약 + 다음 단계 |

## vs dev-pipeline (v1)

| 항목 | v1 | v2 |
|------|----|----|
| 구조 | 단일 파일 | 스킬 연계 |
| 계획 검증 | ❌ | ✅ Codex |
| 코드 리뷰 | bash | Codex AI |
| 피드백 루프 | ❌ | ✅ 자동 |
| 작업 요약 | ❌ | ✅ workthrough-v2 |
| 다음 단계 제안 | ❌ | ✅ 자동 |
| 저장 위치 | reviews/ | reviews-v2/, workthrough-v2/ |
| 의존성 | 없음 | Codex CLI |

## 연계 스킬

- **prompt-enhancer**: 간단한 요청 → 상세 요구사항
- **codex-claude-loop**: 이중 AI 구현/검증 루프
- **code-changelog**: 변경 이력 문서화
- **workthrough-v2**: 작업 요약 + 개선 제안

## 라이선스

MIT
