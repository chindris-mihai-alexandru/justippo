import asyncio
from app.services.translation_service import TranslationService
from app.core.config import settings

async def main():
    svc = TranslationService()
    try:
        res = await svc.translate_text("Hello world", "en", "de")
        print("SUCCESS:", res)
    except Exception as e:
        print("ERROR:", str(e))

asyncio.run(main())
