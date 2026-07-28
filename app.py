import streamlit as st
import sqlite3
from datetime import datetime
import time
import pandas as pd
import pydeck as pdk
import hashlib
import random
import plotly.graph_objects as go
import numpy as np

# محاولة استيراد مكتبة التحديث التلقائي الحية لحركة النظام
try:
    from streamlit_autorefresh import st_autorefresh
except ImportError:
    pass

# النواة المطورة لإدارة قاعدة البيانات مع ميزة الإصلاح الذاتي وإدارة الحظر الأمني
class LocalDatabase:
    @staticmethod
    def init_db():
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        
        # فحص جودة الهيكل للتأكد من وجود عمود الحظر Is_Banned وعمود الـ Ticket_ID
        try:
            c.execute("SELECT Is_Banned FROM tickets LIMIT 1")
        except sqlite3.OperationalError:
            c.execute('''DROP TABLE IF EXISTS tickets''')
            
        c.execute('''CREATE TABLE IF NOT EXISTS tickets (Ticket_ID TEXT PRIMARY KEY, Seat_Class TEXT, Is_Banned INTEGER DEFAULT 0)''')
        
        # التذاكر الافتراضية للتجربة داخل النظام
        demo_tickets = [("NEXUS-VIP-777", "V", 0), ("NEXUS-A1-101", "A", 0), ("NEXUS-B2-202", "B", 0), ("NEXUS-C3-303", "C", 0)]
        for tid, cls, ban in demo_tickets:
            try: 
                c.execute("INSERT INTO tickets VALUES (?, ?, ?)", (tid, cls, ban))
            except sqlite3.IntegrityError: 
                pass
        conn.commit()
        conn.close()

    @staticmethod
    def get_ticket_info(ticket_id):
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        c.execute("SELECT Seat_Class, Is_Banned FROM tickets WHERE Ticket_ID=?", (ticket_id,))
        row = c.fetchone()
        conn.close()
        return {'Seat_Class': row[0], 'Is_Banned': row[1]} if row else None

    @staticmethod
    def update_ban_status(ticket_id, is_banned):
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        c.execute("UPDATE tickets SET Is_Banned=? WHERE Ticket_ID=?", (is_banned, ticket_id))
        conn.commit()
        conn.close()

db = LocalDatabase()

# إعداد الصفحة وتكوين المظهر العام
st.set_page_config(page_title="NEXUS Global Matrix OS", layout="wide", initial_sidebar_state="expanded")

# تفعيل النبض الحي - تحديث الشاشة والبيانات تلقائياً كل 4 ثوانٍ
if 'current_page' in st.session_state and st.session_state['current_page'] == 'dashboard':
    try:
        st_autorefresh(interval=4000, key="nexus_pulse_matrix")
    except:
        pass

# دالة لتجهيز حالة التطبيق الافتراضية والديناميكية
def init_state():
    defaults = {
        'current_page': 'league_selection',
        'selected_league': None,
        'scanned_tickets': {}, 'revenue': 0,
        'emergency_mode': False, 'cyber_attack_mode': False, 'blockchain_ledger': [],
        'structural_load': {"A": 20, "B": 25, "C": 18, "D": 22},
        'gate_status': {"A": True, "B": True, "C": True, "D": True},
        'roof_override': 'Auto',
        'ticket_prices': {'V': 150, 'A': 80, 'B': 50, 'C': 30, 'D': 30},
        'riot_alarm': False, 'screen_msg': "WELCOME TO NEXUS GLOBAL STADIUM",
        'system_logs': [f"[{datetime.now().strftime('%T')}] Global Matrix Activated."],
        'lang': 'AR',
        'match_minute': 10,
        'current_event': "الملعب هادئ - انسيابية كاملة للجماهير"
    }
    for k, v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v

init_state()
db.init_db()

# محاكاة تحديث أحداث المباراة الحية والبيانات المتغيرة تلقائياً مع كل نبضة
if st.session_state.current_page == 'dashboard':
    st.session_state.match_minute += random.choice([0, 1])
    if st.session_state.match_minute > 90: st.session_state.match_minute = 1
    
    events_pool = [
        "هجمة مرتدة خطيرة لصالح الفريق المضيف!",
        "⚽ هدددددف! المدرجات تشتعل بالهتاف والأهازيج!",
        "ركلة ركنية تحت تنظيم أمني مكثف عند القطاع B.",
        "تبديل لاعب وسط، دخول بديل رقم 10.",
        "الحجم المروري حول الملعب مستقر والمواقف ممتلئة بنسبة 72%",
        "بطاقة صفراء على مدافع الفريق الضيف."
    ]
    if random.random() > 0.7:
        st.session_state.current_event = random.choice(events_pool)
    
    # تحديث عشوائي طفيف للأحمال لتبدو الحصائيات حية ونبضية
    for sector in ["A", "B", "C", "D"]:
        st.session_state.structural_load[sector] = max(10, min(95, st.session_state.structural_load[sector] + random.randint(-2, 3)))

lang = st.session_state.lang

# قاموس الترجمة الثنائي لغات
T = {
    'EN': {
        'title': '🌐 NEXUS OS', 'menu1': '📱 Quantum Fan Node', 'menu2': '⚡ Cyber Gates', 'menu3': '📊 Digital Twin', 'menu4': '⚙️ Strategic Core',
        'safe': '🛰️ NETWORK SECURED', 'warn': '⚠️ AIR-GAPPED MODE', 'evac': '⚠️ CRITICAL: EVACUATION PROTOCOL',
        'ticket_prompt': 'Enter Matrix Sequence (Try: NEXUS-VIP-777):', 'seat_map': 'Tactical Full Stadium Map', 'roof_open': 'Roof: OPEN 🌤️', 'roof_closed': 'Roof: SECURED 🌧️',
        'parking': 'Smart Parking Matrix', 'cheer': 'Acoustic Resonance (dB)', 'influx': '📥 INFLUX', 'outflux': '📤 OUTFLUX',
        'admin_tabs': ["🎟️ Tickets & Ban", "📹 Surveillance", "🚁 Drone Fleet", "💰 Financials", "🚧 Gates Control", "🖥️ System", "🚨 Riot Control", "📡 Comms", "⚡ Energy Grid", "🚑 EMS Dispatch", "🤖 Sentinel AI", "📊 Logs", "🍔 Inventory"]
    },
    'AR': {
        'title': '🌐 نظام نكسوس', 'menu1': '📱 عقدة المشجع', 'menu2': '⚡ البوابات السيبرانية', 'menu3': '📊 التوأم الرقمي', 'menu4': '⚙️ النواة الاستراتيجية',
        'safe': '🛰️ الشبكة مؤمنة', 'warn': '⚠️ وضع العزل السيبراني', 'evac': '⚠️ حرج: بروتوكول الإخلاء النشط',
        'ticket_prompt': 'أدخل تسلسل التذكرة (تجربة: NEXUS-VIP-777):', 'seat_map': 'الخريطة التكتيكية للملعب', 'roof_open': 'السقف: مفتوح 🌤️', 'roof_closed': 'السقف: مغلق للطقس 🌧️',
        'parking': 'مصفوفة المواقف الذكية', 'cheer': 'الرنين الصوتي للملعب (ديسيبل)', 'influx': '📥 دخول', 'outflux': '📤 خروج',
        'admin_tabs': ["🎟️ إدارة وحظر التذاكر", "📹 المراقبة الحية", "🚁 أسطول الدرون", "💰 المالية والأسعار", "🚧 التحكم بالبوابات", "🖥️ النظام", "🚨 الشغب", "📡 الاتصالات", "⚡ الطاقة", "🚑 الإسعاف", "🤖 الذكاء الاصطناعي", "📊 السجل", "🍔 المخزون"]
    }
}
L = T[lang]

def log_event(msg): st.session_state.system_logs.append(f"[{datetime.now().strftime('%T')}] {msg}")

# بناء الواجهة الرسومية وأنماط الـ CSS النبضية (Live Pulsing CSS)
def apply_styles():
    c_mode, e_mode, r_mode = st.session_state.cyber_attack_mode, st.session_state.emergency_mode, st.session_state.riot_alarm
    color_text = "#0f172a"
    border_color = "#ce1126" if (c_mode or e_mode or r_mode) else "#007a3d"
    direction = "rtl" if lang == "AR" else "ltr"
    
    st.markdown(f"""
    <style>
    @keyframes pulse-green {{ 0% {{ box-shadow: 0 0 0 0 rgba(0, 122, 61, 0.5); }} 70% {{ box-shadow: 0 0 0 10px rgba(0, 122, 61, 0); }} 100% {{ box-shadow: 0 0 0 0 rgba(0, 122, 61, 0); }} }}
    @keyframes glow-red {{ 0% {{ border-color: #ce1126; box-shadow: 0 0 5px #ce1126; }} 50% {{ border-color: #ff4d4d; box-shadow: 0 0 20px #ff4d4d; }} 100% {{ border-color: #ce1126; box-shadow: 0 0 5px #ce1126; }} }}
    
    .stApp {{ background: linear-gradient(rgba(241, 245, 249, 0.92), rgba(241, 245, 249, 0.92)), url('https://images.unsplash.com/photo-1522778119026-d647f0596c20?q=80&w=2070') no-repeat center center fixed; background-size: cover; font-family: 'Segoe UI', sans-serif; color: {color_text}; }}
    .block-container {{ padding-top: 50px !important; direction: {direction}; }}
    {"section[data-testid='stSidebar'] {display: none;}" if st.session_state.current_page == 'league_selection' else ""}
    
    .title-box {{ text-align: center; background: rgba(255,255,255,0.85); backdrop-filter: blur(12px); padding: 18px; border-radius: 12px; border-top: 5px solid {border_color}; box-shadow: 0 8px 32px rgba(31, 38, 135, 0.1); margin-bottom: 20px; }}
    .ticker-bar {{ background: #1e3a8a; color: #f8fafc; padding: 10px; border-radius: 8px; font-weight: bold; text-align: center; margin-bottom: 20px; border-left: 5px solid #22c55e; animation: pulse-green 2s infinite; }}
    .metric-card {{ background: rgba(255,255,255,0.8); backdrop-filter: blur(8px); padding: 15px; border-radius: 12px; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border-left: 4px solid #1e3a8a; animation: pulse-green 3s infinite; }}
    
    /* مصفوفة الكاميرات المحدثة بصور خلفية مدمجة بجودة سينمائية هود */
    .cctv-box {{ border: 2px solid #334155; border-radius: 12px; color: #34d399; font-family: monospace; padding: 15px; height: 180px; position: relative; box-shadow: 0 4px 20px rgba(0,0,0,0.4); text-shadow: 1px 1px 3px black; font-weight: bold; }}
    .cctv-live {{ position: absolute; top: 12px; right: 12px; background: #ef4444; width: 10px; height: 10px; border-radius: 50%; box-shadow: 0 0 8px #ef4444; animation: blink 1s infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
    .ledger-log {{ background: rgba(15, 23, 42, 0.95); font-family: 'Consolas', monospace; color: #34d399; padding: 15px; border-radius: 12px; font-size: 13px; max-height: 200px; overflow-y: auto; }}
    
    .stButton>button {{ background: linear-gradient(90deg, #1e3a8a, #007a3d) !important; color: white !important; font-weight: bold !important; border-radius: 8px !important; width: 100%; padding: 10px; border: none; transition: 0.2s; }}
    .stButton>button:hover {{ transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,0,0,0.15); }}
    </style>
    """, unsafe_allow_html=True)

apply_styles()

# 1. واجهة اختيار البطولة والملعب السحابي
if st.session_state.current_page == 'league_selection':
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("<div style='background: rgba(255,255,255,0.8); backdrop-filter: blur(15px); padding: 40px; border-radius: 20px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); border: 1px solid rgba(255,255,255,0.4); text-align:center;'>", unsafe_allow_html=True)
    st.markdown("<h1 style='font-size: 40px; color: #1e3a8a; font-weight: 900; margin-bottom:10px;'>🌐 NEXUS GLOBAL TICKET MATRIX</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #475569; font-size:18px; margin-bottom: 40px;'>منظومة العمليات والتوأم الرقمي لإدارة تدفق الملاعب العالمية الذكية 2026</p>", unsafe_allow_html=True)
    
    def select_league(league_name):
        st.session_state.selected_league = league_name
        st.session_state.current_page = 'dashboard'
        log_event(f"Matrix connected to {league_name} interface.")
        st.rerun()

    if st.button("🏆 كأس العالم لكرة القدم 2026 (FIFA World Cup 2026)"): select_league("World Cup")
    st.markdown("<hr style='border-top: 1px dashed #cbd5e1; margin: 25px 0;'>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🌍 دوري أبطال أوروبا"): select_league("Champions League")
    with col2:
        if st.button("🏴󠁧󠁢󠁥󠁮󠁧󠁿 الدوري الإنجليزي الممتاز"): select_league("Premier League")
    with col3:
        if st.button("🇪🇸 الدوري الإسباني"): select_league("La Liga")
    st.markdown("</div>", unsafe_allow_html=True)

# 2. اللوحة الموحدة لغرفة العمليات المشتركة
elif st.session_state.current_page == 'dashboard':
    # الشريط الإخباري الحي المتغير تلقائياً
    st.markdown(f"""
    <div class="ticker-bar">
        ⚡ أحداث المباراة الحية المستلمة الآن [الدقيقة {st.session_state.match_minute}]: {st.session_state.current_event}
    </div>
    """, unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown(f"<h2 style='text-align: center; color:#1e3a8a;'>{L['title']}</h2>", unsafe_allow_html=True)
        st.markdown(f"<div style='text-align:center; color:#007a3d; font-weight:bold; margin-bottom: 15px; font-size: 16px;'>📍 {st.session_state.selected_league} Hub</div>", unsafe_allow_html=True)
        
        sb1, sb2 = st.columns(2)
        if sb1.button("🌐 EN/AR"):
            st.session_state.lang = "EN" if lang == "AR" else "AR"
            st.rerun()
        if sb2.button("🔙 الخروج"):
            st.session_state.current_page = 'league_selection'
            st.rerun()
            
        st.markdown("---")
        menu_choice = st.radio("", [L['menu1'], L['menu2'], L['menu3'], L['menu4']])
        st.markdown("---")
        
        if st.session_state.cyber_attack_mode: st.markdown(f"<div style='background:#ce1126; color:white; padding:12px; text-align:center; font-weight:bold; border-radius:8px;'>{L['warn']}</div>", unsafe_allow_html=True)
        elif st.session_state.emergency_mode: st.markdown(f"<div style='background:#ce1126; color:white; padding:12px; text-align:center; font-weight:bold; border-radius:8px;'>{L['evac']}</div>", unsafe_allow_html=True)
        else: st.markdown(f"<div style='background:#007a3d; color:white; padding:12px; text-align:center; font-weight:bold; border-radius:8px;'>{L['safe']}</div>", unsafe_allow_html=True)

    # دالة خريطة التوزيع التكتيكي للمقاعد والمشجعين
    def plot_stadium_map(highlight_seat=None, highlight_sector=None):
        fig = go.Figure()
        fig.add_shape(type="rect", x0=-45, y0=-25, x1=45, y1=25, fillcolor="#0f766e", line=dict(color="white", width=2))
        fig.add_shape(type="line", x0=0, y0=-25, x1=0, y1=25, line=dict(color="white", width=2))
        fig.add_shape(type="circle", x0=-8, y0=-8, x1=8, y1=8, line=dict(color="white", width=2))
        
        x_coords, y_coords, colors, sizes, hover_texts = [], [], [], [], []
        def build_sector_block(x_range, y_range, s_name):
            for x in x_range:
                for y in y_range:
                    x_coords.append(x)
                    y_coords.append(y)
                    colors.append("#a855f7" if s_name=='V' else ("#22c55e" if random.random()>0.3 else "#94a3b8"))
                    sizes.append(6)
                    hover_texts.append(f"{s_name} - Seat ({x}, {y})")

        build_sector_block(range(-60, 61, 5), range(30, 43, 3), "Sector C")
        build_sector_block(range(-60, 61, 5), range(-42, -29, 3), "Sector A")
        build_sector_block(range(-80, -51, 4), range(-20, 21, 4), "Sector B")
        build_sector_block(range(52, 81, 4), range(-20, 21, 4), "Sector D")
        build_sector_block(range(-15, 16, 3), range(-28, -24, 2), "V")

        x_arr, y_arr, c_arr, s_arr, t_arr = np.array(x_coords), np.array(y_coords), np.array(colors), np.array(sizes), np.array(hover_texts)
        if highlight_sector:
            indices = [i for i, txt in enumerate(t_arr) if txt.startswith(highlight_sector)]
            if indices:
                t_idx = indices[highlight_seat % len(indices)]
                c_arr[t_idx] = "#ef4444"; s_arr[t_idx] = 22
                t_arr[t_idx] = f"🎯 مقعدك المحجوز هنا ({highlight_sector})"

        fig.add_trace(go.Scatter(x=x_arr, y=y_arr, mode='markers', marker=dict(size=s_arr, color=c_arr, line=dict(width=0.5, color='#fff')), text=t_arr, hoverinfo='text'))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', xaxis=dict(visible=False, range=[-90, 90]), yaxis=dict(visible=False, range=[-55, 55]), margin=dict(l=0,r=0,t=0,b=0), height=400, showlegend=False)
        return fig

    # ======= الخيار الأول: عقدة المشجع الذكية (Fan Node) =======
    if menu_choice == L['menu1']:
        st.markdown(f'<div class="title-box"><h1>{L["menu1"]}</h1></div>', unsafe_allow_html=True)
        ticket = st.text_input(L['ticket_prompt'], key="fan_ticket_seq")
        
        if ticket:
            info = db.get_ticket_info(ticket.strip())
            if info:
                if info['Is_Banned'] == 1:
                    st.error("🚨 حساب هذه التذكرة محظور أمنياً من النظام ولا يمكن عرض بياناته!")
                else:
                    s_char = info['Seat_Class'].upper()
                    s_hash = int(hashlib.md5(ticket.encode()).hexdigest(), 16)
                    seat_num = s_hash % 120
                    
                    col1, col2 = st.columns([4, 6])
                    with col1:
                        st.success("تم التحقق من التسلسل بنجاح.")
                        st.markdown(f"""
                        <div style="background: #1e1b4b; color: white; border-right: 5px solid #a855f7; padding: 20px; border-radius: 12px; text-align: left; direction: ltr;">
                            <h4 style="margin:0; color:#f472b6;">NEXUS DIGIPASS 2026</h4>
                            <hr style="border-color:#3730a3;">
                            <p style="margin:5px 0;"><b>HOLDER TICKET:</b> {ticket.upper()}</p>
                            <p style="margin:5px 0;"><b>GATE SECTOR:</b> SECTOR {s_char}</p>
                            <p style="margin:5px 0;"><b>SEAT ALLOCATION:</b> #{seat_num}</p>
                            <p style="margin:5px 0; color:#4ade80;"><b>STATUS:</b> ACTIVE / VERIFIED</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if s_char == 'V':
                            st.markdown("<br>", unsafe_allow_html=True)
                            with st.expander("✨ القائمة الرقمية لخدمة كبار الشخصيات (In-Seat Delivery)", expanded=True):
                                st.caption("اختر وجبتك المفضلة لتوصيلها إلى مقعدك فوراً عبر طاقم ضيافة القطاع V:")
                                vc1, vc2 = st.columns(2)
                                if vc1.button("☕ إسبريسو فاخر"): st.toast("تم تأكيد الطلب، جاري إرساله لمقعدك عبر النظام!", icon="☕")
                                if vc2.button("🍔 وجبة نكسوس الخفيفة"): st.toast("جاري التجهيز في المطبخ الفرعي للقطاع VIP!", icon="🍔")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        with st.expander("🎮 شارك في توقع النتيجة (Fan Engagement)"):
                            st.text_input("توقعك لنتيجة اللقاء النهائية:")
                            if st.button("إرسال التوقع للمصفوفة"): st.success("تم إرسال توقعك، ستحصل على نقاط ولاء عند المطابقة!")
                    
                    with col2:
                        st.markdown("### 🧭 موقع مقعدك الدقيق على الخريطة")
                        st.plotly_chart(plot_stadium_map(highlight_seat=s_hash, highlight_sector=s_char), use_container_width=True)
            else:
                st.error("عذراً، تسلسل التذكرة المدخل غير مسجل بالمصفوفة الحالية.")

    # ======= الخيار الثاني: البوابات السيبرانية (Cyber Gates) =======
    elif menu_choice == L['menu2']:
        st.markdown(f'<div class="title-box"><h1>{L["menu2"]}</h1></div>', unsafe_allow_html=True)
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown('<div style="text-align:center; font-size:100px; margin-top:20px;">🚧</div>', unsafe_allow_html=True)
        with col2:
            gate_input = st.text_input(L['ticket_prompt'], key="gate_scan_input")
            b1, b2 = st.columns(2)
            
            if b1.button(L['influx']) and gate_input:
                clean_id = gate_input.strip()
                if clean_id in st.session_state.scanned_tickets:
                    st.error("🚨 تذكرة مكررة! تم تسجيل الدخول بها مسبقاً في المنظومة.")
                else:
                    info = db.get_ticket_info(clean_id)
                    if info:
                        if info['Is_Banned'] == 1:
                            st.error("🚨 حظر أمني حرج! هذه التذكرة تم حظرها مركزياً ويمنع حاملها من الدخول.")
                            log_event(f"SECURITY ALERT: Banned Ticket Tried Entry -> ID: {clean_id}")
                        else:
                            sec = info['Seat_Class'].upper()
                            if not st.session_state.gate_status.get(sec, True):
                                st.error(f"🚨 البوابة {sec} مغلقة حالياً بأمر من الإدارة العليا للأمن.")
                            else:
                                st.session_state.scanned_tickets[clean_id] = {'time': datetime.now().strftime("%T"), 'sector': sec}
                                st.session_state.revenue += st.session_state.ticket_prices.get(sec, 30)
                                st.session_state.blockchain_ledger.append(f"[{datetime.now().strftime('%T')}] INFLUX SECURED -> ID: {clean_id} | SEC: {sec}")
                                st.success(f"✓ تم التصريح بالدخول: القطاع {sec} - استمتع باللقاء!")
                    else: st.error("🚨 تذكرة غير صالحة أو غير معرفة سيبرانياً.")
            
            if b2.button(L['outflux']) and gate_input:
                clean_id = gate_input.strip()
                if clean_id in st.session_state.scanned_tickets:
                    del st.session_state.scanned_tickets[clean_id]
                    st.session_state.blockchain_ledger.append(f"[{datetime.now().strftime('%T')}] OUTFLUX REGISTERED -> ID: {clean_id}")
                    st.success("✓ تم تسجيل الخروج بنجاح. رافقتكم السلامة.")
                else:
                    st.warning("هذه التذكرة لم تسجل دخول أساساً في مصفوفة الاستيعاب.")

    # ======= الخيار الثالث: التوأم الرقمي الحي (Digital Twin) =======
    elif menu_choice == L['menu3']:
        st.markdown(f'<div class="title-box"><h1>{L["menu3"]}</h1></div>', unsafe_allow_html=True)
        
        m1, m2, m3, m4 = st.columns(4)
        count = len(st.session_state.scanned_tickets)
        m1.markdown(f"<div class='metric-card'><h4>👥 إجمالي الحضور الحالي</h4><h2>{count} / 80,000</h2></div>", unsafe_allow_html=True)
        m2.markdown(f"<div class='metric-card'><h4>📊 معدل التدفق</h4><h2>{round((count/80000)*100, 2)}%</h2></div>", unsafe_allow_html=True)
        m3.markdown(f"<div class='metric-card'><h4>⚡ كفاءة شبكة الطاقة</h4><h2>{random.randint(88, 96)}%</h2></div>", unsafe_allow_html=True)
        m4.markdown(f"<div class='metric-card'><h4>💰 الإيرادات اللحظية</h4><h2>${st.session_state.revenue}</h2></div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("### 🌤️ مستشعرات البيئة والطقس الميداني (Environmental Matrix)")
        e1, e2, e3 = st.columns(3)
        e1.metric(label="🌡️ حرارة أرضية العشب", value="21.4 °C", delta="-0.3 °C")
        e2.metric(label="💧 الرطوبة النسبية داخل الملعب", value="52%", delta="+1%")
        e3.metric(label="💨 سرعة الرياح المحيطية", value="14 km/h", delta="-2 km/h")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown(f"### 🔊 {L['cheer']}")
            base_db = 108 if "هددددف" in st.session_state.current_event else random.randint(75, 96)
            fig_db = go.Figure(go.Indicator(mode="gauge+number", value=base_db, gauge={'axis': {'range': [0, 130]}, 'bar': {'color': "#1e3a8a"}, 'steps': [{'range': [100, 130], 'color': "#ef4444"}]}))
            fig_db.update_layout(height=220, margin=dict(l=10,r=10,t=10,b=10), paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_db, use_container_width=True)
        with col_g2:
            st.markdown(f"### 🚗 {L['parking']}")
            st.markdown(f"<div class='metric-card' style='margin-bottom:10px;'>🔌 مواقف الشحن الكهربائي (EV): {random.randint(310, 340)}/500</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='metric-card'>🚗 مواقف الجماهير العامة: {random.randint(5800, 6200)}/8000</div>", unsafe_allow_html=True)

        st.markdown("<br>### 🗺️ التوزيع ثلاثي الأبعاد للأحمال الهيكلية (3D Load Map)", unsafe_allow_html=True)
        loads = [st.session_state.structural_load['A'], st.session_state.structural_load['B'], st.session_state.structural_load['C'], st.session_state.structural_load['D']]
        map_df = pd.DataFrame({
            "sector": ["Sector A", "Sector B", "Sector C", "Sector D"],
            "lat": [40.4535, 40.4525, 40.4530, 40.4520],
            "lon": [-3.6885, -3.6880, -3.6890, -3.6875],
            "elevation": loads
        })
        v_state = pdk.ViewState(latitude=40.453, longitude=-3.688, zoom=16, pitch=45)
        layer = pdk.Layer('ColumnLayer', data=map_df, get_position='[lon, lat]', get_elevation='elevation', elevation_scale=4, radius=35, get_fill_color=['elevation * 2.5', 50, 160, 180], pickable=True)
        st.pydeck_chart(pdk.Deck(initial_view_state=v_state, layers=[layer]))

    # ======= الخيار الرابع: النواة الاستراتيجية والإدارة العليا (Strategic Core) =======
    elif menu_choice == L['menu4']:
        st.markdown(f'<div class="title-box"><h1>{L["menu4"]}</h1></div>', unsafe_allow_html=True)
        if st.text_input("رمز تخويل الوصول الأمني لجدار الحماية:", type="password", key="root_password_field") == "admin123":
            st.success("تم تأكيد الهوية الأمنية - تم فتح صلاحيات الإدارة العليا.")
            
            c1, c2, c3, c4 = st.columns(4)
            if c1.button("🚨 محاكاة هجوم سيبراني (Cyber Lock)"): st.session_state.cyber_attack_mode = True; st.rerun()
            if c2.button("🟢 تصفير وإنعاش الأمن"): st.session_state.cyber_attack_mode = False; st.rerun()
            if c3.button("🔥 تفعيل إخلاء اضطراري"): st.session_state.emergency_mode = not st.session_state.emergency_mode; st.rerun()
            with c4:
                rf = st.selectbox("التحكم بسقف الملعب", ["Auto", "Open", "Closed"], index=["Auto", "Open", "Closed"].index(st.session_state.roof_override))
                if rf != st.session_state.roof_override: st.session_state.roof_override = rf; st.rerun()
            
            st.markdown("<br>", unsafe_allow_html=True)
            tabs = st.tabs(L['admin_tabs'])
            
            # 1. تبويب التذاكر (محدث بالكامل: إضافة وحظر التذاكر)
            with tabs[0]:
                st.markdown("### 🎟️ مصفوفة إدارة التذاكر وحالة الحظر")
                tc1, tc2 = st.columns(2)
                with tc1:
                    st.markdown("#### ➕ إضافة وتوليد تذكرة جديدة")
                    t_id = st.text_input("سلسلة التذكرة الفورية (مثال: NEXUS-A1-2026):")
                    t_cls = st.selectbox("فئة القطاع المخصص للتذكرة:", ["V", "A", "B", "C", "D"])
                    if st.button("حقن التذكرة في النظام"):
                        if t_id:
                            conn = sqlite3.connect('tickets.db')
                            try:
                                conn.cursor().execute("INSERT INTO tickets VALUES (?,?, 0)", (t_id.strip(), t_cls))
                                conn.commit()
                                st.success(f"✓ تم إصدار التذكرة {t_id} بنجاح للقطاع {t_cls}.")
                                log_event(f"Ticket Created: {t_id} (Sector {t_cls})")
                            except: 
                                st.error("خطأ: التذكرة موجودة مسبقاً بقواعد البيانات.")
                            conn.close()
                with tc2:
                    st.markdown("#### 🚫 نظام الحظر الأمني المركزي")
                    ban_id = st.text_input("أدخل كود التذكرة للحظر/إلغاء الحظر:")
                    bc1, bc2 = st.columns(2)
                    if bc1.button("🛑 تفعيل الحظر الأمني"):
                        if ban_id:
                            db.update_ban_status(ban_id.strip(), 1)
                            st.warning(f"تم إدراج التذكرة {ban_id} في القائمة السوداء.")
                            log_event(f"SECURITY BAN: Ticket {ban_id} Banned.")
                    if bc2.button("🟢 رفع الحظر والعفو"):
                        if ban_id:
                            db.update_ban_status(ban_id.strip(), 0)
                            st.success(f"تم رفع الحظر عن التذكرة {ban_id} وإعادتها للخدمة.")
                            log_event(f"SECURITY UNBAN: Ticket {ban_id} Restored.")
            
            # 2. تبويب كاميرات المراقبة (محدث بصور حية وخلفيات لملاعب حقيقية)
            with tabs[1]:
                st.markdown("#### 📹 مصفوفة بث كاميرات المراقبة الحية (CCTV Live Streams)")
                cc1, cc2, cc3, cc4 = st.columns(4)
                
                with cc1: 
                    st.markdown("""
                    <div class="cctv-box" style="background: linear-gradient(rgba(15,23,42,0.4), rgba(15,23,42,0.7)), url('https://images.unsplash.com/photo-1594470117722-de4b9a02ebed?q=80&w=400') no-repeat center; background-size: cover;">
                        <div class="cctv-live"></div>
                        🎥 CAM 01 - Gate A Entrance<br>
                        <span style="color:#34d399;">[FLOW: INFLUX ACTIVE]</span><br>
                        <span style="color:#94a3b8; font-size:11px;">FPS: 30.00 // RES: 1080p</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                with cc2: 
                    st.markdown("""
                    <div class="cctv-box" style="background: linear-gradient(rgba(15,23,42,0.4), rgba(15,23,42,0.7)), url('https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?q=80&w=400') no-repeat center; background-size: cover;">
                        <div class="cctv-live"></div>
                        🎥 CAM 02 - VIP Luxury Lounge<br>
                        <span style="color:#60a5fa;">[STATUS: SECURED / NO RIOT]</span><br>
                        <span style="color:#94a3b8; font-size:11px;">FPS: 29.94 // SYNC: CLOUD</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                with cc3: 
                    st.markdown("""
                    <div class="cctv-box" style="background: linear-gradient(rgba(15,23,42,0.4), rgba(15,23,42,0.7)), url('https://images.unsplash.com/photo-1508098682722-e99c43a406b2?q=80&w=400') no-repeat center; background-size: cover;">
                        <div class="cctv-live"></div>
                        🎥 CAM 03 - Sector C Stands<br>
                        <span style="color:#f59e0b;">[DENSITY: 88% CAPACITY]</span><br>
                        <span style="color:#94a3b8; font-size:11px;">FPS: 30.00 // THERMAL: ON</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                with cc4: 
                    st.markdown("""
                    <div class="cctv-box" style="background: linear-gradient(rgba(15,23,42,0.4), rgba(15,23,42,0.7)), url('https://images.unsplash.com/photo-1524646349956-1590eacbc313?q=80&w=400') no-repeat center; background-size: cover;">
                        <div class="cctv-live"></div>
                        🎥 CAM 04 - Outer Perimeter<br>
                        <span style="color:#34d399;">[TRAFFIC: STABLE]</span><br>
                        <span style="color:#94a3b8; font-size:11px;">FPS: 25.00 // NIGHT_VISION</span>
                    </div>
                    """, unsafe_allow_html=True)
            
            # 3. تبويب الدرون (محدث ومفعل بكافة خيارات التوجيه والمهمات)
            with tabs[2]:
                st.markdown("#### 🚁 مركز التحكم وتوجيه أسراب الدرون السحابي")
                dc1, dc2, dc3 = st.columns(3)
                with dc1:
                    selected_drone = st.selectbox("اختر الطائرة المسيرة من الأسطول:", ["Drone-Alpha (مسح حراري)", "Drone-Beta (كاميرا بيكسلية)", "Drone-Gamma (إسناد تكتيكي)"])
                with dc2:
                    target_sector = st.selectbox("منطقة الهدف لإرسال الطائرة لها:", ["القطاع المدرج A", "القطاع المدرج B", "القطاع المدرج C", "القطاع المدرج D", "مواقف السيارات الكبرى", "المحيط الخارجي للملعب"])
                with dc3:
                    drone_mission = st.selectbox("نوع المهمة الاستراتيجية التكتيكية:", ["تحليل الكثافة الحرارية والازدحام", "رصد مكافحة الشغب والتدافع", "فحص الأحمال الهيكلية للمدرج"])
                
                if st.button("📡 إرسال وبث أمر التوجيه الفوري"):
                    st.success(f"✓ تم بث الإشارة السيبرانية! طائرة {selected_drone} تتوجه الآن إلى {target_sector} لتنفيذ مأمورية: {drone_mission}.")
                    log_event(f"Drone Command Sent: {selected_drone} deployed to {target_sector} for {drone_mission}.")
            
            # 4. تبويب المالية (محدث بالكامل: تعديل أسعار التذاكر الفوري)
            with tabs[3]:
                st.markdown("#### 💰 التدفقات المالية وتعديل مصفوفة أسعار التذاكر")
                st.metric("صافي العوائد المحققة عبر البوابات السيبرانية حالياً:", f"${st.session_state.revenue}")
                st.markdown("---")
                st.subheader("⚙️ لوحة التحكم بأسعار التذاكر الجارية")
                st.caption("تعديل القيم أدناه يغير تكلفة تذاكر المشجعين الجدد فوراً عند الدخول من البوابات:")
                pc1, pc2, pc3, pc4, pc5 = st.columns(5)
                with pc1: st.session_state.ticket_prices['V'] = pc1.number_input("سعر فئة VIP ($):", value=st.session_state.ticket_prices['V'], step=10)
                with pc2: st.session_state.ticket_prices['A'] = pc2.number_input("سعر قطاع A ($):", value=st.session_state.ticket_prices['A'], step=5)
                with pc3: st.session_state.ticket_prices['B'] = pc3.number_input("سعر قطاع B ($):", value=st.session_state.ticket_prices['B'], step=5)
                with pc4: st.session_state.ticket_prices['C'] = pc4.number_input("سعر قطاع C ($):", value=st.session_state.ticket_prices['C'], step=5)
                with pc5: st.session_state.ticket_prices['D'] = pc5.number_input("سعر قطاع D ($):", value=st.session_state.ticket_prices['D'], step=5)
                st.success("✓ تم ربط مصفوفة الأسعار الجديدة ببوابات الدخول الرقمية بنجاح.")
                
            # 5. تبويب حالة البوابات
            with tabs[4]:
                st.markdown("#### 🚧 التحكم المركزي بحالة البوابات")
                for s in ["A", "B", "C", "D"]:
                    if st.button(f"تبديل حالة بوابة قطاع {s} (الحالية: {'مفتوحة 🔓' if st.session_state.gate_status[s] else 'مغلقة 🔒'})", key=f"gate_btn_{s}"):
                        st.session_state.gate_status[s] = not st.session_state.gate_status[s]
                        st.rerun()
            
            # 6. تشخيص النظام
            with tabs[5]:
                st.markdown("#### 🖥️ نظام تشخيص الخوادم والـ Blockchain Ledger")
                st.json({"Blockchain_Nodes": "STABLE", "Ledger_Blocks": len(st.session_state.blockchain_ledger), "Memory_Load": "24%"})
            
            # 7. مكافحة الشغب
            with tabs[6]:
                st.markdown("#### 🚨 نظام التدخل السريع لمكافحة الشغب")
                if st.button("تفعيل إنذار صوتي لمنع التدافع والصحب"):
                    st.session_state.riot_alarm = not st.session_state.riot_alarm
                    st.rerun()
            
            # 8. الاتصالات والشاشات
            with tabs[7]:
                st.markdown("#### 📡 شاشات العرض العملاقة بالملعب")
                st.session_state.screen_msg = st.text_input("الرسالة الحالية المعروضة للجمهور:", value=st.session_state.screen_msg)
            
            # 9. شبكة الطاقة
            with tabs[8]:
                st.markdown("#### ⚡ التحكم بشبكة أحمال الطاقة الكهربائية")
                st.slider("مستوى كشافات الإضاءة الميدانية الرئيسية %", 0, 100, 100)
            
            # 10. الإسعاف والطوارئ
            with tabs[9]:
                st.markdown("#### 🚑 توجيه سيارات الإسعاف")
                st.selectbox("توجيه فرقة استجابة طبية فورية إلى:", ["القطاع A", "القطاع B", "القطاع C", "القطاع D"])
            
            # 11. تبويب الذكاء الاصطناعي
            with tabs[10]:
                st.markdown("#### 🤖 تقييم وكيل الذكاء الاصطناعي السنتينال (Sentinel AI)")
                st.markdown("📈 **نموذج الذكاء الاصطناعي التنبؤي لكثافة التدفق عند الخروج (Predictive Outflux Intensity):**")
                
                minutes = ["الدقيقة 80", "الدقيقة 85", "الدقيقة 90", "بعد الصافرة بـ 5 د", "بعد الصافرة بـ 15 د"]
                expected_crowd = [4000, 12000, 48000, 18000, 2500]
                
                fig_ai = go.Figure(go.Scatter(x=minutes, y=expected_crowd, mode='lines+markers', line=dict(color='#ce1126', width=3), marker=dict(size=8, color='#1e3a8a')))
                fig_ai.update_layout(height=260, margin=dict(l=20,r=20,t=20,b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_ai, use_container_width=True)
                st.caption("💡 ينصح الذكاء الاصطناعي بفتح بوابات الطوارئ الفرعية للقطاع C عند الدقيقة 85 لتفادي ذروة التدفق المتوقعة.")
            
            # 12. سجل العمليات الأمني البلوكشين
            with tabs[11]:
                st.markdown("#### 📊 السجل الأمني الموحد والمشفر للمصفوفة")
                combined_logs = st.session_state.blockchain_ledger + st.session_state.system_logs
                st.markdown("<div class='ledger-log'>" + "<br>".join(combined_logs[::-1]) + "</div>", unsafe_allow_html=True)
            
            # 13. المخزون والمطاعم
            with tabs[12]:
                st.markdown("#### 🍔 مراقبة مخازن قطاع الأغذية والمشروبات والخدمات اللوجستية")
                st.progress(0.85, text="مخزون الأغذية العام بالملعب: كافٍ ومستقر")