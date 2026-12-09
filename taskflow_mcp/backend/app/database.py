from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import DATABASE_URL

pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=5,
    timeout=5,  # 연결을 얻지 못하면 5초 후 503 응답
    open=False,
    # DB 재시작 등으로 끊어진 연결을 꺼내기 전에 검사하고 교체한다.
    check=ConnectionPool.check_connection,
    kwargs={"row_factory": dict_row},
)
