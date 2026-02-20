# 국토교통부 아파트 매매 실거래가 MCP 서버

공공데이터포털(data.go.kr)의 **국토교통부 아파트 매매 실거래가 상세 자료**를 AI 도구에 제공하는 MCP(Model Context Protocol) 서버입니다.

## 기능

- 지역코드(LAWD_CD)와 계약월(DEAL_YMD)을 입력받아 아파트 실거래가 상세 정보 조회
- 아파트명, 거래금액, 전용면적, 층, 건축년도, 법정동, 도로명 등 상세 정보 제공

## 설치

```bash
# UV 사용
uv pip install data-go-mcp.molit-apt-trade

# pip 사용
pip install data-go-mcp.molit-apt-trade
```

## API 키 발급

1. [공공데이터포털](https://www.data.go.kr)에 회원가입
2. [국토교통부 아파트매매 실거래 상세 자료](https://www.data.go.kr/data/15057511/openapi.do) 활용 신청
3. 발급받은 **Decoding Key**를 `API_KEY` 환경변수로 설정

## Claude Desktop 설정

`claude_desktop_config.json`에 다음을 추가합니다:

```json
{
  "mcpServers": {
    "data-go-mcp.molit-apt-trade": {
      "command": "uvx",
      "args": ["data-go-mcp.molit-apt-trade@latest"],
      "env": {
        "API_KEY": "your-decoding-key-here"
      }
    }
  }
}
```

## 사용 예시

Claude에서 다음과 같이 질문할 수 있습니다:

- "2023년 12월 종로구(11110) 아파트 실거래가 알려줘"
- "강남구(11680) 2024년 1월 아파트 매매 실거래 조회해줘"
- "성남시 분당구(41135) 2023년 6월 아파트 거래 내역 보여줘"

## 주요 지역코드

| 지역 | 코드 |
|------|------|
| 종로구 | 11110 |
| 중구 | 11140 |
| 용산구 | 11170 |
| 강남구 | 11680 |
| 서초구 | 11650 |
| 송파구 | 11710 |
| 성남시 분당구 | 41135 |

## 개발

```bash
# 의존성 설치
uv sync --dev

# 테스트 실행
uv run pytest tests/ -v

# 로컬 실행
export API_KEY="your-decoding-key"
uv run python -m data_go_mcp.molit_apt_trade.server
```

## 라이센스

Apache-2.0
