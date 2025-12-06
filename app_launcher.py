import streamlit as st
from modules.downloader import app_downloader
from modules.phylo import app_phylo
# 波形解析は既存のものをそのまま利用
from modules.waveform_ui import app_waveform_main

# --- メイン設定 ---
st.set_page_config(page_title="PhyloPipeline Suite Ultimate", layout="wide", page_icon="🧬")

# --- Global CSS Injection ---
st.markdown("""
<style>
    /* 全体のフォントと背景 */
    .stApp {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    }
    
    /* サイドバーのスタイル調整 */
    section[data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #e9ecef;
    }
    
    /* ボタンのスタイル強化 */
    .stButton button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* ヘッダー周りの余白調整 */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* カード風コンテナ */
    div.stExpander {
        background: #ffffff;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        border: 1px solid #e9ecef;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# --- サイドバーメニュー ---
with st.sidebar:
    st.title("🧬 PhyloPipeline")
    st.caption("Deep Bio-Analysis Suite")
    st.divider()

    app_mode = st.radio(
        "Navigation",
        ["Waveform Validator", "GenBank Downloader", "PhyloPipeline"],
        captions=["波形データの品質確認 & 解析", "配列データの検索 & 一括取得", "アラインメントから系統樹構築まで"],
        index=0
    )
    
    st.divider()
    st.info(f"Current Mode:\n**{app_mode}**")
    st.caption("v2.0.0 | Updated by AI Agent")

# --- モード切替 ---
if app_mode == "Waveform Validator":
    app_waveform_main()
elif app_mode == "GenBank Downloader":
    app_downloader()
elif app_mode == "PhyloPipeline":
    app_phylo()
