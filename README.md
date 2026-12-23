# FastAPI Sentiment API

Hugging Face 감정 분석 모델을 FastAPI로 서빙합니다.
같은 모델을 동기 추론과 Celery 비동기 작업으로 제공하고, 결과는 PostgreSQL에 저장하고 Redis에 캐시합니다.

`FastAPI` `Hugging Face Transformers` `Celery` `Redis` `PostgreSQL` `SQLAlchemy`

| 요청 (RTX 3060) | 시간 |
|---|---:|
| 비동기 접수 `POST /new/` | 0.02초 |
| 같은 문장 재분석 (캐시) | 0.02초 |
| 동기 추론 `POST /predict/` | 0.005초 |
| 모델 첫 로딩: Worker / API | 약 6초 / 1.4초 |

## 구조

```mermaid
flowchart LR
    B["브라우저"] -->|"/predict/"| F["FastAPI"]
    B -->|"/new/"| F
    F -->|"저장 · 조회"| P[("PostgreSQL")]
    F -->|"작업 등록"| R[("Redis")]
    R --> W["Celery Worker"]
    W -->|"결과 저장"| P
```

| 경로 | 하는 일 |
|---|---|
| `/predict/` | 문장을 바로 분석해 보여 줍니다 |
| `/new/` | 문장을 저장하고 분석은 Worker에 맡깁니다 |
| `/items/` | 저장한 문장의 목록 · 상세 · 수정 · 삭제 |

## 실행

Python 3.12, Docker가 필요합니다. 모델(약 520MB)은 처음 실행할 때 받습니다.

```bash
git clone https://github.com/wlgptjd333/fastapi-sentiment-api.git
cd fastapi-sentiment-api
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env     # DB · Redis 주소와 계정 채우기
docker compose up -d     # Redis 6380 · PostgreSQL 5433
```

Worker와 API는 터미널을 나눠 실행합니다.

```bash
celery -A sentiment.celery_app:celery_app worker --loglevel=info --pool=solo
```

```bash
python -m uvicorn main:app --reload
```

http://127.0.0.1:8000/predict/ 에서 바로 써 볼 수 있습니다. `.env`에 빠진 값이 있으면 실행할 때 알려 줍니다.

## 테스트

DB에 쓰고 지우는 테스트라 임시 SQLite로 돌립니다.

```bash
DATABASE_URL=sqlite:////tmp/test_sentiment.db python -m pytest -q
```

## 단계별 태그

동기 추론에서 시작해 한 단계씩 쌓았습니다. 태그로 각 시점의 코드를 볼 수 있습니다.

| 태그 | 더한 것 |
|---|---|
| `step-02` | 동기 추론 |
| `step-04` | SQLite 저장, 목록 · 수정 · 삭제 |
| `step-06` | Redis · Celery 비동기 처리, 결과 캐시 |
| `step-06-pg` | PostgreSQL 전환 |

외부 예제의 단계 구성을 바탕으로 만들었습니다.
