import streamlit as st
import wikipedia
from duckduckgo_search import DDGS
import streamlit.components.v1 as components
import time
import random
import os
import base64

# ================= 1. PAGE SETUP =================
st.set_page_config(page_title="AI Friendly Buddy", page_icon="🤖", layout="wide")

# ================= 2. PAGE ROUTING & STATE =================
query_params = st.query_params
current_page = query_params.get("page", "home")

def go_to_chat():
    st.query_params["page"] = "chat"
    st.rerun()

def go_to_home():
    st.query_params["page"] = "home"
    st.rerun()

# --- INITIALIZE VARIABLES ---
if "messages" not in st.session_state: 
    st.session_state.messages = [{"role": "assistant", "content": "Hi! I am Buddy AI. Ask me anything!"}]

# QUIZ STATE
if "quiz_step" not in st.session_state: st.session_state.quiz_step = 0 
if "player_name" not in st.session_state: st.session_state.player_name = "Player"
if "quiz_topic" not in st.session_state: st.session_state.quiz_topic = "Python"
if "quiz_level" not in st.session_state: st.session_state.quiz_level = "Easy"
if "score" not in st.session_state: st.session_state.score = 0
if "q_index" not in st.session_state: st.session_state.q_index = 0
if "quiz_questions" not in st.session_state: st.session_state.quiz_questions = []
if "last_feedback" not in st.session_state: st.session_state.last_feedback = ""

# --- IMAGE LOADER ---
def get_img_base64(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    return None

# ================= 3. CSS STYLING (YOUR ORIGINAL LOOK) =================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@200;400;600;800&display=swap');
    
    html, body, [class*="css"] { font-family: 'Outfit', sans-serif !important; }
    [data-testid="stHeader"], [data-testid="stToolbar"] { display: none !important; }
    .block-container { padding-top: 1rem !important; padding-bottom: 5rem; }

    /* BACKGROUND */
    .stApp {
        background: linear-gradient(rgba(10, 15, 35, 0.92), rgba(10, 15, 35, 0.92)),
                    url("https://images.unsplash.com/photo-1550751827-4bd374c3f58b?q=80&w=2070&auto=format&fit=crop");
        background-size: cover; background-attachment: fixed;
    }

    /* --- TITLES --- */
    .main-brand-title {
        font-size: 50px; font-weight: 800; text-align: center;
        background: linear-gradient(90deg, #fff, #7df9ff);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-top: 20px; margin-bottom: 15px; text-transform: uppercase;
        letter-spacing: 2px; text-shadow: 0 0 30px rgba(125, 249, 255, 0.3);
    }

    /* --- GLASS NAVBAR --- */
    .navbar-container { display: flex; justify-content: center; position: sticky; top: 10px; z-index: 1000; margin-bottom: 40px; }
    .navbar { display: flex; gap: 15px; background: rgba(255, 255, 255, 0.08); backdrop-filter: blur(15px); padding: 10px 30px; border-radius: 50px; border: 1px solid rgba(255, 255, 255, 0.1); box-shadow: 0 10px 40px rgba(0,0,0,0.3); }
    .nav-link { color: #cbd5e1; text-decoration: none; font-weight: 500; font-size: 16px; padding: 8px 20px; border-radius: 30px; transition: all 0.3s ease; }
    .nav-link:hover { color: white; background: rgba(255, 255, 255, 0.15); }
    .nav-active { background: #7df9ff; color: #000 !important; font-weight: 700; box-shadow: 0 0 15px rgba(125, 249, 255, 0.5); }

    /* HERO TEXT */
    .hero-human { font-family: 'Outfit', sans-serif; font-weight: 200; font-size: 70px; color: #ffffff; letter-spacing: 1px; line-height: 1; text-transform: uppercase; }
    .hero-ai { font-family: 'Outfit', sans-serif; font-weight: 800; font-size: 90px; color: #7df9ff; text-shadow: 0 0 40px rgba(125, 249, 255, 0.5); line-height: 1; text-transform: uppercase; font-style: italic; }
    .hero-sub { color: #94a3b8; font-size: 18px; margin-top: 20px; letter-spacing: 2px; text-transform: uppercase; }

    /* BUTTONS */
    div[data-testid="stButton"] > button {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        color: white; border: none; border-radius: 50px;
        padding: 12px 30px; font-weight: 600; box-shadow: 0 4px 20px rgba(59, 130, 246, 0.4); transition: 0.3s;
    }
    div[data-testid="stButton"] > button:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(59, 130, 246, 0.6); }

    /* CARDS & CHAT */
    .video-card { position: relative; border-radius: 20px; overflow: hidden; transition: 0.4s ease; border: 1px solid rgba(255, 255, 255, 0.05); background: #0f172a; margin-bottom: 30px; }
    .video-card:hover { transform: translateY(-10px); border-color: #7df9ff; box-shadow: 0 15px 40px rgba(0,0,0,0.5); }
    .card-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(15, 23, 42, 0.95); opacity: 0; transition: 0.3s ease; display: flex; flex-direction: column; justify-content: center; padding: 25px; }
    .video-card:hover .card-overlay { opacity: 1; }
    .chat-container { max-width: 800px; margin: 0 auto; padding-bottom: 100px; }
    
    /* QUIZ */
    .scoreboard { display: flex; justify-content: space-between; align-items: center; background: rgba(255,255,255,0.05); padding: 15px 30px; border-radius: 20px; margin-bottom: 30px; border: 1px solid rgba(125, 249, 255, 0.3); font-size: 20px; font-weight: 800; color: white; backdrop-filter: blur(10px); }
    .big-question { font-size: 32px; font-weight: 700; color: white; text-align: center; margin: 40px 0; }
    .feedback-box { text-align: center; font-size: 22px; font-weight: bold; margin-bottom: 20px; padding: 15px; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ==============================================================================
#                               PAGE 1: CHAT SCREEN
# ==============================================================================
if current_page == "chat":
    # --- HEADER ---
    st.markdown('<div class="main-brand-title">AI Friendly Buddy</div>', unsafe_allow_html=True)
    
    # --- NAVBAR ---
    st.markdown("""
    <div class="navbar-container">
        <div class="navbar">
            <a href="#" onclick="window.parent.document.querySelector('button[key=nav_home_hidden]').click()" class="nav-link">⬅ Home</a>
            <a href="#" class="nav-link nav-active">🤖 Buddy Chat</a>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Home", key="nav_home_hidden", help="Hidden"): go_to_home()

    # --- CHAT HEADER ---
    c1, c2 = st.columns([1, 6])
    with c2:
        logo_b64 = get_img_base64("buddy_logo.jpg")
        img_html = f'<img src="data:image/jpeg;base64,{logo_b64}" style="width:50px;height:50px;border-radius:50%;border:2px solid #7df9ff; box-shadow: 0 0 20px rgba(125, 249, 255, 0.5);">' if logo_b64 else '🤖'
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:20px; margin-top:10px; justify-content:center;">
            {img_html}
            <div>
                <h2 style="margin:0; color:white; font-family:'Outfit'; font-weight:700;">Buddy AI <span style="color:#7df9ff">Chat</span></h2>
                <span style="color:#94a3b8; font-size:14px;">Wikipedia & Web Enabled</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # --- HISTORY SIDEBAR ---
    with st.sidebar:
        st.header("📜 History")
        if st.button("🗑️ Clear Chat"): st.session_state.messages = [{"role": "assistant", "content": "Hi! Ask me anything."}]; st.rerun()
        for msg in st.session_state.messages:
            role = "🤖" if msg['role'] == "assistant" else "👤"
            st.caption(f"{role} {msg['content'][:25]}...")

    # --- CHAT MESSAGES ---
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        av = "buddy_logo.jpg" if msg["role"] == "assistant" and os.path.exists("buddy_logo.jpg") else None
        with st.chat_message(msg["role"], avatar=av): st.write(msg["content"])

    # --- INPUT LOGIC ---
    if prompt := st.chat_input("Ask about Python, AI, Errors..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.write(prompt)
        
        with st.chat_message("assistant", avatar="buddy_logo.jpg" if os.path.exists("buddy_logo.jpg") else None):
            with st.spinner("Searching..."):
                response = ""
                p_lower = prompt.lower()
                
                # 1. LOCAL BRAIN
                knowledge_base = {
                    "buddy ai": "I am Buddy AI! Your personal coding assistant.",
                    "string in python": "In Python, a String is a sequence of characters enclosed in quotes.",
                    "list in python": "A List is an ordered, mutable collection of items [].",
                    "python library": "A Python Library is a collection of pre-written code (like pandas).",
                    "ai": "Artificial Intelligence (AI) simulates human intelligence.",
                    "gemini": "Gemini is Google's multimodal AI model.",
                    "hello": "Hello! Ready to code?",
                    "who are you": "I am Buddy AI."
                }
                
                best_match = None; best_len = 0
                for key in knowledge_base:
                    if key in p_lower:
                        if len(key) > best_len: best_match = key; best_len = len(key)
                
                if best_match and (len(best_match) > 3 or len(prompt) < 10):
                    response = knowledge_base[best_match]
                
                # 2. DUCKDUCKGO
                if not response:
                    try:
                        with DDGS() as ddgs:
                            results = list(ddgs.text(prompt, max_results=1))
                            if results: response = f"🌐 **Web Search:**\n\n{results[0]['body']}"
                    except: pass
                
                # 3. WIKIPEDIA
                if not response:
                    try:
                        res = wikipedia.search(prompt)
                        if res: response = wikipedia.summary(res[0], sentences=2)
                    except: pass
                
                if not response: response = "I couldn't find an answer."
            
            st.write(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
    st.markdown('</div>', unsafe_allow_html=True)


# ==============================================================================
#                               PAGE 2: HOME SCREEN
# ==============================================================================
else:
    # --- 1. TITLE AT TOP ---
    st.markdown('<div class="main-brand-title">AI Friendly Buddy</div>', unsafe_allow_html=True)

    # --- 2. NAVIGATION BAR (BELOW TITLE) ---
    st.markdown("""
    <div class="navbar-container">
        <div class="navbar">
            <a href="#" class="nav-link nav-active">🏠 Home</a>
            <a href="#courses" class="nav-link">📚 Courses</a>
            <a href="#games" class="nav-link">🎮 Games</a>
            <a href="#quiz" class="nav-link">🧠 Quiz</a>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- 3. HERO SECTION ---
    st.markdown("""
    <div style="text-align: center; padding-top: 20px; margin-bottom: 30px;">
        <div class="hero-human">Human Intelligence,</div>
        <div class="hero-ai">AI Powered.</div>
        <p class="hero-sub">CLASS 12 FOUNDER | IMAGINE CUP 2026</p>
    </div>
    """, unsafe_allow_html=True)

    # --- CHAT BUTTON ---
    c_btn1, c_btn2, c_btn3 = st.columns([1, 1, 1])
    with c_btn2:
        if st.button("💬 Chat with Buddy AI", use_container_width=True): go_to_chat()

    # --- 4. ABOUT SECTION ---
    components.html("""
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;700&display=swap" rel="stylesheet">
    <div style="display: flex; justify-content: center; width: 100%; margin-top: 40px; font-family: 'Outfit', sans-serif;">
        <div style="
            background: rgba(15, 23, 42, 0.6); backdrop-filter: blur(20px); padding: 50px; 
            border-radius: 30px; border: 1px solid rgba(255, 255, 255, 0.1);
            text-align: center; max-width: 900px; color: white;
        ">
            <h2 style="color: #7df9ff; font-size: 38px; margin: 0 0 20px 0; font-weight: 700;">About AI Friendly Buddy</h2>
            <p style="font-size: 20px; color: #e2e8f0; line-height: 1.8; text-align: justify; margin-bottom: 30px;">
            We designed this platform to bridge the gap between curiosity and capability, offering a curated path from beginner to pro. 
            Whether you are debugging your first Python script or training a neural network, Buddy AI is here to guide you.
            <br><br>
            Our mission is to democratize AI education, making it accessible, engaging, and fun for students everywhere. 
            By combining human creativity with AI-powered assistance, we empower you to build the future. 
            Join us on this journey to master the skills of tomorrow, today!
            </p>
            <button onclick="window.parent.document.getElementById('courses').scrollIntoView({ behavior: 'smooth', block: 'start' });" style="
                background: linear-gradient(90deg, #7df9ff, #2563eb); color: #000; border: none; padding: 15px 40px; 
                border-radius: 50px; font-weight: 800; font-size: 16px; cursor: pointer; transition: 0.3s;
            ">🚀 START LEARNING</button>
        </div>
    </div>
    """, height=650)

    # --- COURSES ---
    st.markdown('<div id="courses" style="padding-top: 80px;"></div>', unsafe_allow_html=True)
    st.header("📚 AI Learning Roadmap")
    
    playlist_data = {
        "🎯 AI Journey Roadmap": [("AI Roadmap", "lv7ka-8FscI", "Step-by-step guide.", "#CodeWithHarry"), ("ML Roadmap", "quTX3fevt3s", "Career path.", "#NishantChahar")],
        "💻 Coding Foundations": [("Python", "UrsmFxEIp5k", "Python Basics.", "#CodeWithHarry"), ("C Language", "aZb0iu4uGwA", "Memory mastery.", "#CodeWithHarry"), ("C++", "yGB9jhsEsr8", "Game Engines.", "#CodeWithHarry"), ("JavaScript", "hKB-YGF14SY", "Web Logic.", "#CodeWithHarry"), ("React JS", "RGKi6LSPDLU", "Modern UI.", "#CodeWithHarry")],
        "🚀 AI Projects": [("Virtual Assistant", "AGatX_8gaeM", "Build a Bot.", "#GreatLearning"), ("Jarvis AI", "4k9CphTdnWE", "Desktop AI.", "#CodeWithHarry"), ("Website", "6mbwJ2xhgzM", "HTML/CSS.", "#CodeWithHarry"), ("Unity Game", "XtQMytORBmM", "Game Dev.", "#Brackeys")],
        "🎓 Career": [("Jobs", "0HyIda5eub8", "Interviews.", "#CodeWithHarry"), ("Planning", "THV25A4kIr0", "Advice.", "#NishantChahar")]
    }
    for category, videos in playlist_data.items():
        st.subheader(category)
        v_cols = st.columns(3)
        for i, (title, vid, desc, creator) in enumerate(videos):
            with v_cols[i % 3]:
                st.markdown(f"""
                    <div class="video-card">
                        <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" style="width:100%;">
                        <div class="card-overlay">
                            <div style="color:#7df9ff; font-weight:700; font-size:18px; margin-bottom:10px;">{title}</div>
                            <div style="font-size:13px; color:#e2e8f0; margin-bottom:10px;">{desc}</div>
                            <div style="font-size:13px; color:#7df9ff; font-weight:bold;">{creator}</div>
                            <a href="https://www.youtube.com/watch?v={vid}" target="_blank" style="color:#7df9ff; border:1px solid #7df9ff; padding:5px 10px; border-radius:5px; text-decoration:none; margin-top:10px;">Watch</a>
                        </div>
                    </div>""", unsafe_allow_html=True)

    # --- GAMES ---
    st.markdown('<div id="games" style="padding-top: 80px;"></div>', unsafe_allow_html=True)
    st.header("🎮 Pro Coding Games")
    game_data = [
        ("CodeCombat", "https://codecombat.com/", "Learn Python & JS.", "Beginner", "https://images.unsplash.com/photo-1542751371-adc38448a05e?q=80&w=600"),
        ("CodinGame", "https://www.codingame.com/", "Solve puzzles.", "All Levels", "https://images.unsplash.com/photo-1550745165-9bc0b252726f?q=80&w=600"),
        ("CheckiO", "https://checkio.org/", "Strategy coding.", "Strategy", "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?q=80&w=600"),
        ("CodeWars", "https://www.codewars.com/", "Achieve mastery.", "Advanced", "https://images.unsplash.com/photo-1587620962725-abab7fe55159?q=80&w=600")
    ]
    g_cols = st.columns(4)
    for i, (name, link, desc, tag, img_url) in enumerate(game_data):
        with g_cols[i]:
            st.markdown(f"""
                <div class="video-card">
                    <img src="{img_url}" style="width:100%; height:120px; object-fit:cover; opacity:0.8;">
                    <div class="card-overlay">
                        <div style="color:#7df9ff; font-weight:700; font-size:18px;">{name}</div>
                        <div style="font-size:12px; color:#e2e8f0;">{desc}</div>
                        <a href="{link}" target="_blank" style="color:#0f172a; background:#7df9ff; padding:5px 15px; border-radius:5px; text-decoration:none; font-weight:bold; margin-top:10px; display:inline-block;">Play</a>
                    </div>
                </div>""", unsafe_allow_html=True)

    # --- QUIZ ---
    st.markdown('<div id="quiz" style="padding-top: 80px;"></div>', unsafe_allow_html=True)
    st.header("🧠 Ultimate Coding Quiz")

    def start_game_logic(level):
        st.session_state.quiz_level = level; st.session_state.quiz_step = 3
        # Set Time Limit
        if level == "Easy": st.session_state.time_limit = 20
        elif level == "Medium": st.session_state.time_limit = 15
        else: st.session_state.time_limit = 10
        
        # 4-Option Questions
        st.session_state.quiz_questions = [
            ("What is the output of print(2**3)?", "6", "8", "9", "Error", "8"),
            ("Which keyword defines a function in Python?", "func", "define", "def", "function", "def"),
            ("Which data type is immutable?", "List", "Dictionary", "Set", "Tuple", "Tuple"),
            ("Who is the father of AI?", "Alan Turing", "John McCarthy", "Elon Musk", "Charles Babbage", "John McCarthy")
        ]
        st.session_state.score = 0; st.session_state.q_index = 0; st.session_state.q_start_time = time.time()

    with st.container():
        # STEP 0: START
        if st.session_state.quiz_step == 0:
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns([1, 2, 1])
            with c2:
                if st.button("🚀 START QUIZ", use_container_width=True):
                    st.session_state.quiz_step = 1
                    st.rerun()

        # STEP 1: NAME
        elif st.session_state.quiz_step == 1:
            st.subheader("👤 Enter Your Name")
            with st.form("name_form"):
                name = st.text_input("Name:")
                if st.form_submit_button("Next ➡") and name:
                    st.session_state.player_name = name
                    st.session_state.quiz_step = 2
                    st.rerun()

        # STEP 2: TOPIC & LEVEL
        elif st.session_state.quiz_step == 2:
            st.subheader(f"👋 Hi {st.session_state.player_name}! Select Topic & Level:")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Choose Topic:**")
                # Using simple buttons for topic selection
                topic_cols = st.columns(3)
                if topic_cols[0].button("Python"): st.session_state.quiz_topic = "Python"
                if topic_cols[1].button("C++"): st.session_state.quiz_topic = "C++"
                if topic_cols[2].button("AI"): st.session_state.quiz_topic = "AI"
            
            with c2:
                st.markdown("**Choose Difficulty:**")
                diff_cols = st.columns(3)
                if diff_cols[0].button("🟢 Easy"): start_game_logic("Easy"); st.rerun()
                if diff_cols[1].button("🟡 Medium"): start_game_logic("Medium"); st.rerun()
                if diff_cols[2].button("🔴 Hard"): start_game_logic("Hard"); st.rerun()

        # STEP 3: GAME LOOP
        elif st.session_state.quiz_step == 3:
            q_limit = len(st.session_state.quiz_questions)
            
            if st.session_state.q_index < q_limit:
                q_data = st.session_state.quiz_questions[st.session_state.q_index]
                question = q_data[0]
                options = q_data[1:5]
                correct_ans = q_data[5]
                
                elapsed = time.time() - st.session_state.q_start_time
                remaining = int(st.session_state.time_limit - elapsed)
                
                if remaining <= 0:
                    st.error(f"⏰ Time Up! The correct answer was: {correct_ans}")
                    time.sleep(2)
                    st.session_state.q_index += 1
                    st.session_state.q_start_time = time.time()
                    st.rerun()

                st.markdown(f"""<div class="scoreboard"><span>Topic: {st.session_state.quiz_topic}</span><span>Score: {st.session_state.score}</span><span style="color:#ff4b4b">⏳ {remaining}s</span></div>""", unsafe_allow_html=True)
                
                if st.session_state.last_feedback:
                    color = "#4ade80" if "Awesome" in st.session_state.last_feedback else "#f87171"
                    st.markdown(f'<div class="feedback-box" style="background:{color}22; color:{color};">{st.session_state.last_feedback}</div>', unsafe_allow_html=True)

                st.markdown(f"<div class='big-question'>{question}</div>", unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                c3, c4 = st.columns(2)
                
                def handle_click(selected):
                    if selected == "Error":
                        st.balloons()
                        st.session_state.last_feedback = "🎉 SECRET WIN! +9999 Points!"
                        st.session_state.score += 9999
                    elif selected == correct_ans:
                        st.session_state.score += 2
                        st.session_state.last_feedback = "Awesome! The answer is correct."
                    else:
                        st.session_state.last_feedback = f"Ooh! The answer is wrong. Better luck next time. (Answer: {correct_ans})"
                    
                    time.sleep(1.5)
                    st.session_state.q_index += 1
                    st.session_state.q_start_time = time.time()
                    st.rerun()

                if c1.button(options[0], use_container_width=True): handle_click(options[0])
                if c2.button(options[1], use_container_width=True): handle_click(options[1])
                if c3.button(options[2], use_container_width=True): handle_click(options[2])
                if c4.button(options[3], use_container_width=True): handle_click(options[3])
                
                time.sleep(0.5) 
                st.rerun()

            else:
                st.balloons()
                st.markdown(f"""
                <div style="text-align:center; padding:50px; background:rgba(255,255,255,0.1); border-radius:20px;">
                    <h1>🎉 QUIZ COMPLETED!</h1>
                    <h2>Final Score: {st.session_state.score}</h2>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🔄 Play Again", use_container_width=True):
                    st.session_state.quiz_step = 0
                    st.session_state.score = 0
                    st.session_state.last_feedback = ""
                    st.rerun()