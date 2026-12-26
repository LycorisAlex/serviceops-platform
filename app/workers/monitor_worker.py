import asyncio
import logging

from app.config import settings
from app.services.service_service import check_service, get_monitored_services

logger = logging.getLogger(__name__)


async def auto_monitoring():
    while True:
        logger.debug("Starting monitoring cycle")
        list_active_services = await get_monitored_services()
        logger.debug("Found %d monitored services", len(list_active_services))
        coroutines = []
        for service in list_active_services:
            coroutines.append(check_service(service.id))
        results = await asyncio.gather(*coroutines, return_exceptions=True)
        for result in results:
            if isinstance(result, dict):
                if result["is_up"]:
                    logger.info(
                        "Service %d is up: status=%s, response_time=%.2f ms",
                        result["service_id"],
                        result["status_code"],
                        result["response_time_ms"],
                    )
                else:
                    logger.warning(
                        "Service %d is down: status=%s, response_time=%.2f ms, error=%s",
                        result["service_id"],
                        result["status_code"],
                        result["response_time_ms"],
                        result["error"],
                    )
            elif isinstance(result, Exception):
                logger.error("Monitoring check failed", exc_info=result)
        await asyncio.sleep(settings.monitoring_interval)
