# FastAPI Sentiment

> 보관한 저장소. 이후 작업은 [vision-ai-lab](https://github.com/wlgptjd333/vision-ai-lab/tree/main/subject09_machinevision/fastapi_sentiment)에서 이어진다.

Hugging Face 감정분석 API. 동기 추론에서 시작해 저장, 비동기 처리, PostgreSQL 전환까지 구조가 바뀌는 과정을 태그로 남겼다.

```mermaid
flowchart LR
    A["POST /new/"] --> B["FastAPI"]
    B -->|"작업 등록"| C[("Redis")]
    C --> D["Celery Worker<br/>감정분석 모델"]
    D --> E[("PostgreSQL")]
    D -->|"결과 캐시"| C
    B -->|"목록 · 상세"| E
```

분석은 Worker가 맡으므로 접수 응답은 모델을 기다리지 않는다.

| 태그 | 내용 |
|---|---|
| `step-02` | `/predict/` 입력 → 모델 추론 → 화면 |
| `step-04` | `/new/`, `/items/` SQLite 저장, 목록 · 상세 · 수정 · 삭제 |
| `step-06` | Redis · Celery로 `/new/` 분석을 Worker에서 처리, 결과 캐시 |
| `step-06-pg` | 저장소를 SQLite → Docker PostgreSQL(5433)로 전환 |

## 측정 결과 (RTX 3060)

| 항목 | 시간 |
|---|---:|
| `POST /new/` 응답 | 0.02초 |
| 첫 분석 완료 (Worker 모델 로딩) | 약 6초 |
| 같은 문장 재분석 (캐시) | 0.02초 |
| `POST /predict/` 첫 요청 / 다음 요청 | 1.4초 / 0.005초 |

## 실행

Docker Desktop을 켠 뒤 `.env`를 만든다. DB · Redis 주소와 계정은 여기서 읽는다 (Git 제외).

```bash
cp .env.example .env   # 값 채우기
```

터미널 3개에서 각각 실행한다. `.env`를 바꾸면 FastAPI와 Worker를 둘 다 다시 켠다.

```bash
docker compose up -d   # Redis(6380) + PostgreSQL(5433)
```

```bash
source .venv/bin/activate && celery -A sentiment.celery_app:celery_app worker --loglevel=info --pool=solo
```

```bash
source .venv/bin/activate && python -m uvicorn main:app --reload
```

- 동기: http://127.0.0.1:8000/predict/
- 비동기: http://127.0.0.1:8000/new/
- 목록: http://127.0.0.1:8000/items/

## 테스트

```bash
python -m pytest -q
```

테스트는 글을 쓰고 지운다. `.env`에 실제 DB 주소가 있어도 `tests/conftest.py`가 늘 임시 SQLite로 바꾸므로, 저장된 글은 건드리지 않는다. 모델과 Redis도 가짜로 바꿔 Docker 없이 돈다.

## DB 확인

- 터미널: `docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM text_items"'`
- DBeaver: PostgreSQL, Host `127.0.0.1`, Port `5433`, 계정은 `.env` 값

## 새 PC에서 시작할 때

clone만으로는 실행되지 않는다. 아래는 Git에 없다.

| 없는 것 | 해결 |
|---|---|
| `.env` | `cp .env.example .env` 후 값 채우기 |
| `.venv` | `uv venv --python 3.12 && source .venv/bin/activate && uv pip install -r requirements.txt` |
| PostgreSQL 데이터 | 빈 DB로 시작. FastAPI를 켜면 `text_items` 테이블 생성 |
| Hugging Face 모델 | 첫 실행 때 자동 다운로드 (약 520MB) |

`.env` 항목이 빠져 있으면 실행할 때 어떤 값이 없는지 알려 준다.
