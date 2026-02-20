import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from data_go_mcp.molit_apt_trade.api_client import MolitAptTradeAPIClient
from data_go_mcp.molit_apt_trade.models import AptTradeItem, AptTradeResponse


SAMPLE_XML_MULTIPLE = """<?xml version="1.0" encoding="UTF-8"?>
<response>
  <header>
    <resultCode>00</resultCode>
    <resultMsg>NORMAL SERVICE.</resultMsg>
  </header>
  <body>
    <items>
      <item>
        <aptNm>래미안</aptNm>
        <dealAmount>   180,000</dealAmount>
        <buildYear>2008</buildYear>
        <dealYear>2023</dealYear>
        <dealMonth>12</dealMonth>
        <dealDay>1</dealDay>
        <excluUseAr>84.99</excluUseAr>
        <floor>15</floor>
        <jibun>1</jibun>
        <sggCd>11110</sggCd>
        <umdNm>청운동</umdNm>
      </item>
      <item>
        <aptNm>경희궁자이</aptNm>
        <dealAmount>   120,000</dealAmount>
        <buildYear>2017</buildYear>
        <dealYear>2023</dealYear>
        <dealMonth>12</dealMonth>
        <dealDay>5</dealDay>
        <excluUseAr>59.96</excluUseAr>
        <floor>10</floor>
        <jibun>2</jibun>
        <sggCd>11110</sggCd>
        <umdNm>신교동</umdNm>
      </item>
    </items>
    <numOfRows>10</numOfRows>
    <pageNo>1</pageNo>
    <totalCount>2</totalCount>
  </body>
</response>"""

SAMPLE_XML_SINGLE = """<?xml version="1.0" encoding="UTF-8"?>
<response>
  <header>
    <resultCode>00</resultCode>
    <resultMsg>NORMAL SERVICE.</resultMsg>
  </header>
  <body>
    <items>
      <item>
        <aptNm>래미안</aptNm>
        <dealAmount>   180,000</dealAmount>
        <buildYear>2008</buildYear>
        <dealYear>2023</dealYear>
        <dealMonth>12</dealMonth>
        <dealDay>1</dealDay>
        <excluUseAr>84.99</excluUseAr>
        <floor>15</floor>
        <jibun>1</jibun>
        <sggCd>11110</sggCd>
        <umdNm>청운동</umdNm>
      </item>
    </items>
    <numOfRows>10</numOfRows>
    <pageNo>1</pageNo>
    <totalCount>1</totalCount>
  </body>
</response>"""

SAMPLE_XML_EMPTY = """<?xml version="1.0" encoding="UTF-8"?>
<response>
  <header>
    <resultCode>00</resultCode>
    <resultMsg>NORMAL SERVICE.</resultMsg>
  </header>
  <body>
    <items/>
    <numOfRows>10</numOfRows>
    <pageNo>1</pageNo>
    <totalCount>0</totalCount>
  </body>
</response>"""

SAMPLE_XML_ERROR = """<?xml version="1.0" encoding="UTF-8"?>
<response>
  <header>
    <resultCode>99</resultCode>
    <resultMsg>SERVICE_KEY_IS_NOT_REGISTERED_ERROR</resultMsg>
  </header>
  <body/>
</response>"""


@pytest.fixture
def api_client():
    return MolitAptTradeAPIClient(api_key="test_api_key")


class TestParseXmlResponse:

    def test_parse_multiple_items(self, api_client):
        response = api_client._parse_xml_response(SAMPLE_XML_MULTIPLE)
        items = api_client._extract_items(response)
        assert len(items) == 2
        assert items[0]["aptNm"] == "래미안"
        assert items[1]["aptNm"] == "경희궁자이"

    def test_parse_single_item_wrapped_as_list(self, api_client):
        response = api_client._parse_xml_response(SAMPLE_XML_SINGLE)
        items = api_client._extract_items(response)
        assert len(items) == 1
        assert items[0]["aptNm"] == "래미안"

    def test_parse_empty_response(self, api_client):
        response = api_client._parse_xml_response(SAMPLE_XML_EMPTY)
        items = api_client._extract_items(response)
        assert len(items) == 0

    def test_parse_error_response(self, api_client):
        with pytest.raises(ValueError, match="API 오류"):
            api_client._parse_xml_response(SAMPLE_XML_ERROR)

    def test_parse_invalid_xml(self, api_client):
        with pytest.raises(ValueError, match="유효하지 않은 API 응답"):
            api_client._parse_xml_response("<html><body>Error</body></html>")

    def test_parse_malformed_xml(self, api_client):
        with pytest.raises(ValueError, match="XML 파싱 실패"):
            api_client._parse_xml_response("this is not xml at all {{{}")


class TestMapItem:

    def test_map_item_fields(self, api_client):
        raw = {
            "aptNm": "래미안",
            "dealAmount": "   180,000",
            "buildYear": "2008",
            "excluUseAr": "84.99",
            "floor": "15",
            "umdNm": "청운동",
        }
        item = api_client._map_item(raw)
        assert item.apt_nm == "래미안"
        assert item.deal_amount == "180,000"
        assert item.build_year == "2008"
        assert item.exclu_use_ar == "84.99"
        assert item.floor == "15"
        assert item.umd_nm == "청운동"

    def test_map_item_missing_optional_fields(self, api_client):
        raw = {"aptNm": "테스트", "dealAmount": "50,000"}
        item = api_client._map_item(raw)
        assert item.apt_nm == "테스트"
        assert item.floor is None
        assert item.umd_nm is None


class TestGetAptTradeData:

    @pytest.mark.asyncio
    async def test_get_apt_trade_data_success(self, api_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = SAMPLE_XML_MULTIPLE
        mock_response.headers = {"content-type": "text/xml"}
        mock_response.raise_for_status = MagicMock()

        api_client.client = AsyncMock()
        api_client.client.get = AsyncMock(return_value=mock_response)

        result = await api_client.get_apt_trade_data("11110", "202312")

        assert isinstance(result, AptTradeResponse)
        assert result.total_count == 2
        assert len(result.items) == 2
        assert result.items[0].apt_nm == "래미안"

    @pytest.mark.asyncio
    async def test_get_apt_trade_data_html_error(self, api_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html>Error</html>"
        mock_response.headers = {"content-type": "text/html"}
        mock_response.raise_for_status = MagicMock()

        api_client.client = AsyncMock()
        api_client.client.get = AsyncMock(return_value=mock_response)

        with pytest.raises(ValueError, match="HTML 응답"):
            await api_client.get_apt_trade_data("11110", "202312")

    @pytest.mark.asyncio
    async def test_client_context_manager(self):
        async with MolitAptTradeAPIClient(api_key="test_key") as client:
            assert client.api_key == "test_key"
            assert client.base_url == "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev"


class TestClientInit:

    def test_init_with_api_key(self):
        client = MolitAptTradeAPIClient(api_key="test_key")
        assert client.api_key == "test_key"

    def test_init_without_api_key_raises(self):
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="API key is required"):
                MolitAptTradeAPIClient()


SAMPLE_APT_LIST_JSON = {
    "response": {
        "header": {
            "resultCode": "000",
            "resultMsg": "OK"
        },
        "body": {
            "items": [
                {
                    "kaptCode": "A10027670",
                    "kaptName": "고덕그라시움",
                    "as1": "서울특별시",
                    "as2": "강동구",
                    "as3": "고덕동",
                    "as4": "",
                    "bjdCode": "1174010100",
                    "kaptAddr": "서울특별시 강동구 고덕로 285"
                },
                {
                    "kaptCode": "A10027671",
                    "kaptName": "고덕아르테온",
                    "as1": "서울특별시",
                    "as2": "강동구",
                    "as3": "고덕동",
                    "as4": "",
                    "bjdCode": "1174010100",
                    "kaptAddr": "서울특별시 강동구 고덕로 271"
                },
                {
                    "kaptCode": "A10027672",
                    "kaptName": "래미안강동팰리스",
                    "as1": "서울특별시",
                    "as2": "강동구",
                    "as3": "성내동",
                    "as4": "",
                    "bjdCode": "1174011000",
                    "kaptAddr": "서울특별시 강동구 올림픽로 702"
                },
            ],
            "totalCount": 3,
            "pageNo": 1,
            "numOfRows": 100
        }
    }
}

SAMPLE_APT_LIST_EMPTY_JSON = {
    "response": {
        "header": {
            "resultCode": "000",
            "resultMsg": "OK"
        },
        "body": {
            "items": [],
            "totalCount": 0,
            "pageNo": 1,
            "numOfRows": 100
        }
    }
}


class TestExtractAptListItems:

    def test_extract_multiple_items(self, api_client):
        items = api_client._extract_apt_list_items(SAMPLE_APT_LIST_JSON)
        assert len(items) == 3
        assert items[0]["kaptName"] == "고덕그라시움"

    def test_extract_empty_items(self, api_client):
        items = api_client._extract_apt_list_items(SAMPLE_APT_LIST_EMPTY_JSON)
        assert len(items) == 0

    def test_extract_single_item_as_dict(self, api_client):
        data = {
            "response": {
                "header": {"resultCode": "000", "resultMsg": "OK"},
                "body": {
                    "items": {"kaptCode": "A123", "kaptName": "테스트아파트"},
                    "totalCount": 1,
                    "pageNo": 1,
                    "numOfRows": 100
                }
            }
        }
        items = api_client._extract_apt_list_items(data)
        assert len(items) == 1
        assert items[0]["kaptName"] == "테스트아파트"


class TestSearchAptByName:

    @pytest.mark.asyncio
    async def test_filter_by_name(self, api_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/json"}
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value=SAMPLE_APT_LIST_JSON)

        api_client.client = AsyncMock()
        api_client.client.get = AsyncMock(return_value=mock_response)

        result = await api_client.search_apt_by_name("11740", "고덕그라시움")

        assert result.total_count == 1
        assert len(result.items) == 1
        assert result.items[0].kaptName == "고덕그라시움"

    @pytest.mark.asyncio
    async def test_filter_by_partial_name(self, api_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/json"}
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value=SAMPLE_APT_LIST_JSON)

        api_client.client = AsyncMock()
        api_client.client.get = AsyncMock(return_value=mock_response)

        result = await api_client.search_apt_by_name("11740", "고덕")

        assert result.total_count == 2
        assert all("고덕" in item.kaptName for item in result.items)

    @pytest.mark.asyncio
    async def test_filter_no_match(self, api_client):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/json"}
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value=SAMPLE_APT_LIST_JSON)

        api_client.client = AsyncMock()
        api_client.client.get = AsyncMock(return_value=mock_response)

        result = await api_client.search_apt_by_name("11740", "존재하지않는아파트")

        assert result.total_count == 0
        assert len(result.items) == 0

