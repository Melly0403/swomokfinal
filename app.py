import time
import streamlit as st
import streamlit.components.v1 as components
from omok_utils import *

st.set_page_config(page_title='오목', layout='wide')

st.markdown("""
<style>
@media (max-width: 640px) {
    div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 2px !important; }
    div[data-testid="stHorizontalBlock"] > div { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
    div[data-testid="stHorizontalBlock"] button { padding: 0 !important; min-height: 1.6rem !important; }
    div[data-testid="stVerticalBlock"] { gap: 3px !important; }
}
</style>
""", unsafe_allow_html=True)

MARK = {BLACK: '●', WHITE: '○', EMPTY: '\u3000'}
LIMIT_SEC = 30
MODE_STANDARD = '표준 (흑 3-3 금지)'
MODE_FREE = '자유오목 (3-3 없음)'


def reset_turn_timer():
    st.session_state.turn_start = time.time()


def is_forbidden(board, stone, r, c, mode):
    if mode != MODE_STANDARD or stone != BLACK or not can_place(board, r, c):
        return False
    board[r][c] = BLACK
    forbidden = is_double_three(board, r, c)
    board[r][c] = EMPTY
    return forbidden


def new_game(first, mode):
    st.session_state.board = make_board()
    st.session_state.stone = first
    st.session_state.mode = mode
    st.session_state.result = ''
    st.session_state.msg = ''
    st.session_state.history = []
    reset_turn_timer()
    st.session_state.page = 'play'


def go_start():
    st.session_state.page = 'start'


def go_home():
    st.session_state.wins = {BLACK: 0, WHITE: 0}
    st.session_state.mode = MODE_STANDARD
    st.session_state.page = 'start'


def undo():
    if st.session_state.history:
        r, c = st.session_state.history.pop()
        stone = st.session_state.board[r][c]
        st.session_state.board[r][c] = EMPTY
        if stone in (BLACK, WHITE):
            st.session_state.stone = stone
        st.session_state.result = ''
        st.session_state.msg = ''
        reset_turn_timer()


if 'page' not in st.session_state:
    go_home()

st.title('● 오목 ○')

if st.session_state.page == 'start':
    first = st.radio('먼저 둘 돌을 고르세요', [BLACK, WHITE], horizontal=True)
    mode = st.radio('게임 모드를 고르세요', [MODE_STANDARD, MODE_FREE], horizontal=True)
    if st.button('게임 시작', type='primary'):
        new_game(first, mode)
        st.rerun()
else:
    board = st.session_state.board
    done = st.session_state.result != ''
    history = st.session_state.history
    last = history[-1] if history else None
    mode = st.session_state.get('mode', MODE_STANDARD)

    st.caption(f'현재 모드 : {mode}')

    elapsed = int(time.time() - st.session_state.turn_start)
    rem = max(0, LIMIT_SEC - elapsed)
    turn_id = f"{st.session_state.stone}_{len(history)}_{int(st.session_state.turn_start * 1000)}"

    with st.expander(f'착수 기록 (총 {len(history)}수)', expanded=False):
        if not history:
            st.caption('아직 착수한 기록이 없습니다.')
        else:
            for idx, (hr, hc) in enumerate(history, start=1):
                h_stone = board[hr][hc]
                mark = MARK.get(h_stone, h_stone)
                st.write(f'{idx}수 · {mark} ({hr}, {hc})')

    if not done:
        st.write(f'**{MARK[st.session_state.stone]} {st.session_state.stone} 차례**입니다.')
        components.html(
            f"""
            <div style="font-family: sans-serif; font-size: 16px; font-weight: 600; color: {'#d93829' if rem <= 5 else '#1f2937'};">
                남은 시간: <span id="sec_{turn_id}">{rem}</span>초
            </div>
            <script>
                (function() {{
                    let left = {rem};
                    const el = document.getElementById("sec_{turn_id}");
                    const timer = setInterval(() => {{
                        left = Math.max(0, left - 1);
                        if (el) el.textContent = left;
                        if (left <= 0) clearInterval(timer);
                    }}, 1000);
                }})();
            </script>
            """,
            height=36,
        )
        if rem == 0:
            st.error('제한 시간이 초과되었습니다! 차례를 넘기거나 새 게임을 시작하세요.')
            if st.button('시간 초과로 차례 넘기기'):
                st.session_state.stone = next_turn(st.session_state.stone)
                st.session_state.msg = ''
                reset_turn_timer()
                st.rerun()

    if last:
        lr, lc = last
        st.caption(f'마지막 수 : {board[lr][lc]} ({lr}, {lc}) · 총 {len(history)}수')

    if st.session_state.msg:
        st.warning(st.session_state.msg)

    for r in range(SIZE):
        cols = st.columns(SIZE, gap='small')
        for c in range(SIZE):
            is_last = (r, c) == last
            banned = (not done) and board[r][c] == EMPTY and is_forbidden(board, st.session_state.stone, r, c, mode)
            label = 'X' if banned else MARK[board[r][c]]
            clicked = cols[c].button(
                label,
                key=f'{r}-{c}',
                type='primary' if is_last else 'secondary',
                use_container_width=True,
            )
            if clicked and not done and rem > 0 and board[r][c] == EMPTY:
                if banned:
                    st.session_state.msg = '표준 모드에서는 흑 3-3 금지 자리(X)입니다. 다른 곳에 두세요.'
                else:
                    stone = st.session_state.stone
                    board[r][c] = stone
                    history.append((r, c))
                    st.session_state.msg = ''

                    if is_win(board, r, c):
                        st.session_state.result = stone
                        st.session_state.wins[stone] += 1
                    elif is_full(board):
                        st.session_state.result = '무승부'
                    else:
                        st.session_state.stone = next_turn(stone)
                        reset_turn_timer()
                st.rerun()

    if st.session_state.result == '무승부':
        st.info('무승부입니다.')
    elif done:
        st.success(f'{st.session_state.result}이 이겼습니다!')

    c1, c2, c3 = st.columns(3)
    c1.button('무르기', on_click=undo, disabled=done or not history, use_container_width=True)
    c2.button('새 게임', on_click=go_start, use_container_width=True)
    c3.button('처음으로 돌아가기', on_click=go_home, use_container_width=True)

wins = st.session_state.wins
st.subheader(f'전적 : 흑 {wins[BLACK]}승, 백 {wins[WHITE]}승')
st.markdown("""
**게임 규칙**
- 15×15 판에 흑과 백이 번갈아 한 개씩 돌을 놓는다.
- 가로·세로·대각선으로 5개를 먼저 이으면 승리한다.
- **모드 선택** : 시작 화면에서 **표준 (흑 3-3 금지)** 또는 **자유오목 (3-3 없음)**을 고른다.
- **표준 3-3 규칙** : 흑 차례에는 3-3 금지 자리에 `X`가 표시되며 둘 수 없고, 백은 제한이 없다. (자유오목은 흑·백 모두 3-3 제한 없음)
- **한 수당 제한 시간(30초)** : 시간이 다 되면 착수할 수 없으며 차례를 넘겨야 한다.
- **[무르기]** : 직전 한 수를 되돌리고 해당 차례로 돌아간다.
- **[새 게임]** : 전적은 그대로, 먼저 둘 돌과 모드를 다시 고른다.
- **[처음으로 돌아가기]** : 전적을 0승부터 다시 시작한다.
""")