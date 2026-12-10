import asyncio

from app.repositories.service_repository import get_monitored_services
from app.services.service_service import check_service


async def auto_monitoring():
    while True:
        list_active_services = get_monitored_services()
        coroutines = []
        for service in list_active_services:
            coroutines.append(check_service(service["id"]))
        results = await asyncio.gather(*coroutines, return_exceptions=True)
        for result in results:
            if isinstance(result, dict):
                print(result)
            elif isinstance(result, Exception):
                print(f"Monitoring error: {result}")
        await asyncio.sleep(30)
