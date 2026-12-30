import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


ALLOWED_TOOLS = {
    "explain_topic",
    "create_study_plan",
    "generate_revision_checklist",
}
SERVER_PATH = Path(__file__).with_name("server.py")


def choose_tool(user_request: str) -> tuple[str, dict[str, object]] | None:
    request = user_request.strip()
    lowered = request.lower()
    if "checklist" in lowered or "revise" in lowered or "revision" in lowered:
        topic = request.rsplit(" for ", 1)[-1].strip()
        return "generate_revision_checklist", {"topic": topic}
    if "plan" in lowered or "schedule" in lowered:
        topic = request.rsplit(" for ", 1)[-1].strip()
        return "create_study_plan", {"topic": topic, "days": 5}
    if "explain" in lowered or "what is" in lowered:
        topic = request.rsplit(" of ", 1)[-1].strip()
        return "explain_topic", {"topic": topic}
    return None


def print_result(result: object) -> None:
    print(json.dumps(result.model_dump(mode="json", exclude_none=True), indent=2))


async def main() -> None:
    server = StdioServerParameters(
        command=sys.executable,
        args=["-u", str(SERVER_PATH)],
    )
    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            available_tools = await session.list_tools()
            server_tools = {tool.name for tool in available_tools.tools}
            print("Listed tools:", ", ".join(sorted(server_tools)))

            for name, arguments in [
                ("explain_topic", {"topic": "photosynthesis"}),
                ("create_study_plan", {"topic": "fractions", "days": 21}),
            ]:
                if name not in ALLOWED_TOOLS or name not in server_tools:
                    raise ValueError(f"Tool is not allowed or not advertised: {name}")
                print(f"\nDirect call: {name}")
                print_result(await session.call_tool(name, arguments))

            user_request = "Create a revision checklist for cellular respiration"
            selection = choose_tool(user_request)
            print(f"\nAgent-style request: {user_request}")
            if selection is None:
                print("No allowed tool selected.")
                return
            name, arguments = selection
            if name not in ALLOWED_TOOLS or name not in server_tools:
                raise ValueError(f"Tool is not allowed or not advertised: {name}")
            print(f"Validated tool: {name}; arguments: {arguments}")
            print_result(await session.call_tool(name, arguments))


if __name__ == "__main__":
    asyncio.run(main())
