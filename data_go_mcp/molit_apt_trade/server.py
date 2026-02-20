import os
from typing import Optional, Dict, Any
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
from .api_client import MolitAptTradeAPIClient

load_dotenv()

mcp = FastMCP("MOLIT Apartment Trade")


@mcp.tool()
async def get_apt_trade(
    lawd_cd: str,
    deal_ymd: str,
    page_no: int = 1,
    num_of_rows: int = 10
) -> Dict[str, Any]:
    """
    국토교통부 아파트 매매 실거래가 상세 자료를 조회합니다.
    Query detailed apartment trade (sale) price data from MOLIT (Ministry of Land, Infrastructure and Transport).

    Args:
        lawd_cd: 지역코드 5자리 (Legal area code, 5 digits).
                 예: "11110" (종로구), "11680" (강남구), "41135" (성남시 분당구)
        deal_ymd: 계약월 6자리 YYYYMM (Contract month).
                  예: "202312" (2023년 12월)
        page_no: 페이지 번호 (Page number, default 1)
        num_of_rows: 한 페이지 결과 수 (Results per page, default 10, max 100)

    Returns:
        Dictionary containing:
        - total_count: 전체 검색 결과 수
        - page_no: 현재 페이지 번호
        - num_of_rows: 페이지당 결과 수
        - items: 실거래가 목록 (각 항목에는 아파트명, 거래금액, 전용면적, 층, 건축년도, 법정동 등 포함)
    """
    lawd_cd = lawd_cd.strip()
    if len(lawd_cd) != 5 or not lawd_cd.isdigit():
        return {
            "error": "지역코드(LAWD_CD)는 숫자 5자리여야 합니다.",
            "hint": "예: '11110' (종로구), '11680' (강남구)",
            "lawd_cd": lawd_cd
        }

    deal_ymd = deal_ymd.strip()
    if len(deal_ymd) != 6 or not deal_ymd.isdigit():
        return {
            "error": "계약월(DEAL_YMD)은 YYYYMM 형식의 숫자 6자리여야 합니다.",
            "hint": "예: '202312' (2023년 12월)",
            "deal_ymd": deal_ymd
        }

    async with MolitAptTradeAPIClient() as client:
        try:
            response = await client.get_apt_trade_data(
                lawd_cd=lawd_cd,
                deal_ymd=deal_ymd,
                page_no=page_no,
                num_of_rows=num_of_rows
            )

            items_data = []
            for item in response.items:
                item_dict = {
                    "아파트명": item.apt_nm,
                    "거래금액(만원)": item.deal_amount,
                    "전용면적(㎡)": item.exclu_use_ar,
                    "층": item.floor,
                    "건축년도": item.build_year,
                    "법정동": item.umd_nm,
                    "지번": item.jibun,
                    "도로명": item.road_nm,
                    "거래년도": item.deal_year,
                    "거래월": item.deal_month,
                    "거래일": item.deal_day,
                    "매수자구분": item.buyer_gbn,
                    "매도자구분": item.seller_gbn,
                    "거래유형": item.req_gbn,
                    "중개사소재지": item.rdealer_lawdnm,
                    "등기일자": item.rgst_date,
                }
                items_data.append(
                    {k: v for k, v in item_dict.items() if v is not None}
                )

            return {
                "total_count": response.total_count,
                "page_no": response.page_no,
                "num_of_rows": response.num_of_rows,
                "items": items_data
            }

        except Exception as e:
            return {
                "error": str(e),
                "lawd_cd": lawd_cd,
                "deal_ymd": deal_ymd
            }


@mcp.tool()
async def search_apt(
    sigungu_code: str,
    apt_name: Optional[str] = None,
    page_no: int = 1,
    num_of_rows: int = 100
) -> Dict[str, Any]:
    """
    시군구코드로 공동주택(아파트) 단지 목록을 조회하고, 단지명으로 필터링합니다.
    Search apartment complexes by sigungu (city/county/district) code, optionally filter by name.

    이 도구를 먼저 사용하여 아파트의 법정동코드(bjdCode)를 확인한 뒤,
    앞 5자리를 LAWD_CD로 사용하여 get_apt_trade 도구로 실거래가를 조회할 수 있습니다.

    Args:
        sigungu_code: 시군구코드 5자리 (예: "11740" 강동구, "11680" 강남구, "41135" 분당구)
        apt_name: 아파트 단지명 키워드 (Optional, 예: "고덕그라시움", "래미안")
                  입력하면 해당 키워드가 포함된 단지만 반환합니다.
        page_no: 페이지 번호 (default 1)
        num_of_rows: 한 페이지 결과 수 (default 100)

    Returns:
        Dictionary containing:
        - total_count: 검색 결과 수
        - items: 아파트 단지 목록 (단지코드, 단지명, 법정동코드, 주소 등)
    """
    sigungu_code = sigungu_code.strip()
    if len(sigungu_code) != 5 or not sigungu_code.isdigit():
        return {
            "error": "시군구코드는 숫자 5자리여야 합니다.",
            "hint": "예: '11740' (강동구), '11680' (강남구)",
            "sigungu_code": sigungu_code
        }

    async with MolitAptTradeAPIClient() as client:
        try:
            if apt_name:
                response = await client.search_apt_by_name(
                    sigungu_code=sigungu_code,
                    apt_name=apt_name,
                    page_no=page_no,
                    num_of_rows=max(num_of_rows, 500)
                )
            else:
                response = await client.search_apt_by_sigungu(
                    sigungu_code=sigungu_code,
                    page_no=page_no,
                    num_of_rows=num_of_rows
                )

            items_data = []
            for item in response.items:
                item_dict = {
                    "단지코드": item.kaptCode,
                    "단지명": item.kaptName,
                    "시도": item.as1,
                    "시군구": item.as2,
                    "읍면동": item.as3,
                    "법정동코드": item.bjdCode,
                    "LAWD_CD(실거래가조회용)": item.bjdCode[:5] if item.bjdCode and len(item.bjdCode) >= 5 else None,
                    "도로명주소": item.kaptAddr,
                }
                items_data.append(
                    {k: v for k, v in item_dict.items() if v is not None}
                )

            return {
                "total_count": response.total_count,
                "items": items_data
            }

        except Exception as e:
            return {
                "error": str(e),
                "sigungu_code": sigungu_code
            }


def main():
    if not os.getenv("API_KEY"):
        print("Warning: API_KEY environment variable is not set")
        print("Please set it to use the MOLIT Apartment Trade API")
        print("You can get an API key from: https://www.data.go.kr")

    mcp.run()


if __name__ == "__main__":
    main()

