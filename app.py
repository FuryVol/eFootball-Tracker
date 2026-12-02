import streamlit as st
import easyocr
import json
import os
from PIL import Image
import io

# --- Configuration ---
# Note: On Streamlit Cloud, we can't easily write to the local filesystem permanently.
# We use the Session State to keep data during your session, and Export/Import for saving.
if 'data' not in st.session_state:
    st.session_state.data = {"players": [], "matches": []}

# Initialize OCR
@st.cache_resource
def load_reader():
    return easyocr.Reader(['en'])

reader = load_reader()

# --- Functions ---
def add_player(name):
    if name and name not in st.session_state.data["players"]:
        st.session_state.data["players"].append(name)
        return True
    return False

def remove_player(name):
    if name in st.session_state.data["players"]:
        st.session_state.data["players"].remove(name)
        return True
    return False

def get_stats():
    stats = {}
    for p in st.session_state.data["players"]:
        stats[p] = {"wins": 0, "losses": 0, "draws": 0, "gf": 0, "ga": 0, "scored": 0}
    
    for m in st.session_state.data["matches"]:
        stats[m.get("p1", "")].gf += m.get("s1", 0)
        stats[m.get("p1", "")].ga += m.get("s2", 0)
        stats[m.get("p2", "")].gf += m.get("s2", 0)
        stats[m.get("p2", "")].ga += m.get("s1", 0)

        if m.get("s1", 0) > m.get("s2", 0):
            stats[m.get("p1", "")]["wins"] += 1
            stats[m.get("p2", "")]["losses"] += 1
        elif m.get("s1", 0) < m.get("s2", 0):
            stats[m.get("p1", "")]["losses"] += 1
            stats[m.get("p2", "")]["wins"] += 1
        else:
            stats[m.get("p1", "")]["draws"] += 1
            stats[m.get("p2", "")]["draws"] += 1

        for s in m.get("scorers1", []):
            if s in stats: stats[s]["scored"] += 1
        for s in m.get("scorers2", []):
            if s in stats: stats[s]["scored"] += 1
    return stats

# --- UI ---
st.title("eFootball Pro Tracker")

# Sidebar - Data Management
with st.sidebar:
    st.header("Data Management")
    new_p = st.text_input("Add Player Name")
    if st.button("Add Player"):
        add_player(new_p)
        st.rerun()

    del_p = st.text_input("Remove Player Name")
    if st.button("Remove Player"):
        remove_player(del_p)
        st.rerun()

    st.divider()
    st.subheader("Squad Scan")
    uploaded_file = st.file_uploader("Upload Squad Screenshot", type=["jpg", "png", "jpeg"])
    
    if uploaded_file is not None:
        if st.button("Scan Squad"):
            with st.spinner("Scanning image..."):
                img = Image.open(uploaded_file)
                results = reader.readtext(img)
                names = []
                for (bbox, text, prob) in results:
                    clean = text.strip()
                    if len(clean) > 2 and clean.upper() not in ["SCORE", "TIME", "MATCH", "GOAL"]:
                        names.append(clean)
                
                unique_names = list(set(names))
                new_found = [n for n in unique_names if n not in st.session_state.data["players"]]
                
                if new_found:
                    st.write(f"**Found {len(new_found)} new players:**")
                    for n in new_found:
                        if st.button(f"Add {n}", key=f"add_{n}"):
                            add_player(n)
                            st.rerun()
                else:
                    st.success(f"Found {len(unique_names)} players in squad.")

    st.divider()
    st.subheader("Save/Load")
    if st.button("Export Data (Download JSON)"):
        json_str = json.dumps(st.session_state.data)
        st.download_button("Click to Download", json_str, "efootball_data.json", "application/json")
    
    if st.button("Import Data (Upload JSON)"):
        uploaded_json = st.file_uploader("Choose JSON file", type="json")
        if uploaded_json:
            content = uploaded_json.read().decode("utf-8")
            st.session_state.data = json.loads(content)
            st.success("Data Loaded!")
            st.rerun()

# Main Content
tab1, tab2 = st.tabs(["Log Match", "Statistics"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        p1 = st.selectbox("Player 1", options=st.session_state.data["players"], index=0 if st.session_state.data["players"] else None)
        s1 = st.number_input("Score 1", min_value=0, step=1)
    with col2:
        p2 = st.selectbox("Player 2", options=st.session_state.data["players"], index=1 if len(st.session_state.data["players"]) > 1 else None)
        s2 = st.number_input("Score 2", min_value=0, step=1)

    if p1 and p2 and s1 and s2:
        st.write("Select Scorers:")
        c1, c2 = st.columns(2)
        s1_list = []
        s2_list = []
        
        # This part is tricky in Streamlit because buttons don't persist state well.
        # We'll use a text input for scorers or a multiselect.
        # Using multiselect for a better experience:
        s1_list = st.multiselect(f"Scorers for {p1}", options=st.session_state.data["players"])
        s2_list = st.multiselect(f"Scorers for {p2}", options=st.session_state.data["players"])

        if st.button("Record Match"):
            data_manager = None # Placeholder for the logic
            match = {
                "p1": p1, "p2": p2, "s1": s1, "s2": s2,
                "scorers1": s1_list, "scorers2": s2_list,
                "date": str(datetime.now())
            }
            st.session_state.data["matches"].append(match)
            st.success("Match Recorded!")
            st.rerun()

with tab2:
    stats = get_stats()
    # Display stats in a grid
    cols = st.columns(3)
    for i, (player, s) in enumerate(stats.items()):
        with cols[i % 3]:
            st.info(f"**{player}**")
            st.write(f"W:{s['wins']} L:{s['losses']} D:{s['draws']}")
            st.write(f"GF:{s['gf']} | GA:{s['ga']}")
            st.write(f"Total Scored: {s['scored']}")

    st.divider()
    st.subheader("Match History")
    history = st.session_state.data["matches"]
    for m in reversed(history):
        st.write(f"[{m['date']}] {m['p1']} {m['s1']} - {m['s2']} {m['p2']} | Scorers: {m['scorers1']}, {m['scorers2']}")
