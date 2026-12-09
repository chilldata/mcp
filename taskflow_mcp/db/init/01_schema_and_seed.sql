-- 컨테이너 최초 생성 시(볼륨이 비어 있을 때) 한 번만 실행됩니다.
CREATE TABLE IF NOT EXISTS tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL CHECK (char_length(btrim(title)) > 0),
    completed   BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

INSERT INTO tasks (title, completed, created_at) VALUES
    ('프로젝트 README 읽어보기',        TRUE,  NOW() - INTERVAL '4 days'),
    ('PostgreSQL 컨테이너 실행 확인',   TRUE,  NOW() - INTERVAL '3 days'),
    ('Swagger UI에서 API 테스트하기',   FALSE, NOW() - INTERVAL '2 days'),
    ('장보기 목록 정리하기',            FALSE, NOW() - INTERVAL '1 day'),
    ('주간 회고 작성하기',              FALSE, NOW());
