import streamlit as st
from supabase import create_client, Client

# --- Supabase接続設定 ---
# Streamlit CloudのSecretsから情報を読み込みます
try:
    url: str = st.secrets["SUPABASE_URL"]
    key: str = st.secrets["SUPABASE_KEY"]
    supabase: Client = create_client(url, key)
except Exception:
    st.error("Supabaseの接続情報(Secrets)が設定されていません。")

# --- 設定とクイズデータ ---
st.set_page_config(page_title="高校物理公式クイズ", layout="centered")

if 'questions' not in st.session_state:
    st.session_state.questions = [
        {"id": 1, "q": "重力加速度 $g$ の値はおよそいくら？", "a": "9.8", "unit": "m/s^2"},
        {"id": 2, "q": "オームの法則の式は？", "a": "V=RI", "unit": ""},
        {"id": 3, "q": "運動方程式の基本形は？", "a": "F=ma", "unit": ""},
        {"id": 4, "q": "密度を $\\rho$、体積を $V$ としたとき、浮力の大きさは？", "a": "ρVg", "unit": "N"},
        {"id": 5, "q": "理想気体の状態方程式は？", "a": "PV=nRT", "unit": ""},
    ]

# --- セッション状態の初期化 ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_idx' not in st.session_state:
    st.session_state.current_idx = 0
if 'quiz_finished' not in st.session_state:
    st.session_state.quiz_finished = False

# --- Supabase用関数 ---
def save_score(name, score):
    """スコアをSupabaseのquiz_resultsテーブルに保存"""
    data = {"name": name, "score": score}
    supabase.table("quiz_results").insert(data).execute()

def get_ranking():
    """ランキングをスコア順に取得"""
    response = supabase.table("quiz_results").select("name, score").order("score", desc=True).limit(10).execute()
    return response.data

# --- メインUI ---
st.title("🚀 高校物理 公式クイズ")

active_questions = st.session_state.questions

# クイズ進行中の画面
if st.session_state.current_idx < len(active_questions) and not st.session_state.quiz_finished:
    q_data = active_questions[st.session_state.current_idx]
    st.subheader(f"問題 {st.session_state.current_idx + 1}")
    st.write(q_data['q'])

    with st.form(key=f"quiz_form_{st.session_state.current_idx}"):
        user_answer = st.text_input("答えを入力してください", key=f"input_{st.session_state.current_idx}")
        submit = st.form_submit_button("回答する")

        if submit:
            is_correct = (user_answer.strip().lower() == q_data['a'].lower())
            st.session_state.history.append({"is_correct": is_correct})
            
            if is_correct:
                st.success("正解！")
            else:
                st.error(f"不正解... 答えは {q_data['a']} です。")
            st.info("下のボタンを押して次の問題へ進んでください。")

    if st.button("次の問題へ ➡️"):
        st.session_state.current_idx += 1
        if st.session_state.current_idx >= len(active_questions):
            st.session_state.quiz_finished = True
        st.rerun()

# クイズ終了後の画面
elif st.session_state.quiz_finished:
    st.balloons()
    st.header("🏁 全問終了！")
    final_score = sum(1 for h in st.session_state.history if h['is_correct'])
    st.write(f"あなたの最終スコア: **{final_score} / {len(active_questions)}**")

    # 名前入力と保存
    st.write("名前を登録してランキングに参加しよう！")
    user_name = st.text_input("ニックネーム", placeholder="例：物理マスター")
    
    if st.button("スコアを保存してランキングを見る"):
        if user_name:
            try:
                save_score(user_name, final_score)
                st.success(f"{user_name}さんのスコアを保存しました！")
            except Exception as e:
                st.error(f"保存に失敗しました: {e}")
        else:
            st.warning("名前を入力してください。")

    if st.button("最初から解き直す"):
        st.session_state.history = []
        st.session_state.current_idx = 0
        st.session_state.quiz_finished = False
        st.rerun()

# --- ランキング表示セクション ---
st.divider()
st.subheader("🏆 全国のランキング (Top 10)")
try:
    ranking_data = get_ranking()
    if ranking_data:
        # 見やすくするためにデータフレーム形式で表示
        st.table(ranking_data)
    else:
        st.caption("まだ記録がありません。最初の挑戦者になろう！")
except Exception:
    st.caption("ランキングは現在表示できません（接続設定を確認してください）")