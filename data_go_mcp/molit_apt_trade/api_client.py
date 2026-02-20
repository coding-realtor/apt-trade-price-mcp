import os
from typing import Optional, Dict, Any, List
import httpx
import xmltodict

from .models import AptTradeItem, AptTradeResponse, AptListItem, AptListResponse, XML_FIELD_MAP


class MolitAptTradeAPIClient:

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key is required. Set API_KEY environment variable or pass api_key parameter."
            )

        self.base_url = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev"
        self.client = httpx.AsyncClient(timeout=30.0)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    def _parse_xml_response(self, xml_text: str) -> Dict[str, Any]:
        try:
            parsed = xmltodict.parse(xml_text)
        except Exception as e:
            raise ValueError(f"XML 파싱 실패. 서버가 비정상 응답을 반환했을 수 있습니다: {e}")

        response = parsed.get("response")
        if not response:
            raise ValueError("유효하지 않은 API 응답: <response> 태그가 없습니다.")

        header = response.get("header", {})
        result_code = header.get("resultCode", "")
        result_msg = header.get("resultMsg", "")

        if result_code not in ["00", "000"]:
             raise ValueError(f"API 오류 (코드: {result_code}): {result_msg}")

        return response

    def _extract_items(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        body = response.get("body", {})
        items_wrapper = body.get("items")

        if not items_wrapper:
            return []

        items = items_wrapper.get("item")

        if items is None:
            return []

        if isinstance(items, dict):
            items = [items]

        return items

    def _map_item(self, raw_item: Dict[str, Any]) -> AptTradeItem:
        mapped = {}
        for xml_key, py_key in XML_FIELD_MAP.items():
            value = raw_item.get(xml_key)
            if value is not None:
                mapped[py_key] = str(value).strip()
        return AptTradeItem(**mapped)

    async def _request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"

        request_params = {
            "serviceKey": self.api_key,
            **(params or {})
        }

        try:
            response = await self.client.get(url, params=request_params)
            response.raise_for_status()

            content_type = response.headers.get("content-type", "")
            if "text/html" in content_type:
                raise ValueError(
                    "서버가 HTML 응답을 반환했습니다. "
                    "API 키가 올바르지 않거나 서비스가 일시적으로 중단된 상태일 수 있습니다."
                )

            return self._parse_xml_response(response.text)

        except httpx.HTTPStatusError as e:
            raise httpx.HTTPStatusError(
                f"HTTP 오류 발생: {e.response.status_code}",
                request=e.request,
                response=e.response
            )

    async def get_apt_trade_data(
        self,
        lawd_cd: str,
        deal_ymd: str,
        page_no: int = 1,
        num_of_rows: int = 10
    ) -> AptTradeResponse:
        params = {
            "LAWD_CD": lawd_cd,
            "DEAL_YMD": deal_ymd,
            "pageNo": str(page_no),
            "numOfRows": str(num_of_rows),
        }

        response = await self._request("getRTMSDataSvcAptTradeDev", params)

        raw_items = self._extract_items(response)
        items = [self._map_item(item) for item in raw_items]

        body = response.get("body", {})
        total_count = int(body.get("totalCount", 0))
        current_page = int(body.get("pageNo", page_no))
        rows = int(body.get("numOfRows", num_of_rows))

        return AptTradeResponse(
            total_count=total_count,
            page_no=current_page,
            num_of_rows=rows,
            items=items
        )

    async def _request_json(
        self,
        base_url: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{base_url}/{endpoint}"

        request_params = {
            "serviceKey": self.api_key,
            **(params or {})
        }

        try:
            response = await self.client.get(url, params=request_params)
            response.raise_for_status()

            content_type = response.headers.get("content-type", "")
            if "text/html" in content_type:
                raise ValueError(
                    "서버가 HTML 응답을 반환했습니다. "
                    "API 키가 올바르지 않거나 서비스가 일시적으로 중단된 상태일 수 있습니다."
                )

            data = response.json()

            header = data.get("response", {}).get("header", {})
            result_code = header.get("resultCode", "")
            result_msg = header.get("resultMsg", "")

            if result_code and result_code not in ["00", "000", "OK"]:
                raise ValueError(f"API 오류 (코드: {result_code}): {result_msg}")

            return data

        except httpx.HTTPStatusError as e:
            raise httpx.HTTPStatusError(
                f"HTTP 오류 발생: {e.response.status_code}",
                request=e.request,
                response=e.response
            )

    def _extract_apt_list_items(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        body = data.get("response", {}).get("body", {})
        items = body.get("items", [])

        if not items:
            return []

        if isinstance(items, dict):
            items = [items]

        return items

    async def search_apt_by_sigungu(
        self,
        sigungu_code: str,
        page_no: int = 1,
        num_of_rows: int = 100
    ) -> AptListResponse:
        params = {
            "sigunguCode": sigungu_code,
            "pageNo": str(page_no),
            "numOfRows": str(num_of_rows),
        }

        apt_list_url = "https://apis.data.go.kr/1613000/AptListService3"
        data = await self._request_json(apt_list_url, "getSigunguAptList3", params)

        raw_items = self._extract_apt_list_items(data)
        items = [AptListItem(**item) for item in raw_items]

        body = data.get("response", {}).get("body", {})
        total_count = int(body.get("totalCount", len(items)))
        current_page = int(body.get("pageNo", page_no))
        rows = int(body.get("numOfRows", num_of_rows))

        return AptListResponse(
            total_count=total_count,
            page_no=current_page,
            num_of_rows=rows,
            items=items
        )

    async def search_apt_by_name(
        self,
        sigungu_code: str,
        apt_name: str,
        page_no: int = 1,
        num_of_rows: int = 1000
    ) -> AptListResponse:
        response = await self.search_apt_by_sigungu(
            sigungu_code=sigungu_code,
            page_no=page_no,
            num_of_rows=num_of_rows
        )

        keyword = apt_name.strip().replace(" ", "")
        filtered = [
            item for item in response.items
            if item.kaptName and keyword in item.kaptName.replace(" ", "")
        ]

        return AptListResponse(
            total_count=len(filtered),
            page_no=1,
            num_of_rows=len(filtered),
            items=filtered
        )

