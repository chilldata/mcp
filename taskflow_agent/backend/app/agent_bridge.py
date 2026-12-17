"""프로젝트 루트의 agent/agent.py 와 백엔드를 잇는 연동 계층.

이 모듈은 Agent 를 구현하지 않는다. 개발자가 작성할
``agent/agent.py`` 의 ``async def run_agent(message: str) -> str`` 를
찾아서 돌려주기만 한다. 모듈은 요청마다 다시 찾으므로, 백엔드 실행 중에
agent/agent.py 를 처음 만들어도 다음 요청부터 연동된다.
"""

import importlib
import inspect
import sys
from collections.abc import Awaitable, Callable

from .config import ROOT_DIR

AGENT_MODULE = "agent.agent"
AGENT_FUNCTION = "run_agent"

RunAgent = Callable[[str], Awaitable[str]]


class AgentNotConnectedError(Exception):
    """agent/agent.py 또는 run_agent 가 아직 없을 때 (HTTP 503)."""


class AgentInterfaceError(Exception):
    """run_agent 가 있지만 약속한 형태(async 함수)가 아닐 때 (HTTP 500)."""


def load_run_agent() -> RunAgent:
    root = str(ROOT_DIR)
    if root not in sys.path:
        sys.path.insert(0, root)
    # 백엔드 실행 중에 새로 만든 파일도 찾을 수 있도록 탐색 캐시를 비운다.
    importlib.invalidate_caches()

    try:
        module = importlib.import_module(AGENT_MODULE)
    except ModuleNotFoundError as exc:
        # agent 패키지나 agent.py 자체가 없을 때만 '미연동'으로 본다.
        # agent.py 가 import 하는 다른 라이브러리가 없으면 그대로 올려 보낸다.
        if exc.name in ("agent", AGENT_MODULE):
            raise AgentNotConnectedError(
                "AI Agent가 아직 연동되지 않았습니다. "
                "agent/agent.py에 run_agent(message) 함수를 구현해 주세요."
            ) from exc
        raise

    run_agent = getattr(module, AGENT_FUNCTION, None)
    if run_agent is None:
        raise AgentNotConnectedError(
            "AI Agent가 아직 연동되지 않았습니다. "
            "agent/agent.py에 run_agent(message) 함수가 없습니다."
        )
    if not inspect.iscoroutinefunction(run_agent):
        raise AgentInterfaceError(
            "agent/agent.py의 run_agent는 async def로 정의된 비동기 함수여야 합니다."
        )
    return run_agent
