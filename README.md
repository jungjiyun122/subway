# 지하철 승하차 승객수 분석 대시보드

서울시 열린데이터광장의 지하철 역별 승하차 인원 API(`CardSubwayStatsNew`)를 활용하여 선택한 날짜의 승객수 통계와 상위 역 현황을 시각화하는 Streamlit 웹 애플리케이션입니다.

## 주요 기능
- **날짜 선택 및 조회**: 사이드바 달력에서 조회 일자를 선택해 실시간으로 해당 일자 데이터를 호출합니다.
- **데이터 기본 정보**: 총 수집된 역/노선 수, 결측치 수, 중복 행 수를 요약하여 보여줍니다.
- **총승객수 통계 요약**: 최대, 최소, 평균 총승객수를 카드 형태로 제공합니다.
- **상위 3개 역 순위**: 역명 기준 총승객수가 가장 많은 상위 3개 역을 순위별로 표시합니다.
- **상위 10개 역 시각화**: 역명(호선명) 기준 총승객수 막대 그래프와 승차·하차 승객수 추이 선 그래프를 함께 시각화합니다.

## 프로젝트 구조
```text
├── subwayapp.py        # Streamlit 메인 웹 애플리케이션
├── requirements.txt    # 파이썬 의존성 패키지 목록
├── packages.txt        # 리눅스 시스템 패키지 목록 (NanumGothic 폰트 등)
├── README.md           # 프로젝트 설명서
└── .gitignore          # Git 제외 파일 목록
```

## 실행 방법

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. API 인증키 설정 (`st.secrets`)
로컬 환경에서 실행할 경우 `.streamlit/secrets.toml` 파일을 생성하고 서울시 열린데이터광장 인증키를 입력합니다.
```toml
seoulkey = "발급받은_서울시_열린데이터광장_인증키"
```
Streamlit Community Cloud에 배포할 때는 앱 설정의 **Secrets** 항목에 동일한 형식으로 `seoulkey`를 등록합니다.

### 3. 앱 실행
```bash
streamlit run subwayapp.py
```

## 데이터 출처
- 서울특별시 지하철 호선별 역별 승하차 인원 정보 (`CardSubwayStatsNew`)