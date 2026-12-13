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
from streamlit_image_coordinates import streamlit_image_coordinates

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
# 같은 의미를 가진 지역별 방언 변형
variant_raw = {
    "제주도": """뭐 해?|뭐 햄시니?|What are you doing?|mwo haemsini?|ムォ ヘムシニ？
어디 가?|어디 감시니?|Where are you going?|eodi gamsini?|オディ カムシニ？
왜 그래?|무사 경 허니?|What's wrong?|musa gyeong heoni?|ムサ キョン ホニ？
밥 먹었어?|밥 먹언?|Have you eaten?|bam meogeon?|パム モゴン？
어떻게 해?|어떵 허민 되코?|What should I do?|eotteong heomin doeko?|オットン ホミン ドェコ？
어서 오세요|혼저 옵서예|Welcome.|honjeo opseoye|ホンジョ オプソイェ
안녕히 가세요|잘 갑서예|Goodbye.|jal gapseoye|チャル カプソイェ
고맙습니다|고맙수다예|Thank you.|gomapsudaye|コマプスダイェ""",

    "강원도": """뭐 해?|뭐 하우?|What are you doing?|mwo hau?|ムォ ハウ？
뭐 해?|뭐 하오?|What are you doing?|mwo hao?|ムォ ハオ？
어디 가?|어디 가우?|Where are you going?|eodi gau?|オディ カウ？
밥 먹었어?|밥 먹었수?|Have you eaten?|bam meogeotsu?|パム モゴッス？
왜 그래?|왜 그러우?|What's wrong?|wae geureou?|ウェ クロウ？
얼마예요?|얼매우?|How much is it?|eolmaeu?|オルメウ？
어떻게 해?|우떠 해?|What should I do?|utteo hae?|ウット ヘ？
옥수수|옥시기|Corn.|oksigi|オクシギ
배추|배차|Chinese cabbage.|ba echa|ペチャ
복숭아|복상|Peach.|boksang|ポクサン""",

    "경상도": """뭐 해?|뭐 하냐?|What are you doing?|mwo hanya?|ムォ ハニャ？
뭐 해?|뭐 하는 기고?|What are you doing?|mwo haneun gigo?|ムォ ハヌン ギゴ？
뭐 해?|뭐 하십니꺼?|What are you doing?|mwo hasimnikkeo?|ムォ ハシムニッコ？
어디 가?|어데 가는데?|Where are you going?|eode ganeunde?|オデ カヌンデ？
어디 가?|어데 가십니꺼?|Where are you going?|eode gasimnikkeo?|オデ カシムニッコ？
왜 그래?|와 그라는데?|What's wrong?|wa geuraneunde?|ワ グラヌンデ？
밥 먹었어?|밥 묵었나예?|Have you eaten?|bam mugeonnaye?|パム ムゴンナイェ？
정말?|참말이가?|Really?|chammariga?|チャムマリガ？
괜찮아|괘안나?|Are you okay?|gwaeanna?|クェアンナ？
괜찮아요|괘안심더|It's okay.|gwaeansimdeo|クェアンシムド
어떻게 해?|우짜지?|What should I do?|ujjaji?|ウッチャジ？
어떻게 해?|우째야 되노?|What should I do?|ujjaeya doeno?|ウッチェヤ ドェノ？
하지 마|하지 마이소|Don't do that.|haji maiso|ハジ マイソ
기다려|기다리이소|Wait.|gidariiso|キダリイソ""",

    "전라도": """뭐 해?|뭣 한디?|What are you doing?|mwot handi?|ムォッ ハンディ？
뭐 해?|뭐 허는디?|What are you doing?|mwo heoneundi?|ムォ ホヌンディ？
뭐 해?|뭐 허요?|What are you doing?|mwo heoyo?|ムォ ホヨ？
어디 가?|어디 간디?|Where are you going?|eodi gandi?|オディ カンディ？
왜 그래?|왜 그런디?|What's wrong?|wae geureondi?|ウェ クロンディ？
밥 먹었어?|밥 묵었는가?|Have you eaten?|bam mugeonneunga?|パム ムゴンヌンガ？
정말?|참말이여라?|Really?|chammariyeora?|チャムマリヨラ？
괜찮아|괜찮제|It's okay.|gwaenchanje|クェンチャンジェ
괜찮아요|괜찮아라|It's okay.|gwaenchanara|クェンチャナラ
어떻게 해?|어쩐다냐?|What should I do?|eojjeondanya?|オッチョンダニャ？
하지 마|허지 말어|Don't do that.|heoji mareo|ホジ マロ
기다려|쪼까 기둘려|Wait.|jjokka gidullyeo|ッチョッカ キドゥルリョ""",

    "충청도": """뭐 해?|뭣 하는겨?|What are you doing?|mwot haneungyeo?|ムォッ ハヌンギョ？
뭐 해?|뭐 하는겨?|What are you doing?|mwo haneungyeo?|ムォ ハヌンギョ？
뭐 해?|뭐 하슈?|What are you doing?|mwo hasyu?|ムォ ハシュ？
뭐 해?|뭐 하는 거유?|What are you doing?|mwo haneun geoyu?|ムォ ハヌン ゴユ？
어디 가?|어디 가는겨?|Where are you going?|eodi ganeungyeo?|オディ カヌンギョ？
어디 가?|어디 가슈?|Where are you going?|eodi gasyu?|オディ カシュ？
왜 그래?|왜 그러는겨?|What's wrong?|wae geureoneungyeo?|ウェ クロヌンギョ？
왜 그래?|왜 그러슈?|What's wrong?|wae geureosyu?|ウェ クロシュ？
밥 먹었어?|밥 먹었는겨?|Have you eaten?|bam meogeonneungyeo?|パム モゴンヌンギョ？
정말?|참말인겨?|Really?|chammaringyeo?|チャムマリンギョ？
괜찮아요|괜찮어유|It's okay.|gwaenchaneoyu|クェンチャノユ
모르겠어요|모르겠어유|I don't know.|moreugesseoyu|モルゲッソユ
어떻게 해?|어쩌는겨?|What should I do?|eojjeoneungyeo?|オッチョヌンギョ？
맞아요|맞는겨|That's right.|manneungyeo|マンヌンギョ
아니에요|아녀유|No. / That's not it.|anyeoyu|アニョユ
기다려요|기다리슈|Wait.|gidarisyu|キダリシュ
하지 마요|하지 마슈|Don't do that.|haji masyu|ハジ マシュ"""
}

# 중복을 제외하고 기존 데이터에 추가
for area, lines in variant_raw.items():
    existing = {
        (line.split("|")[0], line.split("|")[1])
        for line in raw[area].splitlines()
    }

    for line in lines.splitlines():
        parts = line.split("|")
        pair = (parts[0], parts[1])

        if pair not in existing:
            raw[area] += "\n" + line
            existing.add(pair)
data = []
# 추가 방언 데이터
extra_raw = {
    "제주도": """안녕하세요|안녕허우꽈?|Hello.|annyeongheoukkwa?|アンニョンホウックァ？
고맙습니다|고맙수다|Thank you.|gomapsuda|コマプスダ
미안합니다|미안하우다|I'm sorry.|mianhauda|ミアンハウダ
안녕히 가세요|잘 갑서|Goodbye.|jal gapseo|チャル カプソ
사랑해|소랑해|I love you.|soranghae|ソランヘ
맛있어요|맛 좋수다|It's delicious.|mat josuda|マッ チョスダ
왜요?|무사꽝?|Why?|musakkwang?|ムサックァン？
누구세요?|누게꽈?|Who is it?|nugekkwa?|ヌゲックァ？
누구 있어요?|누게 있수과?|Is anyone there?|nuge itsugwa?|ヌゲ イッスグァ？
저기요|날봅서|Excuse me.|nalbopseo|ナルボプソ
정말로|촘말로|Really.|chommallo|チョムマルロ
왜|무사|Why.|musa|ムサ
어떻게|어떵|How.|eotteong|オットン
많이|하영|A lot.|hayeong|ハヨン
조금|호꼼|A little.|hokkom|ホッコム
빨리|혼저|Quickly.|honjeo|ホンジョ
누구|누게|Who.|nuge|ヌゲ
오늘|오널|Today.|oneol|オノル
여기|이디|Here.|idi|イディ
이렇게|영|Like this.|yeong|ヨン
그렇게|경|Like that.|gyeong|キョン
그리고|게고|And.|gego|ケゴ
그러니까|게난|So.|genan|ケナン
그래도|게도|Even so.|gedo|ケド
그러면|게민|Then.|gemin|ケミン
그런데|겐디|But.|gendi|ケンディ
모두|문딱|All.|munddak|ムンタク
다시|또시|Again.|ttosi|ットシ
엄마|어멍|Mom.|eomeong|オモン
아빠|아방|Dad.|abang|アバン
할머니|할망|Grandmother.|halmang|ハルマン
할아버지|하르방|Grandfather.|hareubang|ハルバン
오빠|오라방|Older brother.|orabang|オラバン
바다|바당|Sea.|badang|パダン
감자|지슬|Potato.|jiseul|チスル
귀엽다|아꼽다|Cute.|akkopda|アッコプタ""",

    "강원도": """안녕하세요|안녕하셨수?|Hello.|annyeonghasyeotsu?|アンニョンハショッス？
반갑습니다|반갑소야|Nice to meet you.|bangapsoya|パンガプソヤ
어서 오세요|어서 오시우야|Welcome.|eoseo osi uya|オソ オシウヤ
얼마예요?|얼매예요?|How much is it?|eolmaeyeyo?|オルメイェヨ？
했어요|했잔우|I did it.|haetjanu|ヘッチャヌ
천천히|시나미|Slowly.|sinami|シナミ
모두|마카|All.|maka|マカ
맛있다|마숩다|It's delicious.|masupda|マスプタ
짜다|짜겁다|Salty.|jjageopda|ッチャゴプタ
싱겁다|싱굽다|Bland.|singupda|シングプタ
가깝다|가찹다|Near.|gachapda|カチャプタ
따뜻하다|뜨시다|Warm.|tteusida|ットゥシダ
부끄럽다|남새스럽다|Embarrassing.|namsaeseureopda|ナムセスロプタ
나누다|농구다|Share.|nonguda|ノングダ
조금|쬐끔|A little.|jjoekkeum|ッチェックム
많이|망이|A lot.|mangi|マンイ
매우|되우|Very.|doeu|トェウ
벌써|하마|Already.|hama|ハマ
아마|아매|Probably.|amae|アメ
일부러|우정|On purpose.|ujeong|ウジョン
무슨|무신|What kind of.|musin|ムシン
어떻게|우떠|How.|utteo|ウット
얼마나|얼매나|How much.|eolmaena|オルメナ
감자|감재|Potato.|gamjae|カムジェ
감자전|감재적|Potato pancake.|gamjaejeok|カムジェジョク
메밀전|메물적|Buckwheat pancake.|memuljeok|メムルジョク
치마|치매|Skirt.|chimae|チメ
나무|낭구|Tree.|nanggu|ナング
마음|맴|Heart.|maem|メム
얼른|얼렁|Quickly.|eolleong|オルロン""",

    "경상도": """안녕하세요|안녕하십니꺼?|Hello.|annyeonghasimnikkeo?|アンニョンハシムニッコ？
고맙습니다|고맙심더|Thank you.|gomapsimde o|コマプシムド
미안합니다|미안합니더|I'm sorry.|mianhamnideo|ミアンハムニド
반갑습니다|반갑심더|Nice to meet you.|bangapsimde o|パンガプシムド
기다려|쫌 기다리라|Wait.|jjom gidarira|ッチョム キダリラ
배고파|배고프다 아이가|I'm hungry.|baegopeuda aiga|ペゴプダ アイガ
왜|와|Why.|wa|ワ
어디|어데|Where.|eode|オデ
빨리|퍼뜩|Quickly.|peotteuk|ポットゥク
많이|마이|A lot.|mai|マイ
뭐라고 했어?|뭐라 캤노?|What did you say?|mwora kaenno?|ムォラ ケンノ？
그렇지?|그라제?|Right?|geuraje?|クラジェ？
얼마예요?|얼맙니꺼?|How much is it?|eolmamnikkeo?|オルマムニッコ？
뭐야?|뭐고?|What is it?|mwogo?|ムォゴ？""",

    "전라도": """안녕하세요|안녕하시오|Hello.|annyeonghasio|アンニョンハシオ
고맙습니다|고맙소|Thank you.|gomapso|コマプソ
미안합니다|미안허요|I'm sorry.|mianheoyo|ミアンホヨ
반갑습니다|반갑소|Nice to meet you.|bangapso|パンガプソ
안녕히 가세요|잘 가쇼|Goodbye.|jal gasyo|チャル カショ
그렇지?|그라제?|Right?|geuraje?|クラジェ？
왜|어째|Why.|eojjae|オッチェ
빨리|싸게|Quickly.|ssage|ッサゲ
정말로|참말로|Really.|chammallo|チャムマルロ
지금|시방|Now.|sibang|シバン
뭐야?|뭐시여?|What is it?|mwosiyeo?|ムォシヨ？
이렇게|요렇게|Like this.|yoreoke|ヨロケ
아주|겁나게|Very.|geomnage|コムナゲ""",

    "충청도": """안녕하세요|안녕하세유|Hello.|annyeonghaseyu|アンニョンハセユ
고맙습니다|고마워유|Thank you.|gomawoyu|コマウォユ
미안합니다|미안해유|I'm sorry.|mianhaeyu|ミアンヘユ
반갑습니다|반가워유|Nice to meet you.|bangawoyu|パンガウォユ
기다려요|기다려유|Wait.|gidaryeoyu|キダリョユ
배고파요|배고파유|I'm hungry.|baegopayu|ペゴパユ
좋아요|좋아유|I like it.|joayu|チョアユ
싫어요|싫어유|I don't like it.|sireoyu|シロユ
사랑해요|사랑해유|I love you.|saranghaeyu|サランヘユ
얼마예요?|얼마예유?|How much is it?|eolmayeyu?|オルマイェユ？
어떻게 해요?|어떡해유?|What should I do?|eotteokhaeyu?|オットケユ？
뭐예요?|뭐여유?|What is it?|mwoyeoyu?|ムォヨユ？
빨리|언능|Quickly.|eonneung|オンヌン"""
}

# 기존 데이터에 새로운 데이터 추가
for area, lines in extra_raw.items():
    raw[area] += "\n" + lines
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
# 반말, 존댓말, 일상적인 유사 표현 추가
alias_groups.extend([
    ("안녕", "안녕하세요", "안녕하십니까",
     "안녕하셔요", "하이"),

    ("고마워", "고마워요", "고맙다",
     "고맙습니다", "감사합니다", "감사해요",
     "감사해", "땡큐"),

    ("미안해", "미안해요", "미안합니다",
     "미안하다", "죄송해요", "죄송합니다"),

    ("반가워", "반가워요", "반갑다",
     "반갑습니다", "만나서 반가워요"),

    ("잘 가", "잘 가요", "잘 가세요",
     "안녕히 가세요", "안녕히 가십시오"),

    ("어서 와", "어서 와요", "어서 오세요",
     "어서 오십시오"),

    ("사랑해", "사랑해요", "사랑합니다"),

    ("배고파", "배고파요", "배고프다",
     "배고픕니다"),

    ("좋아", "좋아요", "좋습니다"),

    ("싫어", "싫어요", "싫습니다"),

    ("기다려", "기다려요", "기다리세요",
     "기다려 주세요", "기다려 줘",
     "잠깐 기다려"),

    ("얼마야?", "얼마예요?", "얼마에요?",
     "얼마입니까?", "가격이 얼마예요?"),

    ("밥 먹었어?", "밥 먹었어요?",
     "밥 먹었니?", "밥 드셨어요?",
     "식사하셨어요?", "식사했어?"),

    ("뭐 해?", "뭐 해요?", "뭐 하세요?",
     "뭐 하니?", "뭐 하고 있어?",
     "뭐 하고 있어요?", "뭐 하는 중이야?"),

    ("어디 가?", "어디 가요?", "어디 가세요?",
     "어디 가니?", "어디 가십니까?"),

    ("어떻게 해?", "어떻게 해요?", "어떡해?",
     "어떡해요?", "어떻게 하죠?",
     "어떻게 해야 해?"),

    ("괜찮아", "괜찮아요", "괜찮습니다"),

    ("정말?", "정말이에요?", "진짜?",
     "진짜예요?", "진짜로?"),

    ("맛있다", "맛있어", "맛있어요",
     "맛있습니다"),

    ("그렇지?", "그렇지요?", "그렇죠?"),

    ("뭐야?", "뭐예요?", "뭐에요?",
     "뭡니까?", "무엇입니까?"),

    ("누구야?", "누구예요?", "누구세요?",
     "누구십니까?"),

    ("왜", "왜요?", "왜?", "어째서"),

    ("조금", "약간", "쪼금"),

    ("빨리", "얼른", "서둘러"),

    ("매우", "아주", "엄청", "굉장히"),

    ("모두", "전부", "다"),

    ("지금", "현재"),

    ("엄마", "어머니"),

    ("아빠", "아버지")
])
# 추가적인 일상 표현과 문장 변형
alias_groups.extend([
    ("뭐 해?", "뭐해?", "뭐 하니?",
     "뭐 하냐?", "뭐 하는 거야?",
     "뭐 하는 거예요?", "뭐 하십니까?",
     "무엇을 하고 있나요?", "뭘 해?",
     "뭘 하고 있어?", "뭐 하고 계세요?"),

    ("어디 가?", "어디 가는 거야?",
     "어디 가는 거예요?", "어디 가고 있어?",
     "어디 가시나요?"),

    ("왜 그래?", "왜 그러는 거야?",
     "왜 그러세요?", "왜 그러니?",
     "왜 그러는 거예요?"),

    ("밥 먹었어?", "밥 먹었니?",
     "밥은 먹었어?", "밥은 먹었어요?",
     "밥 드셨나요?", "식사하셨나요?"),

    ("어떻게 해?", "어쩌지?", "어쩌죠?",
     "어떻게 하지?", "어떻게 해야 하지?",
     "어떻게 해야 돼?", "어떡하지?"),

    ("괜찮아요", "괜찮아", "괜찮습니다"),

    ("정말?", "정말이야?", "진짜야?",
     "정말인가요?", "진짜인가요?")
])
aliases = {}

for group in alias_groups:
    keys = {normalize(word) for word in group}

    for key in keys:
        aliases.setdefault(key, set()).update(keys)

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
# 추가 표현의 일본어 뜻
japanese.update({
    "Hello.": "こんにちは。",
    "Thank you.": "ありがとう。",
    "I'm sorry.": "ごめんなさい。",
    "I love you.": "愛してる。",
    "Why?": "どうして？",
    "Who is it?": "どなたですか？",
    "Is anyone there?": "誰かいますか？",
    "Excuse me.": "すみません。",
    "Really.": "本当に。",
    "Why.": "なぜ",
    "How.": "どうやって",
    "A lot.": "たくさん",
    "A little.": "少し",
    "Quickly.": "早く",
    "Who.": "誰",
    "Today.": "今日",
    "Here.": "ここ",
    "Like this.": "このように",
    "Like that.": "そのように",
    "And.": "そして",
    "So.": "だから",
    "Even so.": "それでも",
    "Then.": "それなら",
    "But.": "でも",
    "All.": "全部",
    "Again.": "また",
    "Mom.": "お母さん",
    "Dad.": "お父さん",
    "Grandmother.": "おばあちゃん",
    "Grandfather.": "おじいちゃん",
    "Older brother.": "お兄ちゃん",
    "Sea.": "海",
    "Potato.": "ジャガイモ",
    "Cute.": "かわいい。",
    "How much is it?": "いくらですか？",
    "I did it.": "やったよ。",
    "Slowly.": "ゆっくり",
    "Salty.": "しょっぱい。",
    "Bland.": "味が薄い。",
    "Near.": "近い。",
    "Warm.": "暖かい。",
    "Embarrassing.": "恥ずかしい。",
    "Share.": "分ける。",
    "Very.": "とても",
    "Already.": "もう",
    "Probably.": "たぶん",
    "On purpose.": "わざと",
    "What kind of.": "どんな",
    "How much.": "どれくらい",
    "Potato pancake.": "ジャガイモのチヂミ",
    "Buckwheat pancake.": "そば粉のチヂミ",
    "Skirt.": "スカート",
    "Tree.": "木",
    "Heart.": "心",
    "I'm hungry.": "お腹が空いた。",
    "Where.": "どこ",
    "What is it?": "何？",
    "Now.": "今",
    "I like it.": "好きだよ。",
    "I don't like it.": "嫌だ。"
})
japanese.update({
    "Are you okay?": "大丈夫？",
    "Corn.": "トウモロコシ",
    "Chinese cabbage.": "白菜",
    "Peach.": "桃"
})
# 존댓말에 대응하는 일본어 표현
japanese_polite = {
    "Hello.": "こんにちは。",
    "Thank you.": "ありがとうございます。",
    "I'm sorry.": "すみません。",
    "What are you doing?": "何をしていますか？",
    "Where are you going?": "どこへ行きますか？",
    "What's wrong?": "どうしましたか？",
    "Have you eaten?": "ご飯は食べましたか？",
    "Really?": "本当ですか？",
    "What did you say?": "何とおっしゃいましたか？",
    "What's that?": "それは何ですか？",
    "What is it?": "何ですか？",
    "Come quickly.": "早く来てください。",
    "Let's go together.": "一緒に行きましょう。",
    "It's okay.": "大丈夫です。",
    "Are you okay?": "大丈夫ですか？",
    "No. / That's not it.": "違います。",
    "That's right.": "そうです。",
    "I don't know.": "分かりません。",
    "It's delicious.": "おいしいです。",
    "Eat plenty.": "たくさん食べてください。",
    "Don't do that.": "やめてください。",
    "What should I do?": "どうすればいいですか？",
    "What happened?": "何があったのですか？",
    "Wait.": "待ってください。",
    "I'm hungry.": "お腹が空きました。",
    "I like it.": "好きです。",
    "I don't like it.": "好きではありません。",
    "I love you.": "愛しています。",
    "Why?": "どうしてですか？",
    "Right?": "そうですよね？",
    "Did you eat a lot?": "たくさん食べましたか？",
    "Why didn't you come?": "どうして来なかったのですか？",
    "What are you doing now?": "今何をしていますか？",
    "Cute.": "かわいいです。",
    "I did it.": "やりました。"
}


# 반말에 대응하는 일본어 표현 보완
japanese_casual = {
    "Thank you.": "ありがとう。",
    "I'm sorry.": "ごめんね。",
    "Nice to meet you.": "会えてうれしい。",
    "How much is it?": "いくら？",
    "Who is it?": "誰？",
    "It's a potato.": "ジャガイモだよ。",
    "It's a book.": "本だよ。"
}


# 표준어의 높임말 여부 판단
def get_japanese(item):
    standard = item["standard"].rstrip("?!.,~？。！ ")
    english = item["english"]

    polite = standard.endswith(
        ("요", "니다", "니까", "시오", "세요")
    )

    if polite:
        return japanese_polite.get(
            english, japanese[english]
        )

    return japanese_casual.get(
        english, japanese[english]
    )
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
    line = tuple(round(c * .65 + 255 * .35) for c in base)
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


def show_results(matches):
    groups = {}

    for item in matches:
        key = (
            item["region"],
            item["standard"],
            item["english"],
            get_japanese(item)
        )

        if key not in groups:
            groups[key] = []

        groups[key].append(item)

    for key, items in groups.items():
        area, standard, english, japanese_text = key

        with st.container(border=True):
            show_region_label(area)

            lines = []

            for item in items:
                line = f'**{item["local"]}** [{item["roman"]} / {item["kana"]}]'

                if line not in lines:
                    lines.append(line)

            st.markdown("  \n".join(lines))
            st.write(standard)
            st.markdown(f'> {english}  \n> {japanese_text}')       
st.sidebar.title("五色 · Settings")
st.sidebar.caption("Select a region or search all regions.")
if "region_filter" not in st.session_state:
    st.session_state.region_filter = "All regions"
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
    with st.container(gap=None):
        st.write("Explore the beauty of Korean dialects. Discover everyday expressions from five regions of Korea.")
        st.caption("우리말의 아름다움을 탐구하고, 한국의 다섯 지역에서 쓰이는 다양한 일상 표현을 만나보세요.")

if "region_filter" not in st.session_state:
    st.session_state.region_filter = "All regions"


def choose_region(area):
    if st.session_state.region_filter == area:
        st.session_state.region_filter = "All regions"
    else:
        st.session_state.region_filter = area


columns = st.columns(5)

for col, area in zip(columns, regions):
    with col:
        streamlit_image_coordinates(
            region_image(
                area,
                st.session_state.region_filter == area
            ),
            use_column_width="always",
            key=f"circle_{area}",
            cursor="pointer",
            on_click=lambda area=area: choose_region(area)
        )

region = st.session_state.region_filter
mode = st.radio(
    "Translation direction · 번역 방향",
    [
        "Auto detect · 자동 검색",
        "Dialect → Standard Korean",
        "Standard Korean → Dialect"
    ],
    horizontal=True
)
with st.form("search_form", border=False):
    st.write("Enter Standard Korean or dialect")
    entry, action = st.columns([5, 1.4])
    with entry:
        sentence = st.text_input("표준어 또는 사투리 입력", value="", label_visibility="collapsed")
    with action:
        submitted = st.form_submit_button("번역하기", type="primary", use_container_width=True)

if "saved_query" not in st.session_state:
    st.session_state.saved_query = ""

if submitted:
    st.session_state.saved_query = sentence

if st.session_state.saved_query.strip():
    status, matches = find_matches(
        st.session_state.saved_query, mode, region
    )

    if status == "empty":
        st.warning("Please enter an expression.")
    elif status == "none":
        st.info("No related expressions found.")
    else:
        if status != "exact":
            st.subheader({"partial": "Related expressions", "similar": "Did you mean...?"}[status])

        show_results(matches)
     
# 8. Phrasebook
with st.expander("Explore the phrasebook · 등록된 표현 보기"):
    for area, name in regions.items():
        if region == "All regions" or region == area:
            show_region_label(area)
            st.table([{"Standard Korean": i["standard"], "Dialect": i["local"], "English": i["english"], "日本語": get_japanese(i), "Roman letters": i["roman"], "カタカナ": i["kana"]} for i in data if i["region"] == area])
st.divider()
st.caption(f"{len(data)} entries across five regions · 방언 데이터 {len(data)}개")
st.caption("Educational prototype. Dialect usage varies by locality and generation. Pronunciation guides are approximate. Audio uses Korean TTS and does not reproduce regional pitch or intonation.")
