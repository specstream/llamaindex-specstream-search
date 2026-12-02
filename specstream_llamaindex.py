"""SpecStream for LlamaIndex: a retriever over the live web, a reader that turns pages into Documents, and both
calls as agent tools.

    SpecStreamRetriever(num=10)        live web search results as NodeWithScore, $1 per 1,000 searches
    SpecStreamReader().load_data(urls) pages and PDFs as clean Markdown Documents, $0.80 per 1,000 pages
    specstream_tools()                 web_search and read_pages as FunctionTool for FunctionAgent
"""

from __future__ import annotations

from llama_index.core.readers.base import BaseReader
from llama_index.core.retrievers import BaseRetriever
from llama_index.core.schema import Document, NodeWithScore, QueryBundle, TextNode
from llama_index.core.tools import FunctionTool

from specstream_api import extract, search


class SpecStreamRetriever(BaseRetriever):
    """Retrieves from the live web: one node per result, its text the page lines that best match the query."""

    def __init__(self, num: int = 10, **kwargs):
        super().__init__(**kwargs)
        self.num = max(1, min(num, 10))

    def _retrieve(self, query_bundle: QueryBundle) -> list[NodeWithScore]:
        sources = search(query_bundle.query_str, num=self.num)["sources"]
        return [
            NodeWithScore(
                node=TextNode(text=s.get("snippet") or s.get("title") or "", id_=s["url"],
                              metadata={"url": s["url"], "title": s.get("title"), "published": s.get("published")}),
                score=1.0 / (rank + 1),
            )
            for rank, s in enumerate(sources) if s.get("url")
        ]


class SpecStreamReader(BaseReader):
    """Reads web pages and documents (PDF, Word, Excel) into Documents of clean Markdown, 20 per call."""

    def load_data(self, urls: list[str], max_chars: int = 50000) -> list[Document]:
        documents = []
        for start in range(0, len(urls), 20):
            for page in extract(urls[start:start + 20], max_chars=max_chars):
                if page.get("status") == "ok" and page.get("text"):
                    documents.append(Document(text=page["text"], id_=page["url"], metadata={
                        "url": page["url"], "title": page.get("title"), "published": page.get("published")}))
        return documents


def web_search(query: str, num: int = 10) -> dict:
    """Search the live web: up to `num` results, each with title, url, publish date and the best matching lines."""
    return search(query, num=max(1, min(num, 10)))


def read_pages(urls: list[str]) -> list[dict]:
    """Read the main text of 1 to 20 web pages or documents (PDF, Word, Excel) as Markdown, with title and date."""
    return extract(urls)


def specstream_tools() -> list[FunctionTool]:
    return [FunctionTool.from_defaults(fn=web_search), FunctionTool.from_defaults(fn=read_pages)]
