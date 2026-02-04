import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

# ---------------------------------------------------------
# 1. 페이지 설정 (모바일 친화적)
# ---------------------------------------------------------
st.set_page_config(
    page_title="꿀팁 저장소",
    page_icon="🍯",
    layout="centered", # 모바일은 centered가 보기 편함
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# 2. CSS 스타일링 (카드 디자인 & 모바일 최적화)
# ---------------------------------------------------------
st.markdown("""
    <style>
    /* 전체 배경 깔끔하게 */
    .stApp {
        background-color: #f0f2f6;
    }
    /* 카드 디자인 */
    div[data-testid="stContainer"] {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
        border: none;
    }
    /* 제목 폰트 조정 */
    h3 {
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        margin-bottom: 10px !important;
        padding-top: 0 !important;
    }
    /* 내용 폰트 조정 */
    .stInfo {
        font-size: 1rem !important;
    }
    /* 링크 스타일 */
    a {
        text-decoration: none;
        color: #888;
        font-size: 0.8rem;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. 데이터 로딩 함수 (클라우드/로컬 호환)
# ---------------------------------------------------------
@st.cache_data(ttl=60) # 60초마다 데이터 갱신 (캐싱으로 속도 향상)
def load_data():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    try:
        # 클라우드 환경 (Secrets 사용)
        if "gcp_service_account" in st.secrets:
            key_dict = st.secrets["gcp_service_account"]
            creds = ServiceAccountCredentials.from_json_keyfile_dict(key_dict, scope)
        # 로컬 환경 (파일 사용 - 백업용)
        else:
            creds = ServiceAccountCredentials.from_json_keyfile_name('service_account.json', scope)
            
        client = gspread.authorize(creds)
        sheet = client.open("MyKnowledgeBase").sheet1 
        data = sheet.get_all_records()
        return pd.DataFrame(data)
    except Exception as e:
        return None

# ---------------------------------------------------------
# 4. 메인 화면 구성
# ---------------------------------------------------------
st.title("🍯 생활 꿀팁 저장소")
# st.caption("전 세계 어디서나 접속 가능!") # 공간 절약을 위해 주석 처리

df = load_data()

if df is not None and not df.empty:
    df.columns = [c.lower() for c in df.columns]
    
    # 'Done' 상태인 것만 필터링
    if 'status' in df.columns:
        df_filtered = df[df['status'].astype(str).str.strip() != '']
    else:
        df_filtered = df

    # --- 검색 및 필터 (모바일은 위아래 배치가 좋음) ---
    with st.container():
        search_query = st.text_input("🔍 검색", placeholder="무엇을 찾으세요?")
        
        categories = ["전체보기"] + list(df_filtered['category'].unique())
        selected_cat = st.pills("카테고리", categories, selection_mode="single") # 모바일용 알약 버튼 (Streamlit 최신 기능)

    # 필터 로직
    if selected_cat and selected_cat != "전체보기":
        df_filtered = df_filtered[df_filtered['category'] == selected_cat]
    
    if search_query:
        df_filtered = df_filtered[
            df_filtered['title'].str.contains(search_query, case=False) | 
            df_filtered['content'].str.contains(search_query, case=False)
        ]

    st.write("") 

    # --- 카드 리스트 출력 ---
    for index, row in df_filtered.iterrows():
        with st.container():
            # 상단: 카테고리 뱃지 & 원본 링크
            c1, c2 = st.columns([3, 1])
            with c1:
                st.caption(f"🏷️ {row['category']}")
            with c2:
                if row['url']:
                    st.markdown(f"[원본영상 >]({row['url']})", unsafe_allow_html=True)
            
            # 제목
            st.subheader(row['title'])
            
            # 내용
            st.info(row['content'], icon="💡")

else:
    st.error("데이터 로딩 실패! (잠시 후 다시 시도해주세요)")
