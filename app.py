import random

import plotly.graph_objects as go
import streamlit as st

from montyhall.game import DOORS, Game, simulate


st.set_page_config(page_title="몬티홀 게임쇼", page_icon="🚪", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(180deg, #10172a 0%, #151d32 100%); color: #f4f6fb; }
    h1, h2, h3, p, label { color: #f4f6fb !important; }
    .hero { text-align:center; padding: 1.4rem 0 .3rem; }
    .hero-title { font-size:2.8rem; font-weight:850; letter-spacing:-1px; }
    .hero-sub { color:#b8c2d9; font-size:1.05rem; }
    .door-card { min-height:190px; border:1px solid #35415d; border-radius:18px;
      background:linear-gradient(145deg,#26334f,#1b2540); padding:20px 12px;
      text-align:center; box-shadow:0 12px 30px #080d1a66; margin-bottom:10px; }
    .door-emoji { font-size:3.3rem; line-height:1.2; }
    .door-name { font-size:1.05rem; font-weight:700; margin-top:10px; }
    .door-note { color:#aab5cc; font-size:.86rem; margin-top:6px; }
    .result-box { text-align:center; border-radius:16px; padding:18px; background:#202c45; margin:12px 0; }
    .stButton>button { border-radius:12px; font-weight:700; min-height:2.8rem; }
    </style>
    <div class="hero">
      <div class="hero-title">🚪 몬티홀 게임쇼</div>
      <div class="hero-sub">문 하나를 고르고, 사회자의 염소 공개 후 선택을 유지하거나 바꿔 보세요.</div>
    </div>
    """,
    unsafe_allow_html=True,
)


def init_state() -> None:
    defaults = {
        "stage": "choose",
        "game": None,
        "rounds": 0,
        "stay_wins": 0,
        "switch_wins": 0,
        "player_rounds": 0,
        "player_wins": 0,
        "history": [{"round": 0, "stay": 0.0, "switch": 0.0}],
        "notice": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def record_results(rounds: int, stay_wins: int, switch_wins: int) -> None:
    st.session_state.rounds += rounds
    st.session_state.stay_wins += stay_wins
    st.session_state.switch_wins += switch_wins
    st.session_state.history.append(
        {
            "round": st.session_state.rounds,
            "stay": st.session_state.stay_wins / st.session_state.rounds,
            "switch": st.session_state.switch_wins / st.session_state.rounds,
        }
    )


def door_card(door: int, game: Game | None, reveal: bool, player_door: int | None) -> None:
    if reveal and game is not None:
        item = "🚗" if door == game.car_door else "🐐"
        label = "자동차!" if door == game.car_door else "염소"
        note = "당첨 자동차" if door == game.car_door else "염소"
    elif game is not None and door == game.opened_door and st.session_state.stage in ("decide", "result"):
        item, label, note = "🐐", "염소 공개", "사회자가 연 문"
    else:
        item = "🚪"
        label = "선택한 문" if door == player_door else "문을 선택하세요"
        note = "내 선택" if door == player_door else "아직 닫혀 있어요"
    st.markdown(
        f'<div class="door-card"><div class="door-emoji">{item}</div>'
        f'<div class="door-name">Door {door + 1} · {label}</div>'
        f'<div class="door-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


init_state()

with st.sidebar:
    st.subheader("📊 누적 통계")
    st.metric("전체 플레이", f"{st.session_state.rounds:,}회")
    stay_rate = st.session_state.stay_wins / st.session_state.rounds if st.session_state.rounds else 0
    switch_rate = st.session_state.switch_wins / st.session_state.rounds if st.session_state.rounds else 0
    st.metric("유지 전략 승률", f"{stay_rate:.1%}", delta=f"이론값 33.3% 대비 {(stay_rate - 1/3)*100:+.1f}%p" if st.session_state.rounds else None)
    st.metric("바꾸기 전략 승률", f"{switch_rate:.1%}", delta=f"이론값 66.7% 대비 {(switch_rate - 2/3)*100:+.1f}%p" if st.session_state.rounds else None)
    if st.session_state.player_rounds:
        actual_rate = st.session_state.player_wins / st.session_state.player_rounds
        st.metric("내 선택 승률", f"{actual_rate:.1%}", f'{st.session_state.player_wins}/{st.session_state.player_rounds}')
    st.caption("각 플레이에서 유지·바꾸기 전략을 모두 가상 적용해 공정하게 비교합니다.")

    st.divider()
    st.subheader("⚡ 자동 시뮬레이션")
    st.caption("자동 플레이는 사람의 게임 화면을 바꾸지 않고 통계에만 누적됩니다.")
    sim_cols = st.columns(2)
    if sim_cols[0].button("100회", use_container_width=True):
        result = simulate(100)
        record_results(result["rounds"], result["stay_wins"], result["switch_wins"])
        st.session_state.notice = "100회 시뮬레이션을 통계에 추가했습니다."
        st.rerun()
    if sim_cols[1].button("1,000회", use_container_width=True):
        result = simulate(1_000)
        record_results(result["rounds"], result["stay_wins"], result["switch_wins"])
        st.session_state.notice = "1,000회 시뮬레이션을 통계에 추가했습니다."
        st.rerun()
    if st.button("통계 초기화", use_container_width=True):
        for key in ("rounds", "stay_wins", "switch_wins", "player_rounds", "player_wins"):
            st.session_state[key] = 0
        st.session_state.history = [{"round": 0, "stay": 0.0, "switch": 0.0}]
        st.session_state.notice = "통계를 초기화했습니다."
        st.rerun()

if st.session_state.notice:
    st.info(st.session_state.notice)
    st.session_state.notice = ""

game: Game | None = st.session_state.game
player_door = game.player_door if game else None
reveal = st.session_state.stage == "result"

st.subheader("🎮 게임 플레이")
cols = st.columns(3, gap="medium")
for door in DOORS:
    with cols[door]:
        door_card(door, game, reveal, player_door)
        if st.session_state.stage == "choose":
            if st.button(f"Door {door + 1} 선택", key=f"choose-{door}", use_container_width=True):
                st.session_state.game = Game.new(car_door=random.choice(DOORS), player_door=door)
                st.session_state.stage = "decide"
                st.rerun()

if st.session_state.stage == "choose":
    st.info("세 문 중 하나를 선택하세요. 자동차 위치는 무작위로 정해져 있습니다.")
elif st.session_state.stage == "decide":
    game = st.session_state.game
    st.warning(f"사회자가 염소가 있는 Door {game.opened_door + 1}을 열었습니다. 지금 바꿀 수 있어요!")
    stay_col, switch_col = st.columns(2)
    if stay_col.button("🔒 선택 유지 (Stay)", type="primary", use_container_width=True):
        won = game.stay_wins
        record_results(1, int(game.stay_wins), int(game.switch_wins))
        st.session_state.player_rounds += 1
        st.session_state.player_wins += int(won)
        st.session_state.last_choice = "stay"
        st.session_state.stage = "result"
        st.rerun()
    if switch_col.button("🔀 다른 문으로 바꾸기 (Switch)", use_container_width=True):
        won = game.switch_wins
        record_results(1, int(game.stay_wins), int(game.switch_wins))
        st.session_state.player_rounds += 1
        st.session_state.player_wins += int(won)
        st.session_state.last_choice = "switch"
        st.session_state.stage = "result"
        st.rerun()
elif st.session_state.stage == "result":
    game = st.session_state.game
    chosen = game.player_door if st.session_state.last_choice == "stay" else game.switch_door
    won = chosen == game.car_door
    if won:
        st.markdown('<div class="result-box"><h2>🎉 정답! 자동차를 찾았습니다!</h2></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="result-box"><h2>🐐 아쉽네요! 이번엔 염소입니다.</h2></div>', unsafe_allow_html=True)
    st.write(f"내가 고른 최종 문: Door {chosen + 1} · 자동차는 Door {game.car_door + 1}에 있었습니다.")
    if st.button("다음 게임", type="primary", use_container_width=True):
        st.session_state.stage = "choose"
        st.session_state.game = None
        st.rerun()

st.divider()
st.subheader("📈 확률이 모이는 과정")
if st.session_state.rounds:
    history = st.session_state.history
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[h["round"] for h in history], y=[h["stay"] * 100 for h in history], mode="lines+markers", name="유지", line={"color": "#ffb454", "width": 3}))
    fig.add_trace(go.Scatter(x=[h["round"] for h in history], y=[h["switch"] * 100 for h in history], mode="lines+markers", name="바꾸기", line={"color": "#5dd6c0", "width": 3}))
    fig.add_hline(y=100 / 3, line_dash="dash", line_color="#ffb454", annotation_text="유지 이론값 33.3%")
    fig.add_hline(y=200 / 3, line_dash="dash", line_color="#5dd6c0", annotation_text="바꾸기 이론값 66.7%")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,22,38,.55)", height=400, margin={"l": 10, "r": 10, "t": 30, "b": 10}, xaxis_title="누적 플레이 횟수", yaxis_title="승률 (%)", yaxis={"range": [0, 100]}, legend={"orientation": "h", "y": 1.12})
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("게임을 플레이하거나 자동 시뮬레이션을 실행하면 승률 그래프가 표시됩니다.")

st.caption("몬티홀 이론: 처음 선택이 자동차일 확률은 1/3입니다. 사회자가 염소 문을 열어도 처음 선택이 빗나갔을 확률 2/3은 남은 문으로 모이므로, 바꾸면 승률이 약 66.7%입니다.")
