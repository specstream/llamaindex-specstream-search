"""Live web RAG in four lines: the retriever finds the pages, the reader reads the best ones, LlamaIndex answers
from their text with the URLs it used.

    python query_engine.py "What changed in the EU AI Act guidance this year?"
"""

import os
import sys

from llama_index.core import SummaryIndex
from llama_index.llms.openai import OpenAI

from specstream_llamaindex import SpecStreamReader, SpecStreamRetriever


def ask(question: str, pages: int = 4) -> str:
    found = SpecStreamRetriever(num=10).retrieve(question)
    documents = SpecStreamReader().load_data([n.node.metadata["url"] for n in found[:pages]])
    llm = OpenAI(**({"model": os.environ["AGENT_MODEL"]} if os.environ.get("AGENT_MODEL") else {}))
    answer = SummaryIndex.from_documents(documents).as_query_engine(llm=llm).query(question)
    urls = "\n".join("  " + d.metadata["url"] for d in documents)
    return f"{answer}\n\nRead:\n{urls}"


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or "What changed in the EU AI Act guidance this year?"))
