# Run with: py app_design.py
# Native Streamlit theme options, no HTML/CSS/JavaScript source.
import sys
import subprocess
import os

from streamlit.runtime.scriptrunner import get_script_run_ctx

if __name__ == "__main__" and os.environ.get("ODOSAEC_STREAMLIT") != "1" and get_script_run_ctx(suppress_warning=True) is None:
    env = os.environ.copy()
    env["ODOSAEC_STREAMLIT"] = "1"
    command = [sys.executable, "-m", "streamlit", "run", os.path.abspath(__file__),
               "--theme.base=light", "--theme.backgroundColor=#F7EFE3",
               "--theme.secondaryBackgroundColor=#FFFBF4",
               "--theme.textColor=#000000", "--theme.primaryColor=#32877D",
               "--theme.font=serif"]
    raise SystemExit(subprocess.call(command, env=env))

import streamlit as st
import re
import difflib
import unicodedata
import io
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont, ImageColor
from gtts import gTTS

# 1. Page settings
st.set_page_config(page_title="오도오색 | Five Regions, Five Voices", page_icon="🎨", layout="centered", initial_sidebar_state="collapsed")

# 2. Dialect data and search functions
raw = {
'제주도': '''어서 오세요|혼저 옵서|Welcome.|honjeo opseo|ホンジョ オプソ
반갑습니다|반갑수다|Nice to meet you.|bangapsuda|パンガプスダ
수고하셨습니다|폭삭 속았수다|Thank you for your hard work.|poksak sogatsuda|ポクサク ソガッスダ
뭐 하세요?|뭐 햄수과?|What are you doing?|mwo haemsugwa?|ムォ ヘムスグァ？
어디 가세요?|어디 감수과?|Where are you going?|eodi gamsugwa?|オディ カムスグァ？
왜 안 왔어요?|무사 안 왔수과?|Why didn't you come?|musa an watsugwa?|ムサ アン ワッスグァ？
많이 먹었어요?|하영 먹었수과?|Did you eat a lot?|hayeong meogeotsugwa?|ハヨン モゴッスグァ？
조금 있다가 와 주세요|호꼼 있당 와 줍서|Please come a little later.|hokkom itdang wa jupseo|ホッコム イッタン ワ チュプソ
있어요|있수다|There is. / I have it.|itsuda|イッスダ
없어요|엇수다|There isn't. / I don't have it.|eotsuda|オッスダ
부추|세우리|Garlic chives.|seuri|セウリ
바구니|구덕|Basket.|gudeok|クドク''',
'강원도': '''강릉이에요|강릉이래요|It's Gangneung.|gangneungiraeyo|カンヌンイレヨ
감자예요|감자래요|It's a potato.|gamjaraeyo|カムジャレヨ
책이에요|책이래요|It's a book.|chaegiraeyo|チェギレヨ
나무야|나무래|It's a tree.|namurae|ナムレ
이게 감자야|이게 감자래|This is a potato.|ige gamjarae|イゲ カムジャレ
부추|분추|Garlic chives.|bunchu|プンチュ
부침개|부치기|Korean pancake.|buchigi|プチギ
비탈|산삐알|Slope.|sanppial|サンッピアル''',
'경상도': '''뭐 해?|뭐 하노?|What are you doing?|mwo hano?|ムォ ハノ？
어디 가?|어데 가노?|Where are you going?|eode gano?|オデ カノ？
왜 그래?|와 그라노?|What's wrong?|wa geurano?|ワ グラノ？
밥 먹었어?|밥 묵었나?|Have you eaten?|bam mugeonna?|パム ムゴンナ？
정말?|진짜가?|Really?|jinjjaga?|チンチャガ？
뭐라고?|뭐라카노?|What did you say?|mworakano?|ムォラカノ？
그게 뭐야?|그기 뭐고?|What's that?|geugi mwogo?|クギ ムォゴ？
빨리 와|퍼뜩 온나|Come quickly.|peotteuk onna|ポットゥク オンナ
같이 가자|같이 가자|Let's go together.|gachi gaja|カチ カジャ
괜찮아|괘안타|It's okay.|gwaeanta|クェアンタ
아니야|아이다|No. / That's not it.|aida|アイダ
맞아|맞다|That's right.|matda|マッタ
모르겠어|모르겠다|I don't know.|moreugetda|モルゲッタ
맛있다|맛있네|It's delicious.|masinne|マシンネ
많이 먹어|마이 무라|Eat plenty.|mai mura|マイ ムラ
하지 마|하지 마라|Don't do that.|haji mara|ハジ マラ
어떻게 해?|우짜노?|What should I do?|ujjano?|ウッチャノ？
어떻게 된 거야?|우째 된 기고?|What happened?|ujjae doen gigo?|ウッチェ ドェン ギゴ？
어서 오세요|어서 오이소|Welcome.|eoseo oiso|オソ オイソ
안녕히 가세요|잘 가이소|Goodbye.|jal gaiso|チャル カイソ
부추|정구지|Garlic chives.|jeongguji|チョングジ
부침개|찌짐|Korean pancake.|jjijim|ッチジム''',
'전라도': '''뭐 해?|뭐 허냐?|What are you doing?|mwo heonya?|ムォ ホニャ？
어디 가?|어디 가냐?|Where are you going?|eodi ganya?|オディ カニャ？
왜 그래?|왜 그려?|What's wrong?|wae geuryeo?|ウェ グリョ？
밥 먹었어?|밥 묵었냐?|Have you eaten?|bam mugeonnya?|パム ムゴンニャ？
정말?|참말이여?|Really?|chammariyeo?|チャムマリヨ？
뭐라고?|뭐라고라?|What did you say?|mworagora?|ムォラゴラ？
그게 뭐야?|그게 뭐시여?|What's that?|geuge mwosiyeo?|クゲ ムォシヨ？
빨리 와|싸게 와|Come quickly.|ssage wa|ッサゲ ワ
같이 가자|같이 가자잉|Let's go together.|gachi gajaing|カチ カジャイン
괜찮아|괜찮당께|It's okay, I tell you.|gwaenchandang kke|クェンチャンダンッケ
아니야|아니여|No. / That's not it.|aniyeo|アニヨ
맞아|맞당께|That's right, I tell you.|matdang kke|マッタンッケ
모르겠어|모르겄어|I don't know.|moreugeosseo|モルゴッソ
맛있다|맛나네|It's delicious.|mannane|マンナネ
많이 먹어|많이 묵어|Eat plenty.|mani mugeo|マニ ムゴ
하지 마|허지 마|Don't do that.|heoji ma|ホジ マ
어떻게 해?|어쩐다냐?|What should I do?|eojjeondanya?|オッチョンダニャ？
어서 오세요|어서 오쇼|Welcome.|eoseo osyo|オソ オショ
기다려|기둘려|Wait.|gidullyeo|キドゥルリョ
지금 뭐 해?|시방 뭐 허냐?|What are you doing now?|sibang mwo heonya?|シバン ムォ ホニャ？
부추|솔|Garlic chives.|sol|ソル
부침개|부칭개|Korean pancake.|buchinggae|プチンゲ''',
'충청도': '''뭐 해요?|뭐 해유?|What are you doing?|mwo haeyu?|ムォ ヘユ？
어디 가요?|어디 가유?|Where are you going?|eodi gayu?|オディ カユ？
왜 그래요?|왜 그래유?|What's wrong?|wae geuraeyu?|ウェ グレユ？
밥 먹었어요?|밥 먹었슈?|Have you eaten?|bam meogeotssyu?|パム モゴッシュ？
정말이에요?|참말이에유?|Really?|chammariye yu?|チャムマリエユ？
그게 뭐예요?|그게 뭐여유?|What's that?|geuge mwoyeo yu?|クゲ ムォヨユ？
빨리 와요|얼른 와유|Come quickly.|eolleun wayu|オルルン ワユ
같이 가요|같이 가유|Let's go together.|gachi gayu|カチ カユ
괜찮아요|괜찮아유|It's okay.|gwaenchana yu|クェンチャナユ
아니에요|아니에유|No. / That's not it.|anieyu|アニエユ
맞아요|맞아유|That's right.|majayu|マジャユ
모르겠어요|모르겠슈|I don't know.|moreugetssyu|モルゲッシュ
맛있어요|맛있어유|It's delicious.|masisseoyu|マシッソユ
많이 먹어요|많이 먹어유|Eat plenty.|mani meogeoyu|マニ モゴユ
하지 마요|하지 마유|Don't do that.|haji mayu|ハジ マユ
그렇지요?|그렇쥬?|Right?|geureochyu?|クロチュ？
뭐라고요?|뭐라구유?|What did you say?|mworaguyu?|ムォラグユ？
잘 지내요|잘 지내유|Take care. / I'm doing well.|jal jinaeyu|チャル チネユ
어서 오세요|어서 와유|Welcome.|eoseo wayu|オソ ワユ
안녕히 가세요|잘 가유|Goodbye.|jal gayu|チャル カユ
부추|졸|Garlic chives.|jol|チョル
부침개|적|Korean pancake.|jeok|チョク'''
}
regions = {'제주도':'Jeju','강원도':'Gangwon','경상도':'Gyeongsang','전라도':'Jeolla','충청도':'Chungcheong'}
# 3. Convert each line into a dictionary for searching.
data = []
for area, lines in raw.items():
    for line in lines.splitlines():
        standard, local, english, roman, kana = line.split('|')
        data.append(dict(region=area, standard=standard, local=local, english=english, roman=roman, kana=kana))

# 4. Ignore spaces and punctuation.
def normalize(text):
    return re.sub(r'[\s.,?!~…。、！？]', '', unicodedata.normalize('NFC', text))
# 4-1. 반말, 존댓말 및 유사 표현 그룹

alias_groups = [
    ("뭐 해?", "뭐 해요?", "뭐 하세요?",
     "뭐 하고 있어?", "뭐 하고 있어요?"),

    ("어디 가?", "어디 가요?", "어디 가세요?"),
    ("왜 그래?", "왜 그래요?"),
    ("밥 먹었어?", "밥 먹었어요?", "밥 먹었니?"),
    ("정말?", "정말이에요?", "진짜?", "진짜예요?"),
    ("뭐라고?", "뭐라고요?"),
    ("그게 뭐야?", "그게 뭐예요?"),
    ("빨리 와", "빨리 와요"),
    ("같이 가자", "같이 가요"),
    ("괜찮아", "괜찮아요"),
    ("아니야", "아니에요"),
    ("맞아", "맞아요"),
    ("모르겠어", "모르겠어요"),
    ("맛있다", "맛있어요", "맛있어"),
    ("많이 먹어", "많이 먹어요"),
    ("하지 마", "하지 마요"),
    ("어떻게 해?", "어떻게 해요?", "어떡해?")
]

aliases = {}

for group in alias_groups:
    keys = {normalize(word) for word in group}

    for key in keys:
        aliases[key] = keys


def search_keys(item, mode):
    standard = normalize(item["standard"])
    local = normalize(item["local"])
    keys = set()

    if mode != "Dialect → Standard Korean":
        keys.update(aliases.get(standard, {standard}))

    if mode != "Standard Korean → Dialect":
        keys.add(local)

    return keys
# 3. Japanese meanings (contextual translations)
japanese = {
    "Welcome.": "いらっしゃいませ。",
    "Nice to meet you.": "お会いできてうれしいです。",
    "Thank you for your hard work.": "お疲れさまでした。",
    "What are you doing?": "何してるの？",
    "Where are you going?": "どこへ行くの？",
    "Why didn't you come?": "どうして来なかったの？",
    "Did you eat a lot?": "たくさん食べた？",
    "Please come a little later.": "少し後で来てください。",
    "There is. / I have it.": "あります。／持っています。",
    "There isn't. / I don't have it.": "ありません。／持っていません。",
    "Garlic chives.": "ニラ",
    "Basket.": "かご",
    "It's Gangneung.": "江陵です。",
    "It's a potato.": "ジャガイモです。",
    "It's a book.": "本です。",
    "It's a tree.": "木だよ。",
    "This is a potato.": "これはジャガイモだよ。",
    "Korean pancake.": "チヂミ",
    "Slope.": "坂",
    "What's wrong?": "どうしたの？",
    "Have you eaten?": "ご飯食べた？",
    "Really?": "本当？",
    "What did you say?": "何て言ったの？",
    "What's that?": "それ何？",
    "Come quickly.": "早く来て。",
    "Let's go together.": "一緒に行こう。",
    "It's okay.": "大丈夫。",
    "No. / That's not it.": "違うよ。",
    "That's right.": "そうだよ。",
    "I don't know.": "分からない。",
    "It's delicious.": "おいしい。",
    "Eat plenty.": "たくさん食べて。",
    "Don't do that.": "やめて。",
    "What should I do?": "どうしよう？",
    "What happened?": "何があったの？",
    "Goodbye.": "さようなら。",
    "It's okay, I tell you.": "大丈夫だって。",
    "That's right, I tell you.": "そうだってば。",
    "Wait.": "待って。",
    "What are you doing now?": "今何してるの？",
    "Right?": "そうでしょ？",
    "Take care. / I'm doing well.": "元気でね。／元気です。"
}

# 4. Exact, partial and similar search
def find_matches(sentence, mode, region):
    query = normalize(sentence)
    pool = [item for item in data if region == "All regions" or item["region"] == region]
    if not query:
        return "empty", []
    matches = [item for item in pool if query in search_keys(item, mode)]
    if matches:
        return "exact", matches
    matches = [item for item in pool if any(query in key for key in search_keys(item, mode))][:10]
    if matches:
        return "partial", matches
    choices = sorted({key for item in pool for key in search_keys(item, mode)})
    similar = difflib.get_close_matches(query, choices, n=5, cutoff=0.6)
    matches = [item for item in pool if any(key in similar for key in search_keys(item, mode))]
    return ("similar" if matches else "none"), matches

# 5. Audio: standard Korean TTS, not authentic regional intonation
@st.cache_data(show_spinner=False)
def make_audio(text):
    buffer = io.BytesIO()
    gTTS(text=text, lang="ko").write_to_fp(buffer)
    return buffer.getvalue()

# 6. Design: Python draws the seal, title and circular motifs.
PAPER = "#F7EFE3"
COLORS = {"제주도": "#D9A85F", "강원도": "#6E9A8B", "경상도": "#6093B5", "전라도": "#D95D49", "충청도": "#A88FB5"}
PASTELS = {"제주도": "#E7CDA6", "강원도": "#B1CBBF", "경상도": "#B0CBDD", "전라도": "#EAB0A1", "충청도": "#D2C2DD"}


def korean_font(size):
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    candidates = [windows / "batang.ttc", windows / "malgun.ttf",
                  Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"),
                  Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return None


def header_image():
    font = korean_font(86)
    if font is None:
        return None
    image = Image.new("RGBA", (1400, 340), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((652, 12, 748, 90), radius=5, fill="#D95D49")
    draw.text((700, 51), "五色", font=korean_font(42), fill="white", anchor="mm")
    draw.text((700, 165), "오도오색 五道五色", font=font, fill="black", anchor="mm")
    draw.text((700, 265), "Five Regions, Five Voices.", font=korean_font(47), fill="black", anchor="mm")
    return image


def region_image(area, selected=False):
    # Draw a repeating wave pattern and clip it to a circle.
    size = 300
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((17, 17, 283, 283), fill=255)
    tile = Image.new("RGB", (size, size), PASTELS[area])
    draw = ImageDraw.Draw(tile)
    base = ImageColor.getrgb(PASTELS[area])
    line = tuple(round(c * .82 + 255 * .18) for c in base)
    for y in range(-40, 350, 32):
        for x in range(-64, 365, 64):
            cx = x + (32 if (y // 32) % 2 else 0)
            for r in (8, 16, 24, 32):
                draw.arc((cx-r, y-r, cx+r, y+r), 180, 360, fill=line, width=2)
    image.paste(tile, (0, 0), mask)
    draw = ImageDraw.Draw(image)
    if selected:
        draw.ellipse((7, 7, 293, 293), outline=COLORS[area], width=4)
    font = korean_font(49)
    if font is not None:
        draw.text((150, 150), area, font=font, fill="black", anchor="mm")
    return image


# 7. Results and native Streamlit search controls

def flat_region_dot(area):
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse((4, 4, 59, 59), fill=COLORS[area])
    return image.resize((18, 18), Image.Resampling.LANCZOS)


def show_region_label(area):
    dot, label = st.columns([1, 30], gap="small", vertical_alignment="center")
    with dot:
        st.image(flat_region_dot(area), width=18)
    with label:
        st.write(f"{area} · {regions[area]}")


def show_result(item):
    with st.container(border=True):
        area = item["region"]
        show_region_label(area)
        st.markdown(f'**{item["local"]}**  [{item["roman"]} / {item["kana"]}]')
        st.write(item["standard"])
        st.markdown(f'> {item["english"]}  \n> {japanese[item["english"]]}')
        index = data.index(item)
        if st.button("🔊 Listen", key=f"audio_{index}"):
            try:
                st.audio(make_audio(item["local"]), format="audio/mp3")
            except Exception:
                st.warning("Audio unavailable. Please check your internet connection.")


st.sidebar.title("五色 · Settings")
mode = st.sidebar.radio("Translation direction · 번역 방향", ["Auto detect · 자동 검색", "Dialect → Standard Korean", "Standard Korean → Dialect"])
st.sidebar.caption("Select a region or search all regions.")
region = st.sidebar.selectbox("Region · 지역", ["All regions"] + list(regions))

header = header_image()
if header is not None:
    st.image(header, use_container_width=True)
else:
    st.title("五色 · 오도오색 五道五色")
    st.subheader("Five Regions, Five Voices.")
# Center the short introductory text with native columns.
left, middle, right = st.columns([1, 5, 1])
with middle:
    st.write("One language, many colors.")
    st.write("Explore the beauty of Korean dialects. Discover everyday expressions from five regions of Korea.")

columns = st.columns(5)
for col, area in zip(columns, regions):
    with col:
        st.image(region_image(area, region == area), use_container_width=True)

with st.form("search_form", border=False):
    st.write("Enter Standard Korean or dialect")
    entry, action = st.columns([5, 1.4])
    with entry:
        sentence = st.text_input("표준어 또는 사투리 입력", value="우짜노?", label_visibility="collapsed")
    with action:
        submitted = st.form_submit_button("번역하기", type="primary", use_container_width=True)

if submitted or "saved_query" not in st.session_state:
    st.session_state.saved_query = sentence
status, matches = find_matches(st.session_state.saved_query, mode, region)
if status == "empty":
    st.warning("Please enter an expression.")
elif status == "none":
    st.info("No related expressions found.")
else:
    if status != "exact":
        st.subheader({"partial": "Related expressions", "similar": "Did you mean...?"}[status])
    for item in matches:
        show_result(item)

# 8. Phrasebook
with st.expander("Explore the phrasebook · 등록된 표현 보기"):
    for area, name in regions.items():
        if region == "All regions" or region == area:
            show_region_label(area)
            st.table([{"Standard Korean": i["standard"], "Dialect": i["local"], "English": i["english"], "日本語": japanese[i["english"]], "Roman letters": i["roman"], "カタカナ": i["kana"]} for i in data if i["region"] == area])
st.divider()
st.caption(f"{len(data)} entries across five regions · 방언 데이터 {len(data)}개")
st.caption("Educational prototype. Dialect usage varies by locality and generation. Pronunciation guides are approximate. Audio uses Korean TTS and does not reproduce regional pitch or intonation.")
