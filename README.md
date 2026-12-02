# LlamaIndex live web retrieval and clean Markdown extraction

A LlamaIndex retriever over the live web, a reader that turns any page or PDF into a clean Markdown `Document`, and both calls as `FunctionAgent` tools, on [SpecStream](https://specstream.ai/integrations/llamaindex?src=gh-llamaindex), the live web data engine. Search costs $1 per 1,000 calls on the fast tier (937 ms median over 6,548 live calls in the 7 days to December 1, 2026), and page reading $0.80 per 1,000 pages. A page with no text is not charged.

| File | What it is |
|---|---|
| `specstream_llamaindex.py` | `SpecStreamRetriever`, `SpecStreamReader` and `specstream_tools()` |
| `query_engine.py` | Live web RAG: retrieve, read the best pages, answer from their text with the URLs used |
| `agent.py` | A `FunctionAgent` that decides when to search and which pages to read |
| `specstream_api.py` | The two calls underneath, `search()` and `extract()`, standard library only |

## Run it

Get a key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace). A new account gets $2 of credit with no card: 2,000 fast searches or 2,500 pages read.

```bash
git clone https://github.com/specstream/llamaindex-specstream-search
cd llamaindex-specstream-search
python specstream_api.py check          # live, no key, no cost

pip install -r requirements.txt
export SPECSTREAM_API_KEY=your_key OPENAI_API_KEY=your_openai_key
python query_engine.py "What changed in the EU AI Act guidance this year?"
python agent.py "Which US states passed AI hiring laws in 2026?"
```

`AGENT_MODEL` picks the OpenAI model; without it LlamaIndex uses its default. Any other LlamaIndex LLM works in its place.

## In your own pipeline

```python
from llama_index.core import SummaryIndex
from specstream_llamaindex import SpecStreamReader, SpecStreamRetriever

nodes = SpecStreamRetriever(num=10).retrieve("EU battery regulation due diligence deadline")
for n in nodes:
    print(n.score, n.node.metadata["url"], n.node.text[:80])

docs = SpecStreamReader().load_data([n.node.metadata["url"] for n in nodes[:5]])
answer = SummaryIndex.from_documents(docs).as_query_engine().query("When is the due diligence deadline?")
```

`SpecStreamRetriever` returns one `NodeWithScore` per result: its text is the page lines that best match the query, its metadata the `url`, `title` and `published` date, ranked first to last. `SpecStreamReader` keeps the pages that read `ok` and drops menus, footers and ads; PDFs, Word and Excel files come back as text, 20 pages per call.

## What the tools return

`web_search` returns each result's `title`, `url`, `published` date and a `snippet` of the page lines that best match the question. `read_pages` returns each page's main text as Markdown, without menus, footers or ads, with `title`, `published` and a `status`: `ok`, `blocked`, `not_found`, `empty`, `unsupported` or `invalid_url`. PDFs, Word and Excel files come back as text. When a live page is slow or refuses, the text comes from SpecStream's own dated copy, marked `read_from: archive`.

`python specstream_api.py check` runs live with no key and costs nothing: it reaches the API, counts the 70 drop-in APIs that answer there and searches the ready data lists. With `SPECSTREAM_API_KEY` set it also runs one fast search.

## Prices

| | Price |
|---|---|
| Fast web search | $1 per 1,000 searches |
| Web search, full engine | $5 per 1,000 searches |
| Extract API | $0.80 per 1,000 pages |
| Deep Search | 5¢, 15¢ or $1 a row; duplicates and rows a page contradicts are free |
| Free credit on sign-up | $2, which is 2,000 fast searches, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month across every list and $49 of API credit |

## More

* SpecStream for agent builders: [specstream.ai/for/agent-builders](https://specstream.ai/for/agent-builders)
* MCP server setup for every client: [specstream.ai/docs/mcp](https://specstream.ai/docs/mcp)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* More starters: [github.com/specstream](https://github.com/specstream)

## License

MIT
