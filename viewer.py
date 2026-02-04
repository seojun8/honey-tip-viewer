import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

# ---------------------------------------------------------
# 1. 페이지 설정
# ---------------------------------------------------------
st.set_page_config(
    page_title="꿀팁 저장소",
    page_icon="🍯",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# 2. 디자인 (CSS) - 모바일 최적화 & 아이콘 숨기기
# ---------------------------------------------------------
st.markdown("""
    <style>
    /* 1. 제목 크기 줄이기 (모바일에서 두 줄 안 되게) */
    h1 {
        font-size: 1.8rem !important; 
        margin-bottom: 0px !important;
        padding-top: 20px !important;
    }
    
    /* 2. 상단 메뉴바 (Fork, 고양이, 햄버거 메뉴) 숨기기 */
    header {
        visibility: hidden;
    }
    
    /* 3. 하단 푸터 (Made with Streamlit) 숨기기 */
    footer {
        visibility: hidden;
    }
    
    /* 4. 우측 하단 관리자 버튼 (왕관, 빨간 버튼) 숨기기 */
    .stDeployButton {
        display: none;
    }

    /* 5. 카드 디자인 */
    div[data-testid="stContainer"] {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
    }
    
    /* 전체 배경색 */
    .stApp {
        background-color: #f0f2f6;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. 데이터 로딩
# ---------------------------------------------------------
@st.cache_data(ttl=60)
def load_data():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    try:
        if "gcp_service_account" in st.secrets:
            key_dict = st.secrets["gcp_service_account"]
            creds = ServiceAccountCredentials.from_json_keyfile_dict(key_dict, scope)
        else:
            creds = ServiceAccountCredentials.from_json_keyfile_name('service_account.json', scope)
            
        client = gspread.authorize(creds)
        sheet = client.open("MyKnowledgeBase").sheet1 
        data = sheet.get_all_records()
        return pd.DataFrame(data)
    except Exception as e:
        return None

# ---------------------------------------------------------
# 4. 화면 구성
# ---------------------------------------------------------
st.title("🍯 생활 꿀팁 저장소")

df = load_data()

if df is not None and not df.empty:
    df.columns = [c.lower() for c in df.columns]
    
    if 'status' in df.columns:
        df_filtered = df[df['status'].astype(str).str.strip() != '']
    else:
        df_filtered = df

    # 검색창과 카테고리
    search_query = st.text_input("🔍 검색", placeholder="검색어를 입력하세요")
    categories = ["전체보기"] + list(df_filtered['category'].unique())
    selected_cat = st.pills("카테고리", categories, selection_mode="single")

    if selected_cat and selected_cat != "전체보기":
        df_filtered = df_filtered[df_filtered['category'] == selected_cat]
    
    if search_query:
        df_filtered = df_filtered[
            df_filtered['title'].str.contains(search_query, case=False) | 
            df_filtered['content'].str.contains(search_query, case=False)
        ]

    st.write("") 

    # 리스트 출력
    for index, row in df_filtered.iterrows():
        with st.container():
            c1, c2 = st.columns([3, 1])
            with c1:
                st.caption(f"🏷️ {row['category']}")
            with c2:
                if row['url']:
                    st.markdown(f"<div style='text-align:right;'><a href='{row['url']}'>원본영상 ></a></div>", unsafe_allow_html=True)
            
            st.subheader(row['title'])
            st.info(row['content'], icon="💡")

else:
    st.error("데이터를 불러오지 못했습니다.")
