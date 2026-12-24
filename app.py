import json
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
ELS = ["木", "火", "土", "金", "水"]
STEM_EL = dict(zip(STEMS, ["木","木","火","火","土","土","金","金","水","水"]))
BRANCH_EL = dict(zip(BRANCHES, ["水","土","木","木","土","火","火","土","金","金","土","水"]))
ZODIAC = dict(zip(BRANCHES, ["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","雞","狗","豬"]))
SANHE = {"寅":"午戌","午":"寅戌","戌":"寅午","申":"子辰","子":"申辰","辰":"申子",
         "巳":"酉丑","酉":"巳丑","丑":"巳酉","亥":"卯未","卯":"亥未","未":"亥卯"}

EL_INFO = {
 "木": dict(color="綠色", dir="東方", job="教育、出版、林木、家具、服裝、醫療保健",
            food="綠色蔬菜、酸味食物", health="肝膽、筋骨和眼睛"),
 "火": dict(color="紅色、紫色", dir="南方", job="餐飲、電子、能源、美容、演藝、照明",
            food="辛辣食物適量、紅色食物", health="心臟、血液循環和睡眠"),
 "土": dict(color="黃色、啡色", dir="中部、西南、東北", job="地產、建築、農業、倉儲、顧問、管理",
            food="黃色食物、甘味食物", health="脾胃和消化系統"),
 "金": dict(color="白色、金色、銀色", dir="西方", job="金融、銀行、證券、珠寶、五金機械、汽車、法律、保險",
            food="白色食物、辛味食物適量", health="肺部、呼吸系統和皮膚"),
 "水": dict(color="黑色、藍色", dir="北方", job="航運、物流運輸、旅遊、酒店、飲品、水產、貿易、清潔",
            food="黑色食物、鹹味食物適量", health="腎臟、泌尿系統和耳朵"),
}
DAYMASTER = {
 "甲": "甲木如大樹，正直有擔當，重視原則。",
 "乙": "乙木如花草，柔韌靈活，善於適應環境。",
 "丙": "丙火如太陽，熱情開朗，行動力強。",
 "丁": "丁火如燭光，心思細膩、重感情、觀察力強。",
 "戊": "戊土如高山，穩重可靠，包容力強。",
 "己": "己土如田園，細心務實，善於照顧別人。",
 "庚": "庚金如鋼鐵，果斷堅毅，重義氣。",
 "辛": "辛金如珠寶，精緻敏銳，重視品味和細節。",
 "壬": "壬水如江河，聰明流動，想法多。",
 "癸": "癸水如雨露，細膩敏感，直覺強。",
}

st.set_page_config(page_title="八字個人分析", page_icon="icon.png", layout="centered")
st.markdown(
    "<style>h1{white-space:nowrap;font-size:1.7rem!important}"
    "[data-testid='stHorizontalBlock']{flex-wrap:nowrap!important}"
    "[data-testid='stHorizontalBlock']>[data-testid='stColumn']{min-width:0!important}"
    "div[data-baseweb='popover'] ul{max-height:20vh!important}"
    "div[data-baseweb='popover'] li{padding-top:2px!important;padding-bottom:2px!important}"
    "</style>", unsafe_allow_html=True)
try:
    from streamlit_js import st_js
    st_js("""
    const fix=()=>{document.querySelectorAll('div[data-baseweb="select"] input').forEach(i=>{
      i.readOnly=true;i.setAttribute('inputmode','none');i.setAttribute('tabindex','-1');
      i.style.pointerEvents='none';});};
    fix(); new MutationObserver(fix).observe(document.body,{childList:true,subtree:true});
    const setTitle=()=>{try{window.top.document.title='八字個人分析';}catch(e){}
      try{window.parent.document.title='八字個人分析';}catch(e){}};
    setTitle(); setTimeout(setTitle,1000); setTimeout(setTitle,3000);
    return true;""", key="ui_fix")
except Exception:
    pass

st.title("八字個人分析")
st.markdown(
    "**1.** 先前往排盤網站，輸入出生農曆或西曆查詢八字。性別要選正確，會影響大運。\n\n"
    "**2.** 查詢後關閉該頁面，返回本頁，按照結果輸入：四柱八個字、身旺／身弱、"
    "喜用／忌神、現行大運（可不輸入）。\n\n"
    "**3.** 按「開始個人分析」。"
)
st.link_button("前往排盤網站查詢八字",
               "https://tool-1.techhongce.com/index?user=course",
               use_container_width=True)

if "saved_inputs" not in st.session_state:
    try:
        from streamlit_js import st_js as _in
        _res = _in("return JSON.stringify({v: localStorage.getItem('bazi_personal_inputs')});",
                   key="ls_load_inputs")
    except Exception:
        _res = ""
    _raw = _res[0] if isinstance(_res, (list, tuple)) and _res else _res
    if not _raw:
        st.caption("正在載入上次輸入……"); st.stop()
    try:
        _w = json.loads(_raw); _inner = _w.get("v") if isinstance(_w, dict) else None
        st.session_state["saved_inputs"] = json.loads(_inner) if _inner else {}
    except Exception:
        st.caption("正在載入上次輸入……"); st.stop()
_saved = st.session_state["saved_inputs"]
defaults = _saved.get("pillars") or list("己巳丙子丙寅甲午")
labels = ["年柱", "月柱", "日柱", "時柱"]
pillars = []
cols = st.columns(4)
for p in range(4):
    with cols[p]:
        st.caption(labels[p])
        pillars.append(st.selectbox(f"{labels[p]}天干", list(STEMS),
                       index=list(STEMS).index(defaults[p*2]), label_visibility="collapsed"))
        pillars.append(st.selectbox(f"{labels[p]}地支", list(BRANCHES),
                       index=list(BRANCHES).index(defaults[p*2+1]), label_visibility="collapsed"))
strength = st.pills("身強弱", ["身旺", "身弱", "中和"], default=_saved.get("strength") or "身旺")
fav = st.pills("喜用神", ELS, selection_mode="multi", default=_saved.get("fav") or ["土", "金"]) or []
avoid = st.pills("忌神", ELS, selection_mode="multi", default=_saved.get("avoid") or ["火"]) or []
luck_cols = st.columns(2)
_ls = _saved.get("luck") or ["", ""]
luck_stem = luck_cols[0].selectbox("現行大運天干", ["未輸入"] + list(STEMS),
    index=(["未輸入"]+list(STEMS)).index(_ls[0]) if len(_ls[0]) == 1 and _ls[0] in STEMS else 0)
luck_branch = luck_cols[1].selectbox("現行大運地支", ["未輸入"] + list(BRANCHES),
    index=(["未輸入"]+list(BRANCHES)).index(_ls[1]) if len(_ls[1]) == 1 and _ls[1] in BRANCHES else 0)
luck = ["" if luck_stem == "未輸入" else luck_stem,
        "" if luck_branch == "未輸入" else luck_branch]

_inputs_now = {"pillars": pillars, "strength": strength, "fav": fav, "avoid": avoid, "luck": luck}
if st.session_state.get("inputs_snapshot") != _inputs_now:
    st.session_state["inputs_snapshot"] = _inputs_now
    try:
        from streamlit_js import st_js as _save
        _c = st.session_state.get("ls_input_counter", 0) + 1
        st.session_state["ls_input_counter"] = _c
        _payload = json.dumps(_inputs_now, ensure_ascii=False)
        _save(f"localStorage.setItem('bazi_personal_inputs', {json.dumps(_payload)}); return true;",
              key=f"ls_save_inputs_{_c}")
    except Exception:
        pass

bad = [labels[q] for q in range(4)
       if STEMS.index(pillars[q*2]) % 2 != BRANCHES.index(pillars[q*2+1]) % 2]
overlap = sorted(set(fav) & set(avoid))
if bad:
    st.error("、".join(bad) + "干支組合不正確，請按照網站結果重新選擇。")
if overlap:
    st.error("、".join(overlap) + "同時選了喜用和忌神，請只保留一邊。")

if st.button("開始個人分析", type="primary", use_container_width=True,
             disabled=bool(bad or overlap)):
    st.session_state["show_result"] = not st.session_state.get("show_result", False)
    if st.session_state["show_result"]:
        st.session_state["result"] = dict(pillars=list(pillars), strength=strength,
                                          fav=list(fav), avoid=list(avoid), luck=list(luck))

if st.session_state.get("show_result") and "result" in st.session_state:
    r = st.session_state["result"]
    pillars, strength, fav, avoid, luck = r["pillars"], r["strength"], r["fav"], r["avoid"], r["luck"]
    day_el = STEM_EL[pillars[4]]
    today = datetime.now(ZoneInfo("Asia/Hong_Kong")).date()
    year = today.year - (1 if (today.month, today.day) < (2, 4) else 0)
    ystem, ybranch = STEMS[(year - 4) % 10], BRANCHES[(year - 4) % 12]
    st.caption(f"日主{pillars[4]}{day_el} · {strength} · 喜{''.join(fav) or '未輸入'} · "
               f"忌{''.join(avoid) or '未輸入'}" + (f" · 大運{''.join(luck)}" if all(luck) else ""))

    pdf_sections = []
    def W(title, text):
        pdf_sections.append((title, text)); st.write(text)
    def join_info(els, field):
        return "；".join(EL_INFO[e][field] for e in els) or "未輸入"

    with st.container(border=True):
        st.markdown("**性格**")
        extra = {"身旺": "身旺，精力較足，適合主動爭取。",
                 "身弱": "身弱，思慮較多、容易疲累，不喜歡硬碰硬，適合借力做事。",
                 "中和": "身中和，進退較平衡。"}[strength]
        W("性格", DAYMASTER[pillars[4]] + extra)
    with st.container(border=True):
        st.markdown("**本年大運**")
        parts = []
        if all(luck):
            luck_els = [STEM_EL[luck[0]], BRANCH_EL[luck[1]]]
            good = [e for e in luck_els if e in fav]
            bad_e = [e for e in luck_els if e in avoid]
            if good and not bad_e:
                parts.append(f"現行{''.join(luck)}大運，{''.join(dict.fromkeys(good))}幫身，是較順的十年")
            elif bad_e and not good:
                parts.append(f"現行{''.join(luck)}大運，{''.join(dict.fromkeys(bad_e))}為忌，這十年宜保守穩守")
            else:
                parts.append(f"現行{''.join(luck)}大運，吉凶參半，宜穩中求進")
        yels = [STEM_EL[ystem], BRANCH_EL[ybranch]]
        ygood = [e for e in yels if e in fav]
        ybad = [e for e in yels if e in avoid]
        if ygood and not ybad:
            parts.append(f"本年{ystem}{ybranch}流年，{''.join(dict.fromkeys(ygood))}旺幫身，財運和事業較有起色")
        elif ybad and not ygood:
            parts.append(f"本年{ystem}{ybranch}流年，{''.join(dict.fromkeys(ybad))}為忌，宜保守，重要決定三思")
        else:
            parts.append(f"本年{ystem}{ybranch}流年，運勢平穩，宜按部就班")
        if avoid:
            parts.append(f"之後行{''.join(avoid)}運要保守")
        W("本年大運", "；".join(parts) + "。")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**宜**")
            W("宜", f"顏色：{join_info(fav,'color')}\n\n方位：{join_info(fav,'dir')}\n\n"
                     f"行業：{join_info(fav,'job')}\n\n朋友：屬{'、'.join(fav) or '未輸入'}的人\n\n"
                     f"食物：{join_info(fav,'food')}")
    with c2:
        with st.container(border=True):
            st.markdown("**忌**")
            W("忌", f"顏色：{join_info(avoid,'color')}\n\n方位：{join_info(avoid,'dir')}\n\n"
                     f"行業：{join_info(avoid,'job')}\n\n朋友：屬{'、'.join(avoid) or '未輸入'}的人\n\n"
                     f"食物：{join_info(avoid,'food')}")
    with st.container(border=True):
        st.markdown("**人緣**")
        sanhe = "、".join(ZODIAC[b] for b in SANHE[pillars[1]])
        sanhe_el = {"寅":"火","午":"火","戌":"火","申":"水","子":"水","辰":"水","巳":"金","酉":"金","丑":"金","亥":"木","卯":"木","未":"木"}[pillars[1]]
        sanhe_note = (f"生肖屬{sanhe}的人與年支{pillars[1]}三合{sanhe_el}局，"
                      + ("合出喜用，合作較順。" if sanhe_el in fav else
                         "但合出的是忌神，相處投契，合作反而要保守。" if sanhe_el in avoid else
                         "相處較投契。"))
        W("人緣", f"喜{''.join(fav) or '未輸入'}，屬{'、'.join(fav) or '未輸入'}的人較合得來，能互相扶持；"
                 + sanhe_note
                 + (f"屬{'、'.join(avoid)}的人較容易有磨擦，合作要講明分工。" if avoid else ""))
    with st.container(border=True):
        st.markdown("**事業財運**")
        W("事業財運", {"身旺": "身旺能擔財，適合主動拓展事業和投資，但要避免過度自信、孤注一擲。",
                  "身弱": "財星再旺也要身能擔，適合穩定收入加副業投資，不適合大額借貸冒險；"
                          "印比幫身的日子財運較好。",
                  "中和": "事業財運平穩，適合穩中求進，量力而為。"}[strength])
    with st.container(border=True):
        st.markdown("**健康留意**")
        weak_els = avoid or [day_el]
        W("健康留意", "留意" + "；".join(EL_INFO[e]["health"] for e in weak_els) +
                 "。保持規律作息和適量運動。")

    try:
        import io
        from PIL import Image, ImageDraw, ImageFont
        Wd, Hd = 1240, 1754
        img = Image.new("RGB", (Wd, Hd), "white")
        d = ImageDraw.Draw(img)
        ft = ImageFont.truetype("font_bold.ttf", 56)
        fh = ImageFont.truetype("font_bold.ttf", 32)
        fb = ImageFont.truetype("font.ttf", 27)
        d.rectangle([0, 0, Wd, 130], fill=(176, 58, 46))
        d.text((Wd//2, 65), "八字個人分析", font=ft, fill="white", anchor="mm")
        y = 165
        sub = f"日主{pillars[4]}{day_el} · {strength} · 喜{''.join(fav)} · 忌{''.join(avoid)}" + (f" · 大運{''.join(luck)}" if all(luck) else "")
        d.text((Wd//2, y), sub, font=fb, fill=(90,90,90), anchor="mm"); y += 60
        def wrap(text, font, maxw):
            lines = []
            for para in text.split("\n"):
                if not para:
                    lines.append(""); continue
                line = ""
                for ch in para:
                    if d.textlength(line + ch, font=font) > maxw and line:
                        lines.append(line); line = ch
                    else:
                        line += ch
                lines.append(line)
            return lines
        for title, text in pdf_sections:
            d.text((70, y), title, font=fh, fill=(176,58,46)); y += 44
            for line in wrap(text, fb, Wd - 140):
                d.text((70, y), line, font=fb, fill=(40,40,40)); y += 37
            y += 16
        buf = io.BytesIO(); img.save(buf, "PDF", resolution=150)
        st.download_button("下載 PDF", buf.getvalue(),
                           file_name="bazi-personal-analysis.pdf",
                           mime="application/pdf", use_container_width=True)
    except Exception:
        st.caption("PDF 生成失敗，請稍後再試。")
    st.caption("以上分析按輸入的四柱、身強弱和喜忌推算，只供參考。")
