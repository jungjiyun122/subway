import datetime
import locale
import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

for loc in ("ko_KR.UTF-8", "Korean_Korea.949", "ko_KR"):
    try:
        locale.setlocale(locale.LC_TIME, loc)
        break
    except locale.Error:
        pass
api_key =  st.secrets["seoulkey"]

plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False

st.set_page_config(
    page_title="지하철 승하차 승객수 분석",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }
        .main-title {
            text-align: center;
            font-size: 2.25rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin-bottom: 0.75rem;
            background: linear-gradient(90deg, #14532D 0%, #16A34A 55%, #10B981 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .sub-caption {
            text-align: center;
            color: #4B6358;
            font-size: 0.95rem;
            margin-bottom: 1.25rem;
        }
        div[data-testid="stMetric"] {
            background-color: #F4FBF6;
            border: 1px solid #CBEAD6;
            border-radius: 14px;
            padding: 16px 20px;
            box-shadow: 0 2px 6px rgba(20, 83, 45, 0.05);
        }
        div[data-testid="stMetric"] label {
            color: #2F5D43;
            font-weight: 600;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #0F291A;
            font-weight: 700;
        }
        .top3-card {
            background: linear-gradient(135deg, #FFFFFF 0%, #F2FBF5 100%);
            border: 1px solid #CBEAD6;
            border-left: 5px solid #16A34A;
            border-radius: 12px;
            padding: 16px 18px;
            box-shadow: 0 2px 6px rgba(20, 83, 45, 0.05);
            height: 100%;
        }
        .top3-rank {
            display: inline-block;
            background-color: #DCFCE7;
            color: #15803D;
            font-weight: 700;
            font-size: 0.85rem;
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .top3-station {
            font-size: 1.15rem;
            font-weight: 700;
            color: #0F291A;
            margin-bottom: 6px;
        }
        .top3-count {
            font-size: 1.05rem;
            font-weight: 600;
            color: #16A34A;
        }
        .chart-card {
            background-color: #FFFFFF;
            border: 1px solid #CBEAD6;
            border-radius: 16px;
            padding: 20px 22px 12px 22px;
            box-shadow: 0 4px 12px rgba(20, 83, 45, 0.05);
            margin-top: 8px;
        }
        div[data-baseweb="calendar"] button[aria-label*="January"],
        div[data-baseweb="calendar"] button[aria-label*="February"],
        div[data-baseweb="calendar"] button[aria-label*="March"],
        div[data-baseweb="calendar"] button[aria-label*="April"],
        div[data-baseweb="calendar"] button[aria-label*="May"],
        div[data-baseweb="calendar"] button[aria-label*="June"],
        div[data-baseweb="calendar"] button[aria-label*="July"],
        div[data-baseweb="calendar"] button[aria-label*="August"],
        div[data-baseweb="calendar"] button[aria-label*="September"],
        div[data-baseweb="calendar"] button[aria-label*="October"],
        div[data-baseweb="calendar"] button[aria-label*="November"],
        div[data-baseweb="calendar"] button[aria-label*="December"] {
            font-size: 0 !important;
        }
        div[data-baseweb="calendar"] button[aria-label*="January"]::after { content: "1"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="February"]::after { content: "2"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="March"]::after { content: "3"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="April"]::after { content: "4"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="May"]::after { content: "5"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="June"]::after { content: "6"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="July"]::after { content: "7"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="August"]::after { content: "8"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="September"]::after { content: "9"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="October"]::after { content: "10"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="November"]::after { content: "11"; font-size: 0.95rem; font-weight: 600; }
        div[data-baseweb="calendar"] button[aria-label*="December"]::after { content: "12"; font-size: 0.95rem; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

weekday_kr = ["월", "화", "수", "목", "금", "토", "일"]

with st.sidebar:
    st.markdown("## 조회 설정")
    st.caption("분석할 지하철 이용 날짜를 선택하세요.")
    selected_date = st.date_input(
        "사용일자 선택",
        value=datetime.date.today(),
        format="YYYY/MM/DD",
    )
    st.divider()
    st.markdown("### 조회 일자")
    st.success(f"{selected_date.year}년 {selected_date.month}월 {selected_date.day}일 ({weekday_kr[selected_date.weekday()]})")

st.markdown(
    "<h1 class='main-title'>지하철 승하차 승객수 분석</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<div class='sub-caption'>서울시 열린데이터광장 실시간/일별 승하차 인원 통계 대시보드</div>",
    unsafe_allow_html=True,
)

with st.expander("프로젝트 설명서 보기 (클릭해 보세요)"):
    st.write("서울시 지하철 역별 승하차 인원 API 데이터를 조회하여 기본 통계, 상위 역 순위 및 상위 10개 역 시각화를 제공하는 웹 앱입니다.")

st.divider()

use_ymd = selected_date.strftime("%Y%m%d")
formatted_date = f"{selected_date.year}년 {selected_date.month}월 {selected_date.day}일"

url = f"http://openapi.seoul.go.kr:8088/{api_key}/json/CardSubwayStatsNew/1/1000/{use_ymd}/"

df = None
error_occurred = False

with st.spinner(f"{formatted_date} 승하차 데이터를 불러오는 중입니다..."):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "RESULT" in data:
            code = data["RESULT"].get("CODE", "")
            msg = data["RESULT"].get("MESSAGE", "")
            st.error(f"API 오류 [{code}]: {msg}")
            if code == "INFO-100":
                st.warning("st.secrets['seoulkey']에 올바른 인증키가 입력되었는지 확인해주세요.")
            error_occurred = True
        elif (
            "CardSubwayStatsNew" not in data
            or "row" not in data["CardSubwayStatsNew"]
            or len(data["CardSubwayStatsNew"]["row"]) == 0
        ):
            st.warning("해당 일자의 데이터가 없습니다. 다른 날짜를 선택해주세요.")
            error_occurred = True
        else:
            df = pd.DataFrame(data["CardSubwayStatsNew"]["row"])
    except requests.exceptions.JSONDecodeError:
        st.error("JSON 변환 실패 (인증키가 잘못되었을 가능성이 높습니다).")
        st.code(response.text[:200])
        error_occurred = True
    except Exception as e:
        st.error(f"오류 상세 내용 ({type(e).__name__}): {e}")
        error_occurred = True

if df is not None and not error_occurred:
    st.markdown("### 데이터 기본 정보")
    col1, col2, col3 = st.columns(3)
    col1.metric("총 수집된 역/노선 수", f"{len(df):,} 개")
    col2.metric("결측치", f"{df.isnull().sum().sum():,} 개")
    col3.metric("중복 행", f"{df.duplicated().sum():,} 개")

    df["GTON_TNOPE"] = pd.to_numeric(df["GTON_TNOPE"], errors="coerce").fillna(0).astype(int)
    df["GTOFF_TNOPE"] = pd.to_numeric(df["GTOFF_TNOPE"], errors="coerce").fillna(0).astype(int)
    df["총승객수"] = df["GTON_TNOPE"] + df["GTOFF_TNOPE"]

    st.markdown("### 총승객수 통계 요약")
    s_col1, s_col2, s_col3 = st.columns(3)
    s_col1.metric("최대 총승객수", f"{df['총승객수'].max():,} 명")
    s_col2.metric("최소 총승객수", f"{df['총승객수'].min():,} 명")
    s_col3.metric("평균 총승객수", f"{df['총승객수'].mean():,.0f} 명")

    st.markdown("### 역명별 총승객수 상위 3개 역")
    top3_stations = df.groupby("SBWY_STNS_NM")["총승객수"].sum().sort_values(ascending=False).head(3)
    top3_cols = st.columns(3)
    for idx, (station, total) in enumerate(top3_stations.items(), start=1):
        with top3_cols[idx - 1]:
            st.markdown(
                f"""
                <div class='top3-card'>
                    <div class='top3-rank'>{idx}위</div>
                    <div class='top3-station'>{station}</div>
                    <div class='top3-count'>{total:,}명</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    df["역명(호선명)"] = df["SBWY_STNS_NM"] + "(" + df["SBWY_ROUT_LN_NM"] + ")"
    grouped = df.groupby("역명(호선명)", as_index=False)[["GTON_TNOPE", "GTOFF_TNOPE", "총승객수"]].sum()
    top10 = grouped.sort_values(by="총승객수", ascending=False).head(10)

    st.markdown("### 상위 10개 역 승하차 시각화")
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)

    plt.style.use("seaborn-v0_8-whitegrid")
    plt.rcParams["font.family"] = "NanumGothic"
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax1 = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#FFFFFF")
    ax1.set_facecolor("#FFFFFF")
    ax1.set_axisbelow(True)
    ax1.grid(axis="y", linestyle="--", alpha=0.5, color="#C7E6D2")
    ax1.grid(axis="x", visible=False)
    ax1.spines["top"].set_visible(False)

    ax1.bar(
        top10["역명(호선명)"],
        top10["총승객수"],
        width=0.62,
        color="#4ADE80",
        edgecolor="#15803D",
        linewidth=0.8,
        alpha=0.85,
        label="총승객수",
    )
    ax1.set_ylabel("총승객수", fontsize=11, fontweight="bold", color="#0F291A")
    ax1.set_xlabel("역명(호선명)", fontsize=11, fontweight="bold", color="#0F291A")
    ax1.tick_params(axis="y", colors="#0F291A")
    ax1.set_xticks(range(len(top10)))
    ax1.set_xticklabels(top10["역명(호선명)"], rotation=35, ha="right", fontsize=10, color="#0F291A")

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.plot(
        top10["역명(호선명)"],
        top10["GTON_TNOPE"],
        color="#047857",
        linewidth=2.3,
        marker="o",
        markersize=6,
        markerfacecolor="#FFFFFF",
        markeredgewidth=2,
        label="승차총승객수",
    )
    ax2.plot(
        top10["역명(호선명)"],
        top10["GTOFF_TNOPE"],
        color="#84CC16",
        linewidth=2.3,
        marker="s",
        markersize=6,
        markerfacecolor="#FFFFFF",
        markeredgewidth=2,
        label="하차총승객수",
    )
    ax2.set_ylabel("승하차 승객수", fontsize=11, fontweight="bold", color="#0F291A")
    ax2.tick_params(axis="y", colors="#0F291A")
    ax2.set_ylim(0, 140000)
    ax2.set_yticks(range(0, 140001, 20000))

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax2.legend(
        lines1 + lines2,
        labels1 + labels2,
        loc="upper right",
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#CBEAD6",
        fontsize=9.5,
    )

    plt.title(
        f"[{formatted_date}] 지하철 역명(호선명) 기준 승하차 인원 상위 10개 항목",
        fontsize=13,
        fontweight="bold",
        color="#0F291A",
        pad=14,
    )
    plt.tight_layout()
    st.pyplot(fig)
    st.markdown("</div>", unsafe_allow_html=True)