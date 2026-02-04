import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
# viewer.py의 윗부분을 이걸로 교체하세요!

import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json

# ==========================================
# ☁️ 구글 시트 연결 (클라우드 호환 버전)
# ==========================================
def load_data():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    try:
        # 1. 스트림릿 클라우드 비밀 보관소(Secrets)에서 키 가져오기
        # (로컬과 클라우드 모두 작동하도록 처리)
        if "gcp_service_account" in st.secrets:
            key_dict = st.secrets["gcp_service_account"]
            creds = ServiceAccountCredentials.from_json_keyfile_dict(key_dict, scope)
        else:
            # 로컬 파일이 있으면 그걸 씀 (백업용)
            creds = ServiceAccountCredentials.from_json_keyfile_name('service_account.json', scope)
            
        client = gspread.authorize(creds)
        sheet = client.open("MyKnowledgeBase").sheet1 
        data = sheet.get_all_records()
        df = pd.DataFrame(data)
        return df
    except Exception as e:
        st.error(f"연결 오류: {e}")
        return None

# (이 아래 st.set_page_config... 부터는 기존 코드 그대로 두세요!)

# ==========================================
# 📱 메인 화면 (카드 뉴스 스타일)
# ==========================================
st.set_page_config(page_title="생활 꿀팁 모음집", page_icon="🍯", layout="centered")

# CSS로 더 예쁘게 꾸미기 (폰트, 여백 조절)
st.markdown("""
    <style>
    .stAlert { padding: 15px; border-radius: 10px; }
    div[data-testid="stContainer"] {
        background-color: #f9f9f9;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #ddd;
        margin-bottom: 20px;
    }
    a { text-decoration: none; color: #FF4B4B; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

st.title("🍯 생활 꿀팁 저장소")
st.caption("알아두면 쓸모 있는 알짜배기 지식들")
st.divider()

# 데이터 로딩
df = load_data()

if df is not None and not df.empty:
    # 컬럼 소문자 변환
    df.columns = [c.lower() for c in df.columns]
    
    # 'status' 필터링 (검수 완료된 것만 보기)
    if 'status' in df.columns:
        df_filtered = df[df['status'].astype(str).str.strip() != '']
    else:
        df_filtered = df

    # --- 🔍 검색 & 카테고리 ---
    col1, col2 = st.columns([1, 2])
    with col1:
        categories = ["전체"] + list(df_filtered['category'].unique())
        selected_cat = st.selectbox("📂 카테고리 선택", categories)
    with col2:
        search_query = st.text_input("🔍 검색 (제목, 내용)", "")

    # 필터 적용
    if selected_cat != "전체":
        df_filtered = df_filtered[df_filtered['category'] == selected_cat]
    
    if search_query:
        df_filtered = df_filtered[
            df_filtered['title'].str.contains(search_query, case=False) | 
            df_filtered['content'].str.contains(search_query, case=False)
        ]

    st.write("") # 여백
    st.markdown(f"총 **{len(df_filtered)}**개의 꿀팁을 찾았습니다.")
    st.write("") 

    # --- 🎨 카드 리스트 출력 ---
    for index, row in df_filtered.iterrows():
        # 컨테이너(박스) 안에 내용을 넣어서 카드처럼 보이게 함
        with st.container():
            # 1. 카테고리 뱃지
            st.caption(f"🏷️ {row['category']}")
            
            # 2. 제목 (크고 진하게)
            st.subheader(row['title'])
            
            # 3. 핵심 내용 (파란 박스 안에 깔끔하게)
            st.info(row['content'], icon="💡")
            
            # 4. 원본 링크 (작게 표시)
            if row['url']:
                st.markdown(f"👉 [원본 영상 보러가기]({row['url']})", unsafe_allow_html=True)

else:
    st.error("데이터를 불러오지 못했습니다. 시트 연결 상태를 확인해주세요.")