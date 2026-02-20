import httpx
import xmltodict

url = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev"
params = {
    "serviceKey": "aA5lFfosTHA035a62ZwBXgKqtyBqxJwebaSayTyHYBdIYWwKs3qCw7HvBGCLdtdMSYYj/FxroDdF/Ufduf8dRw==",
    "LAWD_CD": "41450",  # 경기도 하남시
    "DEAL_YMD": "202602",
    "pageNo": "1",
    "numOfRows": "1"
}

try:
    response = httpx.get(url, params=params, timeout=10)
    data = xmltodict.parse(response.text)
    total_count = data.get('response', {}).get('body', {}).get('totalCount', 'N/A')
    print(f"하남시(41450) 2026년 2월 실거래 건수: {total_count}")
except Exception as e:
    print(f"오류: {e}")
