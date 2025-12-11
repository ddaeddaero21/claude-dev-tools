# Claude Dev Tools

Claude Code 개발 자동화 도구 모음

## 포함된 스킬

### dev-pipeline-v2
개발 자동화 파이프라인 V2 - 기존 스킬들을 연계하여 고품질 개발 워크플로우를 구현합니다.

#### 파이프라인 구조
```
Phase 0: 사전 진단 (Pre-flight Check)
    ↓
Phase 1: 요구사항 분석 (prompt-enhancer)
    ↓
Phase 2: 구현 루프 (codex-claude-loop + Multi-Agent)
    ↓
Phase 2.5: 사용자 확인 포인트 (Checkpoint)
    ↓
Phase 3: 변경 기록 (code-changelog)
    ↓
Phase 4: 작업 요약 + 지식 축적 (workthrough-v2)
    ↓
Phase 5: 롤백 안전망 (Git 연동)
```

## 설치

```bash
# 저장소 클론
git clone https://github.com/ddaeddaero21/claude-dev-tools.git

# Claude Code skills 폴더에 심볼릭 링크 또는 복사
# Windows:
mklink /D "%USERPROFILE%\.claude\skills\dev-pipeline-v2" "C:\path\to\claude-dev-tools\skills\dev-pipeline-v2"

# Mac/Linux:
ln -s /path/to/claude-dev-tools/skills/dev-pipeline-v2 ~/.claude/skills/dev-pipeline-v2
```

## 대시보드

통합 리포트 대시보드를 실행하려면:

```bash
cd ~/.claude/scripts
python report-server.py start
```

브라우저에서 http://localhost:5500 접속

## 라이선스

MIT
