from typing import Optional
from pydantic import BaseModel, Field


class AptTradeItem(BaseModel):
    apt_nm: str = Field("", description="아파트명")
    deal_amount: str = Field("", description="거래금액(만원)")
    build_year: Optional[str] = Field(None, description="건축년도")
    deal_year: Optional[str] = Field(None, description="거래년도")
    deal_month: Optional[str] = Field(None, description="거래월")
    deal_day: Optional[str] = Field(None, description="거래일")
    exclu_use_ar: Optional[str] = Field(None, description="전용면적(㎡)")
    floor: Optional[str] = Field(None, description="층")
    jibun: Optional[str] = Field(None, description="지번")
    sgg_cd: Optional[str] = Field(None, description="지역코드")
    umd_nm: Optional[str] = Field(None, description="법정동")
    apt_dong: Optional[str] = Field(None, description="아파트동")
    buyer_gbn: Optional[str] = Field(None, description="매수자구분")
    seller_gbn: Optional[str] = Field(None, description="매도자구분")
    land_cd: Optional[str] = Field(None, description="지코드")
    road_nm: Optional[str] = Field(None, description="도로명")
    bonbun: Optional[str] = Field(None, description="본번")
    bubun: Optional[str] = Field(None, description="부번")
    req_gbn: Optional[str] = Field(None, description="거래유형")
    rdealer_lawdnm: Optional[str] = Field(None, description="중개사소재지")
    estateagent_sgg_nm: Optional[str] = Field(None, description="시군구")
    rgst_date: Optional[str] = Field(None, description="등기일자")
    deal_type: Optional[str] = Field(None, description="거래구분")


class AptTradeResponse(BaseModel):
    total_count: int = Field(0, description="전체 데이터 건수")
    page_no: int = Field(1, description="현재 페이지 번호")
    num_of_rows: int = Field(10, description="한 페이지 결과 수")
    items: list[AptTradeItem] = Field(default_factory=list, description="실거래가 목록")


class AptListItem(BaseModel):
    kaptCode: Optional[str] = Field(None, description="단지코드")
    kaptName: Optional[str] = Field(None, description="단지명")
    as1: Optional[str] = Field(None, description="시도")
    as2: Optional[str] = Field(None, description="시군구")
    as3: Optional[str] = Field(None, description="읍면동")
    as4: Optional[str] = Field(None, description="리")
    bjdCode: Optional[str] = Field(None, description="법정동코드")
    kaptAddr: Optional[str] = Field(None, description="도로명주소")


class AptListResponse(BaseModel):
    total_count: int = Field(0, description="전체 데이터 건수")
    page_no: int = Field(1, description="현재 페이지 번호")
    num_of_rows: int = Field(10, description="한 페이지 결과 수")
    items: list[AptListItem] = Field(default_factory=list, description="아파트 목록")


XML_FIELD_MAP = {
    "aptNm": "apt_nm",
    "dealAmount": "deal_amount",
    "buildYear": "build_year",
    "dealYear": "deal_year",
    "dealMonth": "deal_month",
    "dealDay": "deal_day",
    "excluUseAr": "exclu_use_ar",
    "floor": "floor",
    "jibun": "jibun",
    "sggCd": "sgg_cd",
    "umdNm": "umd_nm",
    "aptDong": "apt_dong",
    "buyerGbn": "buyer_gbn",
    "sellerGbn": "seller_gbn",
    "landCd": "land_cd",
    "roadNm": "road_nm",
    "bonbun": "bonbun",
    "bubun": "bubun",
    "reqGbn": "req_gbn",
    "rdealerLawdnm": "rdealer_lawdnm",
    "estateagentSggNm": "estateagent_sgg_nm",
    "rgstDate": "rgst_date",
    "dealType": "deal_type",
}
