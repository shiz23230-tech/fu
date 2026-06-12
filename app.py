from __future__ import annotations

import base64
import zipfile
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent
ZIP_PATH = ROOT / "六一代码.zip"
EXTRACT_ROOT = ROOT / ".streamlit_assets"
PROJECT_ROOT = EXTRACT_ROOT / "六一代码" / "芙芙恋爱" / "芙芙恋爱"
IMAGE_DIR = PROJECT_ROOT / "image"

TITLE = "六一儿童节，可以给我买旺仔吗?"
NO_TEXTS = [
    "？你认真的嘛",
    "零花钱都给你",
    "要不再想想",
    "不许选这个",
    "我会很伤心",
]
IMAGE_BY_COUNT = {
    0: "4.gif",
    1: "1.gif",
    2: "5.gif",
    3: "7.gif",
    4: "3.gif",
}
CRYING_IMAGE = "6.gif"
SUCCESS_IMAGE = "8.gif"


def ensure_assets() -> None:
    if IMAGE_DIR.exists():
        return

    if not ZIP_PATH.exists():
        raise FileNotFoundError(f"找不到素材压缩包: {ZIP_PATH}")

    EXTRACT_ROOT.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH) as archive:
        archive.extractall(EXTRACT_ROOT)


@st.cache_data(show_spinner=False)
def image_as_data_uri(image_name: str) -> str:
    ensure_assets()
    image_path = IMAGE_DIR / image_name
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    suffix = image_path.suffix.lower().lstrip(".")
    mime = "image/webp" if suffix == "webp" else f"image/{suffix}"
    return f"data:{mime};base64,{encoded}"


def current_image(click_count: int) -> str:
    if click_count >= 5:
        return CRYING_IMAGE
    return IMAGE_BY_COUNT[click_count]


def current_no_text(click_count: int) -> str:
    if click_count <= 0:
        return "没钱！"
    index = min(click_count, len(NO_TEXTS)) - 1
    return NO_TEXTS[index]


def init_state() -> None:
    st.session_state.setdefault("click_count", 0)
    st.session_state.setdefault("accepted", False)


def inject_base_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: #f1d5da;
        }

        [data-testid="stAppViewContainer"] {
            background: #f1d5da;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            max-width: 760px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .main-card {
            text-align: center;
            transition: transform 0.3s ease;
        }

        .main-card img {
            width: min(220px, 55vw);
            border-radius: 16px;
        }

        .main-title {
            color: #68495b;
            font-size: clamp(1.5rem, 2.2vw, 2.1rem);
            font-weight: 700;
            margin: 1rem 0 1.5rem;
        }

        [data-testid="stHorizontalBlock"] {
            align-items: center;
        }

        [data-testid="stButton"] > button {
            border: none;
            border-radius: 12px;
            color: #ffffff;
            font-size: 1.15rem;
            font-weight: 700;
            min-height: 3.2rem;
            transition: all 0.3s ease;
        }

        [data-testid="stHorizontalBlock"] > div:nth-child(1) [data-testid="stButton"] > button {
            background: #d4818e;
        }

        [data-testid="stHorizontalBlock"] > div:nth-child(3) [data-testid="stButton"] > button {
            background: #6784b1;
        }

        [data-testid="stButton"] > button:hover {
            color: #ffffff;
            filter: brightness(1.05);
        }

        .yes-screen {
            min-height: 78vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            gap: 1rem;
        }

        .yes-screen h1 {
            color: #68495b;
            font-size: clamp(2rem, 5vw, 3rem);
            margin: 0;
        }

        .yes-screen img {
            width: min(320px, 72vw);
            border-radius: 18px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_main_screen() -> None:
    click_count = st.session_state.click_count
    move_up = click_count * 25
    image_uri = image_as_data_uri(current_image(click_count))

    st.markdown(
        f"""
        <div class="main-card" style="transform: translateY(-{move_up}px);">
            <img src="{image_uri}" alt="主图">
            <div class="main-title">{TITLE}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    yes_width = min(3 + click_count * 2, 14)
    spacer_width = min(1 + click_count, 6)
    no_width = 2

    yes_col, spacer_col, no_col = st.columns([yes_width, spacer_width, no_width])

    with yes_col:
        yes_clicked = st.button("买！", use_container_width=True)

    with spacer_col:
        st.write("")

    with no_col:
        no_clicked = st.button(current_no_text(click_count), use_container_width=True)

    if yes_clicked:
        st.session_state.accepted = True
        st.rerun()

    if no_clicked:
        st.session_state.click_count += 1
        st.rerun()


def render_success_screen() -> None:
    success_uri = image_as_data_uri(SUCCESS_IMAGE)
    st.markdown(
        f"""
        <div class="yes-screen">
            <h1>!!!最喜欢你!! ( &gt;᎑&lt;)♡︎ᐝ</h1>
            <img src="{success_uri}" alt="拥抱">
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title=TITLE, layout="centered")
    init_state()
    inject_base_styles()

    try:
        ensure_assets()
    except Exception as exc:  # pragma: no cover - fallback for runtime issues
        st.error(f"素材加载失败: {exc}")
        st.stop()

    if st.session_state.accepted:
        render_success_screen()
    else:
        render_main_screen()


if __name__ == "__main__":
    main()
