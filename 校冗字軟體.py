
import streamlit as st

# 頁面標題（必須是第一個 Streamlit 指令）
st.set_page_config(page_title="中文贅字／冗字檢測工具｜找出重複的「的」「了」", page_icon="✍️")
import re
from collections import Counter

# ── Google Analytics（GA4）追蹤碼 ──────────────────────
# 用 components.html 把 GA 程式碼插進 app 頁面，只會插入一次
import streamlit.components.v1 as components

GA_ID = "G-LB73SCWDRQ"

GA_HTML = """
<script>
(function () {
  var doc = window.parent.document;
  if (doc.getElementById("google_analytics")) return;
  var s = doc.createElement("script");
  s.id = "google_analytics";
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=GA_ID_HERE";
  doc.head.appendChild(s);
  var inline = doc.createElement("script");
  inline.text = "window.dataLayer = window.dataLayer || [];" +
    "function gtag(){dataLayer.push(arguments);}" +
    "gtag('js', new Date());" +
    "gtag('config', 'GA_ID_HERE');";
  doc.head.appendChild(inline);
})();
</script>
""".replace("GA_ID_HERE", GA_ID)

components.html(GA_HTML, height=0)
# ─────────────────────────────────────────────────────

# 定義常見虛詞列表
COMMON_PARTICLES = ["的", "了", "而", "就", "是", "在", "和", "也", "不", "有", "著", "那", "要", "對", "這", "個", "嗎", "吧", "呢", "還", "就算", "所以", "但是"]

# 定義檢測冗字的函數
def detect_redundant_words(text, threshold=3):
    """
    檢測文本中的冗字（高頻虛詞）。
    :param text: 輸入的文本
    :param threshold: 判定為冗字的重複次數閾值
    :return: 標記冗字的文本和統計報告
    """
    paragraphs = text.split("\n")
    marked_paragraphs = []
    word_counter = Counter()

    for paragraph in paragraphs:
        if paragraph.strip():
            # 統計虛詞頻率（長的詞優先比對，讓「所以」「但是」「就算」也能被抓到，
            # 且「但是」裡的「是」不會被重複計算）
            pattern = re.compile("|".join(sorted(map(re.escape, COMMON_PARTICLES), key=len, reverse=True)))
            particle_counts = Counter(pattern.findall(paragraph))
            word_counter.update(particle_counts)

            # 標記冗字：超過門檻的詞用紅色粗體標出
            paragraph = pattern.sub(
                lambda m: f"<span style='color:red; font-weight:bold;'>{m.group(0)}</span>"
                if particle_counts[m.group(0)] > threshold else m.group(0),
                paragraph,
            )
            marked_paragraphs.append(paragraph)

    # 返回標記文本和統計報告
    marked_text = "<br><br>".join(marked_paragraphs)  # 使用 HTML 保留段落結構
    return marked_text, word_counter

# 初始化 session state
if "highlight_word" not in st.session_state:
    st.session_state["highlight_word"] = None

# Streamlit 應用程式
st.title("中文贅字／冗字檢測工具")
st.write("貼上中文文章，找出同一段裡重複太多次的虛詞（如「的」「了」）。")

# 用戶輸入
user_input = st.text_area("請貼上文章：", height=200)

# 閾值輸入
threshold = st.slider("同一段出現超過幾次才標示：", min_value=2, max_value=10, value=3)

# 初始化空的 word_counter
word_counter = Counter()

# 檢測冗字
if st.button("檢測"):
    if user_input.strip():
        marked_text, word_counter = detect_redundant_words(user_input, threshold)

        # 顯示檢測結果
        st.markdown("### 檢測結果：")
        st.markdown(marked_text, unsafe_allow_html=True)

        # 顯示統計報告
st.sidebar.markdown("### 統計報告")
st.sidebar.markdown("**高頻虛詞使用情況：**")
for word, count in word_counter.most_common(10):
    st.sidebar.markdown(f"- **{word}**: {count} 次")

# 高亮顯示用戶選擇的詞
if st.session_state["highlight_word"]:
    highlight_word = st.session_state["highlight_word"]
    highlighted_paragraphs = [
        re.sub(
            f"({re.escape(highlight_word)})", 
            r"<span style='background-color: yellow;'>\1</span>", 
            paragraph
        )
        for paragraph in user_input.split("\n")
    ]
    highlighted_text = "<br>".join(highlighted_paragraphs)  # 使用 <br> 保留段落
    st.markdown("### 標示結果：")
    st.markdown(highlighted_text, unsafe_allow_html=True)
