with open("backend/tests/unit/test_rag_service.py", "r") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if line.startswith("@pytest.mark.asyncio") and "async def test_rag_service_search_generates_answer" in lines[i+1]:
        lines[i] = "    " + line

with open("backend/tests/unit/test_rag_service.py", "w") as f:
    f.writelines(lines)
