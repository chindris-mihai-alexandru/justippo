import re

with open("backend/tests/unit/test_rag_service.py", "r") as f:
    content = f.read()

# Add MagicMock and patch if they don't exist
if "from unittest.mock import" not in content:
    content = content.replace("import pytest", "import pytest\nfrom unittest.mock import AsyncMock, patch")
else:
    if "patch" not in content:
        content = content.replace("from unittest.mock import ", "from unittest.mock import patch, ")
    if "AsyncMock" not in content:
        content = content.replace("from unittest.mock import ", "from unittest.mock import AsyncMock, ")

# Define the new test method
new_test = """
    @pytest.mark.asyncio
    async def test_rag_service_search_generates_answer(self) -> None:
        svc = RAGService()

        mock_results = [{"id": "doc1", "text": "This is doc 1"}, {"id": "doc2", "text": "This is doc 2"}]
        mock_apertus_resp = AsyncMock()
        mock_apertus_resp.answer = "This is the generated answer."

        with (
            patch("app.services.rag_service.HindsightRAGService") as mock_rag_cls,
            patch("app.services.rag_service.apertus_enabled", return_value=True),
            patch("app.services.rag_service.apertus_generate", new_callable=AsyncMock) as mock_generate
        ):
            mock_rag_instance = mock_rag_cls.return_value
            mock_rag_instance.query = AsyncMock(return_value=mock_results)

            mock_generate.return_value = mock_apertus_resp

            res = await svc.search("my query", "en")

            assert res.answer == "This is the generated answer."
            assert len(res.sources) == 2
            assert res.sources[0]["title"] == "doc1"
            assert res.sources[0]["excerpt"] == "This is doc 1"
            assert res.query_language == "en"
            assert res.result_languages == ["en"]

            mock_rag_instance.query.assert_called_once_with(q="my query", top_k=5, lang="en")
            mock_generate.assert_called_once()
"""

# Replace test_search_raises_not_implemented
old_test_pattern = r'    @pytest\.mark\.asyncio\n    async def test_search_raises_not_implemented\(self\) -> None:\n        svc = RAGService\(\)\n        with pytest\.raises\(NotImplementedError, match="Sprint 1"\):\n            await svc\.search\("what is a residence permit\?"\)'
old_test_match = re.search(old_test_pattern, content)
if old_test_match:
    content = content[:old_test_match.start()] + new_test.lstrip() + content[old_test_match.end():]

with open("backend/tests/unit/test_rag_service.py", "w") as f:
    f.write(content)
print("done")
