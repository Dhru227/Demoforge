import uuid
from typing import Any, Dict, Optional

import requests
from requests import Response
from requests.exceptions import RequestException, Timeout

class QuickPayFetchClient:
    def __init__(
        self,
        base_url: str = "https://api.quickpay.com/v1",
        biller_id: str = "ELEC123",
        agent_id: str = "AG999",
        timeout_seconds: int = 15,
        api_key: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.biller_id = biller_id
        self.agent_id = agent_id
        self.timeout_seconds = timeout_seconds
        self.api_key = api_key

    def _build_headers(self, correlation_id: Optional[str] = None) -> Dict[str, str]:
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Correlation-ID": correlation_id or str(uuid.uuid4()),
            "X-Agent-ID": self.agent_id,
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    @staticmethod
    def _parse_error(response: Response) -> str:
        try:
            body = response.json()
        except ValueError:
            return response.text.strip() or "Unknown error"

        # Handle typical BBPS-like error envelopes when present.
        code = (
            body.get("errorCode")
            or body.get("code")
            or body.get("statusCode")
            or "UNKNOWN"
        )
        message = body.get("errorMessage") or body.get("message") or "Unknown error"
        return f"{code}: {message}"

    def fetch_bill(
        self,
        customer_account_id: str,
        mobile_number: Optional[str] = None,
        email: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/billfetch"

        payload: Dict[str, Any] = {
            "billerId": self.biller_id,
            "agentId": self.agent_id,
            "customerParams": [
                {
                    "name": "Account Number",
                    "value": customer_account_id
                }
            ]
        }
        if mobile_number:
            payload["customerMobile"] = mobile_number
        if email:
            payload["customerEmail"] = email

        headers = self._build_headers(correlation_id=correlation_id)

        try:
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()

            body = response.json()
            # Some integrations return 200 with an application-level failure.
            if str(body.get("status", "")).upper() in {"FAILURE", "FAILED", "ERROR"}:
                raise ValueError(
                    f"Application-level error during bill fetch: {self._parse_error(response)}"
                )
            return body

        except Timeout as exc:
            raise TimeoutError(
                f"Bill fetch timed out after {self.timeout_seconds}s for account '{customer_account_id}'."
            ) from exc
        except RequestException as exc:
            resp = getattr(exc, "response", None)
            if resp is not None:
                raise RuntimeError(
                    f"HTTP {resp.status_code} while fetching bill: {self._parse_error(resp)}"
                ) from exc
            raise RuntimeError(f"Network error while fetching bill: {exc}") from exc
        except ValueError:
            # Preserve explicit application-level validation errors as-is.
            raise

# Manual test
if __name__ == "__main__":
    client = QuickPayFetchClient()
    try:
        result = client.fetch_bill(
            customer_account_id="1234567890",
            mobile_number="9876543210",
            correlation_id="demo-correlation-id-001",
        )
        print("Bill fetched successfully")
        print(result)
    except Exception as exc:
        print(f"Bill fetch failed: {exc}")
