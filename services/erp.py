
import logging
import os
import time

import requests

log = logging.getLogger("academy.erp")

BASE_URL = os.environ.get(
    "ERP_BASE_URL", "http://127.0.0.1:8000"
)
CLIENT_ID = os.environ.get("ERP_CLIENT_ID", "demo-id")


class ErpError(Exception):
    pass


class OrderNotFound(ErpError):
    pass


def get_order(
    order_id: str,
    max_attempts: int = 3,
    timeout: float = 2.0,
) -> dict:
    delay = 0.25

    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(
                f"{BASE_URL}/orders/{order_id}",
                headers={"X-ERP-Client-ID": CLIENT_ID},
                timeout=timeout,
            )

            if response.status_code == 404:
                raise OrderNotFound(order_id)

            if response.status_code in (401, 403):
                raise ErpError(
                    "The ERP rejected our credentials."
                )

            if response.status_code >= 500:
                log.error(
                    "ERP_SERVER_ERROR status=%s response=%s",
                    response.status_code,
                    response.text[:300],
                )
                raise requests.HTTPError(
                    f"status {response.status_code}"
                )

            response.raise_for_status()
            return response.json()

        except (
            requests.ConnectionError,
            requests.Timeout,
            requests.HTTPError,
        ) as error:
            log.warning(
                "erp_retry attempt=%s/%s reason=%s",
                attempt,
                max_attempts,
                type(error).__name__,
            )

            if attempt == max_attempts:
                raise ErpError(
                    "The ERP is not responding. "
                    "Please try again later."
                ) from error

            time.sleep(delay)
            delay *= 2

    raise ErpError("Unexpected ERP failure.")
