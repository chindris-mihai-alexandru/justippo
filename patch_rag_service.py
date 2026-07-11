import re

with open("backend/app/services/rag_service.py", "r") as f:
    content = f.read()

# Add imports for apertus if they don't exist
import_statement = "from app.integrations.llm.apertus_adapter import generate_answer as apertus_generate, is_enabled as apertus_enabled\n"
if "from app.integrations.llm.apertus_adapter" not in content:
    content = content.replace("from app.integrations.langfuse import observe_generation\n", f"from app.integrations.langfuse import observe_generation\n{import_statement}")

search_method = """    async def search(self, query: str, language: str = "en") -> SearchResult:
        \"\"\"
        Execute a multilingual RAG search.

        Args:
            query: Natural-language query in any supported EU language
            language: ISO 639-1 code of the query language

        Returns:
            SearchResult with grounded answer and source citations
        \"\"\"
        rag = HindsightRAGService()
        results = await rag.query(q=query, top_k=5, lang=language)

        answer = ""
        if apertus_enabled() and results:
            prompt = build_rag_prompt(query, results)
            apertus_resp = await apertus_generate(prompt)
            if apertus_resp:
                answer = apertus_resp.answer

        sources = [
            {
                "title": r.get("id", ""),
                "url": "",
                "excerpt": r.get("text", ""),
                "language": language,
            }
            for r in results
        ]

        return SearchResult(
            answer=answer,
            sources=sources,
            query_language=language,
            result_languages=[language] if results else []
        )"""

# replace the old search method
# old:
#    async def search(self, query: str, language: str = "en") -> SearchResult:
#    ...
#        raise NotImplementedError("Sprint 1 — RAG search pipeline")

old_search = re.search(r'    async def search\(self, query: str, language: str = "en"\) -> SearchResult:.*?raise NotImplementedError\("Sprint 1 — RAG search pipeline"\)', content, re.DOTALL)
if old_search:
    content = content[:old_search.start()] + search_method + content[old_search.end():]

with open("backend/app/services/rag_service.py", "w") as f:
    f.write(content)
print("done")
