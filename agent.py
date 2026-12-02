"""A LlamaIndex FunctionAgent that decides when to search the live web and which pages to read.

    python agent.py "Which US states passed AI hiring laws in 2026?"
"""

import asyncio
import os
import sys

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI

from specstream_llamaindex import specstream_tools

agent = FunctionAgent(
    tools=specstream_tools(),
    llm=OpenAI(**({"model": os.environ["AGENT_MODEL"]} if os.environ.get("AGENT_MODEL") else {})),
    system_prompt="Answer from the live web: search, read the two or three best pages, quote them and end with their URLs.",
)


async def main(question: str) -> None:
    print(await agent.run(question))


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Which US states passed AI hiring laws in 2026?"))
