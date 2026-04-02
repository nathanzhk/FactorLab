"""Interactive terminal chat with the strategy builder agent."""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "app"))

from app.core.constants import SSEEventType
from services.agent.graph import create_session, get_session, stream_agent_response


async def main() -> None:
    session_id = create_session()
    print("Strategy Builder Agent")
    print("Build buy & sell decision trees through conversation.")
    print("Commands: /state  /quit")
    print("-" * 50)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not user_input:
            continue

        if user_input == "/quit":
            print("Bye!")
            break

        if user_input == "/state":
            sess = get_session(session_id)
            print(json.dumps(sess, indent=2, default=str))
            continue

        print("\nAgent: ", end="", flush=True)
        async for event in stream_agent_response(session_id, user_input):
            etype = event["type"]
            content = event["content"]

            if etype == SSEEventType.MESSAGE:
                print(content, end="", flush=True)
            elif etype == SSEEventType.THINKING:
                print(f"\n  [{content}]", flush=True)
            elif etype == SSEEventType.STRATEGY_UPDATE:
                data = json.loads(content)
                print(f"\n  [Strategy update | active: {data.get('active_side', '?').upper()}]", flush=True)
        print()


if __name__ == "__main__":
    asyncio.run(main())
