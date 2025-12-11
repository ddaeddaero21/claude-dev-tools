# Codex 명령어 레퍼런스

## 기본 명령어

### 버전 확인
```bash
codex --version
```

### 기본 실행
```bash
codex exec "프롬프트 내용"
```

### stdin으로 프롬프트 전달
```bash
echo "프롬프트 내용" | codex exec
```

---

## 주요 옵션

### 모델 선택 (-m, --model)

> ⚠️ **중요**: ChatGPT 계정으로 Codex 사용 시, `gpt-4.1`, `gpt-4.1-mini`, `gpt-4.1-nano` 모델은 지원되지 않습니다.
> 기본 모델(`gpt-5-codex`)을 사용하세요.

```bash
# 기본 모델 (권장) - ChatGPT 계정 호환
codex exec "프롬프트"
# → 자동으로 gpt-5-codex 사용

# OpenAI API 키 직접 사용 시 (유료 API)
codex exec -m gpt-4.1 "프롬프트"        # 고품질
codex exec -m gpt-4.1-mini "프롬프트"   # 빠른 응답
codex exec -m gpt-4.1-nano "프롬프트"   # 가장 빠름
```

### 계정 유형별 지원 모델

| 계정 유형 | 지원 모델 | 비고 |
|-----------|-----------|------|
| ChatGPT 계정 | `gpt-5-codex` (기본) | -m 옵션 없이 사용 |
| OpenAI API 키 | `gpt-4.1`, `gpt-4.1-mini`, `gpt-4.1-nano` | 유료 API |

### Reasoning Effort 설정
```bash
# 낮음 (빠른 응답)
codex exec --config model_reasoning_effort="low" "프롬프트"

# 중간 (기본)
codex exec --config model_reasoning_effort="medium" "프롬프트"

# 높음 (복잡한 작업)
codex exec --config model_reasoning_effort="high" "프롬프트"
```

### Sandbox 모드
```bash
# 읽기 전용 (분석/리뷰용)
codex exec --sandbox read-only "프롬프트"

# 작업 공간 쓰기 (파일 수정 허용)
codex exec --sandbox workspace-write "프롬프트"

# 전체 접근 (네트워크 포함, 주의!)
codex exec --sandbox danger-full-access "프롬프트"
```

### 자동 모드
```bash
# 사용자 확인 없이 자동 실행
codex exec --full-auto "프롬프트"
```

### 디렉토리 변경
```bash
# 특정 디렉토리에서 실행
codex exec -C /path/to/project "프롬프트"
```

---

## 세션 관리

### 마지막 세션 이어가기
```bash
# 마지막 세션 재개
echo "추가 질문" | codex exec resume --last

# 중요: resume 시 모델, sandbox 등 옵션 지정 불가
# 원래 세션의 설정이 그대로 유지됨
```

---

## dev-pipeline-v2에서 사용하는 명령어

> ⚠️ ChatGPT 계정 사용 시 `-m` 옵션 없이 실행하세요.

### Phase 2: 계획 검증
```bash
# ChatGPT 계정 (권장)
echo "다음 구현 계획을 검토해주세요:

[요구사항 문서 내용]

확인 사항:
- 로직 오류 여부
- 누락된 엣지 케이스
- 아키텍처 문제
- 보안 취약점" | codex exec --sandbox read-only

# OpenAI API 키 사용 시
echo "..." | codex exec -m gpt-4.1 --sandbox read-only
```

### Phase 2-5: 코드 리뷰
```bash
# ChatGPT 계정 (권장)
echo "다음 코드 변경사항을 리뷰해주세요:

[변경된 코드 또는 diff]

확인 사항:
- 버그 가능성
- 성능 이슈
- 베스트 프랙티스 준수
- 보안 취약점" | codex exec --sandbox read-only

# OpenAI API 키 사용 시
echo "..." | codex exec -m gpt-4.1 --sandbox read-only
```

### 추가 질문 (세션 이어가기)
```bash
echo "방금 발견한 이슈에 대해 더 자세히 설명해주세요" | codex exec resume --last
```

---

## 에러 처리

### API 키 오류
```
Error: OPENAI_API_KEY not set
해결: set OPENAI_API_KEY=sk-... (Windows)
      export OPENAI_API_KEY=sk-... (Mac/Linux)
```

### 네트워크 오류
```
Error: Connection failed
해결: 인터넷 연결 확인, 프록시 설정 확인
```

### Rate Limit
```
Error: Rate limit exceeded
해결: 잠시 후 재시도, 또는 다른 모델 사용
```

---

## 비용 최적화

### ChatGPT 계정 사용 시
- 기본 모델(`gpt-5-codex`)만 사용 가능
- 별도 API 비용 없음 (ChatGPT 구독에 포함)

### OpenAI API 키 사용 시

| 모델 | 속도 | 품질 | 비용 | 용도 |
|------|------|------|------|------|
| gpt-4.1 | 느림 | 높음 | 높음 | 복잡한 리뷰, 중요 검증 |
| gpt-4.1-mini | 보통 | 보통 | 보통 | 일반적인 검증 |
| gpt-4.1-nano | 빠름 | 낮음 | 낮음 | 간단한 확인 |

**추천**:
- ChatGPT 계정: 기본 모델 사용 (옵션 없이 실행)
- OpenAI API: Phase 2/5 모두 `gpt-4.1` 권장 (품질 중요)

---

## 알려진 이슈

### ChatGPT 계정에서 모델 지정 시 에러
```
ERROR: unexpected status 400 Bad Request:
{"detail":"The 'gpt-4.1-mini' model is not supported when using Codex with a ChatGPT account."}
```

**해결**: `-m` 옵션 없이 기본 모델 사용
```bash
# 잘못된 사용
codex exec -m gpt-4.1-mini "프롬프트"

# 올바른 사용
codex exec "프롬프트"
```
