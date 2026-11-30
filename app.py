import streamlit as st
from openai import OpenAI
import requests

# 페이지 설정
st.set_page_config(page_title="Lyrics to Poster AI", page_icon="🎵", layout="centered")

st.title("🎵 Lyrics to Poster AI")
st.caption("노래 가사와 분위기를 분석해 나만의 감성 포스터를 디자인합니다.")

# 사이드바 설정
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("OpenAI API Key를 입력하세요", type="password")
    
    st.divider()
    st.subheader("🎨 포스터 스타일 선택")
    art_style = st.selectbox(
        "원하는 아트 스타일을 고르세요:",
        [
            "미니멀리스트 그래픽 포스터 (Minimalist Graphic Design)",
            "빈티지 LP 커버 & 레트로 필름 (Vintage Vinyl & Retro Film)",
            "몽환적인 수채화 & 일러스트 (Dreamy Watercolor Illustration)",
            "사이버펑크 & 네온 아트 (Cyberpunk Neon Art)",
            "감성적인 사진 & 시네마틱 스틸컷 (Cinematic Movie Still)"
        ]
    )
    
    aspect_ratio = st.radio(
        "포스터 비율:",
        ["세로형 포스터 (1024x1792)", "정사각형 앨범커버 (1024x1024)"]
    )
    size_option = "1024x1792" if "세로형" in aspect_ratio else "1024x1024"

# 메인 입력 영역
col1, col2 = st.columns(2)
with col1:
    song_title = st.text_input("곡 제목 (선택)", placeholder="예: 밤편지")
with col2:
    artist_name = st.text_input("아티스트 (선택)", placeholder="예: 아이유")

lyrics = st.text_area(
    "포스터로 만들고 싶은 가사를 입력하세요:",
    height=180,
    placeholder="이 밤 그날의 반딧불을 당신의 창 가까이 보낼게요..."
)

# 포스터 생성 버튼
if st.button("✨ 포스터 생성하기", type="primary", use_container_width=True):
    if not api_key:
        st.warning("👈 왼쪽 사이드바에 OpenAI API Key를 먼저 입력해 주세요!")
        st.stop()
    if not lyrics.strip():
        st.warning("가사를 입력해 주세요!")
        st.stop()

    client = OpenAI(api_key=api_key)

    # 1단계: GPT로 가사의 정서 분석 및 DALL-E용 영문 프롬프트 추출
    with st.spinner("1/2 단계: 가사의 감정과 색감을 분석해 포스터 콘셉트를 기획하는 중..."):
        analysis_prompt = f"""
        다음 노래 가사를 분석해서 어울리는 포스터 디자인 기획안을 작성해 주세요.
        - 곡 제목: {song_title if song_title else '미상'}
        - 아티스트: {artist_name if artist_name else '미상'}
        - 선택한 스타일: {art_style}
        - 가사:
        {lyrics}

        아래 형식에 맞춰 정확히 두 부분으로 나누어 답변하세요.
        [콘셉트 설명]
        (가사의 핵심 정서, 메인 컬러 팔레트, 시각적 모티프를 한국어로 3~4줄 요약)

        [IMAGE_PROMPT]
        (DALL-E 3에 입력할 상세한 영문 이미지 생성 프롬프트. 텍스트나 글자는 이미지에 넣지 말 것(no text, no typography, no words)을 명시하고, 구도·조명·질감·분위기를 예술적으로 묘사)
        """

        chat_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "당신은 세계적인 앨범 커버 및 공연 포스터 아트 디렉터입니다."},
                {"role": "user", "content": analysis_prompt}
            ]
        )
        full_reply = chat_response.choices[0].message.content

        if "[IMAGE_PROMPT]" in full_reply:
            parts = full_reply.split("[IMAGE_PROMPT]")
            concept_text = parts[0].replace("[콘셉트 설명]", "").strip()
            dalle_prompt = parts[1].strip()
        else:
            concept_text = full_reply
            dalle_prompt = f"An artistic poster design inspired by music lyrics, {art_style}, emotional atmosphere, no text, no words"

    st.success("포스터 기획 완료!")
    with st.expander("🎨 AI 아트 디렉터의 콘셉트 분석 보기", expanded=True):
        st.markdown(concept_text)

    # 2단계: DALL-E 3로 실제 포스터 이미지 생성
    with st.spinner("2/2 단계: 고화질 포스터 이미지를 그리는 중... (약 15~20초 소요)"):
        image_response = client.images.generate(
            model="dall-e-3",
            prompt=dalle_prompt,
            size=size_option,
            quality="standard",
            n=1,
        )
        image_url = image_response.data[0].url

    # 결과 출력 및 다운로드 버튼 제공
    st.subheader("🖼️ 완성된 포스터")
    st.image(image_url, caption=f"{song_title} - {artist_name}" if song_title else "Generated Lyric Poster", use_container_width=True)

    # 이미지 다운로드 기능
    img_data = requests.get(image_url).content
    st.download_button(
        label="📥 포스터 이미지 다운로드 (.png)",
        data=img_data,
        file_name="lyric_poster.png",
        mime="image/png",
        use_container_width=True
    )
