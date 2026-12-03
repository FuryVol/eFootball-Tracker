
import streamlit as st
import json
from datetime import datetime

# --- Data Handling ---
if 'data' not in st.session_state:
    st.session_state.data = {
        "my_team": [], # List of {"name": str, "ovr": int}
        "opponents": {}, # Dict: {Name: {"players": [], "stats": {}}}
        "matches": []
    }

if 'theme_color' not in st.session_state:
    st.session_state.theme_color = "#e94560" # Default accent

def save_data():
    pass

def get_stats_for_opponent(opp_name):
    if opp_name not in st.session_state.data["opponents"]:
        return None
    
    stats = {
        "wins": 0, "losses": 0, "draws": 0, 
        "gf": 0, "ga": 0, "clean_sheets": 0
    }
    
    for m in st.session_state.data["matches"]:
        # Determine who is the opponent in this match
        p1_name = m["p1"]
        p2_name = m["p2"]
        s1 = m["s1"]
        s2 = m["s2"]
        
        # Check if p1 is the specific opponent
        if p1_name == opp_name:
            stats["gf"] += s1
            stats["ga"] += s2
            if s1 > s2: stats["wins"] += 1
            elif s1 < s2: stats["losses"] += 1
            else: stats["draws"] += 1
            if s2 == 0: stats["clean_sheets"] += 1
        # Check if p2 is the specific opponent
        elif p2_name == opp_name:
            stats["gf"] += s2
            stats["ga"] += s1
            if s2 > s1: stats["wins"] += 1
            elif s2 < s1: stats["losses"] += 1
            else: stats["draws"] += 1
            if s1 == 0: stats["clean_sheets"] += 1
                
    return stats

# --- UI Styling ---
def set_theme():
    color = st.session_state.theme_color
    st.markdown(f"""
        <style>
            .stButton>button {{ background-color: {color} !important; }}
            h1, h2, h3, .st_sidebar_container > div { color: {color} !important; }
            .stat-card {{ border-left: 4px solid {color} !important; background: #16213e; padding: 15px; border-radius: 8px; }}
            .ss-card {{ background: #16213e; padding: 20px; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.3); }}
            .history-text {{ font-family: monospace; white-space: pre-wrap; background: #000; padding: 15px; border-radius: 8px; height: 200px; overflow-y: auto; }}
        </style>
    """, unsafe_allow_html=True)

st.set_page_config(page_title="eFootball Friend Tracker", layout="wide")
set_theme()

# --- Sidebar Navigation ---
st.sidebar.title("Navigation")
menu = st.sidebar.radio("Menu", ["My Team", "Opponent Management", "Log Match", "H2H Analytics"])

st.sidebar.divider()
st.sidebar.header("Settings")
theme_input = st.sidebar.text_input("Accent Color (Hex)", value=st.session_state.theme_color)
if st.sidebar.button("Update Theme"):
    try:
        st.session_state.theme_color = theme_input
        st.rerun()
    except:
        st.sidebar.error("Invalid Hex Code")

st.sidebar.divider()
st.sidebar.subheader("Data Tools")
if st.sidebar.button("Export Data (Download JSON)"):
    json_str = json.dumps(st.session_state.data)
    st.sidebar.download_button("Click to Download", json_str, "efootball_data.json", "application/json")

if st.sidebar.button("Import Data (Upload JSON)"):
    uploaded_file = st.sidebar.file_uploader("Choose JSON file", type="json")
    if uploaded_file:
        content = uploaded_file.read().decode("utf-8")
        st.session_state.data = json.loads(content)
        st.sidebar.success("Data Loaded!")
        st.rerun()

# --- Main Content Area ---
if menu == "My Team":
    st.header("Your Personal Squad")
    
    col1, col2 = st.columns(2)
    with col1:
        new_p_name = st.text_input("Add Player to My Team")
        new_p_ovr = st.number_input("Overall Rating (OVR)", min_value=0, max_value=150, value=90)
        if st.button("Add to My Team"):
            if new_p_name:
                st.session_state.data["my_team"].append({"name": new_p_name, "ovr": new_p_ovr})
                st.rerun()
                
    with col2:
        p_to_del = st.text_input("Player name to remove")
        if st.button("Remove Player"):
            if p_to_del in [p["name"] for p in st.session_state.data["my_team"]]:
                st.session_state.data["my_team"] = [p for p in st.session_state.data["my_team"] if p["name"] != p_to_del]
                st.rerun()

    st.write("### Current Squad")
    if not st.session_state.data["my_team"]:
        st.info("Your squad is currently empty. Add your players above.")
    else:
        for p in st.session_state.data["my_team"]:
            st.write(f"⭐ {p['name']} — **OVR: {p['ovr']}**")

# --- Opponent Management ---
elif menu == "Opponent Management":
    st.header("Rival Management")
    
    col1, col2 = st.columns(2)
    with col1:
        new_opp = st.text_input("Add New Opponent Name")
        if st.button("Add Opponent"):
            if new_opp and new_opp not in st.session_state.data["opponents"]:
                st.session_state.data["opponents"][new_opp] = {"players": [], "stats": {"wins":0, "losses":0, "draws":0, "gf":0, "ga":0, "clean_sheets":0}}
                st.rerun()
            else:
                st.warning("Invalid name or already exists.")

    with col2:
        opp_to_del = st.text_input("Opponent to Remove")
        if st.button("Delete"):
            if opp_to_del in st.session_state.data["opponents"]:
                del st.session_state.data["opponents"][opp_to_del]
                st.rerun()

    st.divider()
    selected_opp_manage = st.selectbox("Select Opponent to Manage Roster", options=list(st.session_state.data["opponents"].keys()))
    
    if selected_opp_manage:
        st.subheader(f"Roster: {selected_opp_manage}")
        
        col1, col2 = st.columns(2)
        with col1:
            new_p_name = st.text_input(f"Add Player to {selected_opp_manage}")
            new_p_ovr = st.number_input(f"Overall Rating (OVR) for {selected_opp_manage}", min_value=0, max_value=150, value=90)
            if st.button(f"Add to {selected_opp_manage}"):
                if new_p_name:
                    st.session_state.data["opponents"][selected_opp_manage]["players"].append({"name": new_p_name, "ovr": new_p_ovr})
                    st.rerun()
        
        with col2:
            p_to_del = st.text_input("Player name to remove")
            if st.button("Remove Player"):
                if p_to_del in [p["name"] for p in st.session_state.data["opponents"][selected_opp_manage]["players"]]:
                    st.session_state.data["opponents"][selected_opp_manage]["players"] = \
                        [p for p in st.session_state.data["opponents"][selected_opp_manage]["players"] if p["name"] != p_to_del]
                    st.rerun()

        st.write("### Current Squad")
        for p in st.session_state.data["opponents"][selected_opp_manage]["players"]:
            st.write(f"⭐ {p['name']} — **OVR: {p['ovr']}**")

# --- Log Match ---
elif menu == "Log Match":
    st.header("Log New Match")
    
    # Construct list of all teams available: "Me" + all Opponent Names
    team_options = ["Me"] + list(st.session_state.data["opponents"].keys())
    
    if len(team_options) < 2:
        st.warning("Please add at least 1 opponent first.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            opp1 = st.selectbox("Team 1", options=team_options)
            s1 = st.number_input("Score 1", min_value=0, step=1)
        with col2:
            opp2 = st.selectbox("Team 2", options=team_options)
            s2 = st.number_input("Score 2", min_value=0, step=1)

        if opp1 == opp2:
            st.error("You cannot select the same team for both slots.")
        else:
            st.divider()
            
            # Logic to fetch players based on selection
            # If "Me" is selected, use my_team list. Otherwise, use opponent's list.
            def get_team_players(name):
                if name == "Me":
                    return [p["name"] for p in st.session_state.data["my_team"]]
                return [p["name"] for p in st.session_state.data["opponents"].get(name, {}).get("players", [])]

            t1_players = get_team_players(opp1)
            t2_players = get_team_players(opp2)

            st.write(f"**{opp1} Squad**")
            scorers1 = st.multiselect(f"Select Scorers for {opp1}", options=t1_players)
            
            st.write(f"**{opp2} Squad**")
            scorers2 = st.multiselect(f"Select Scorers for {opp2}", options=t2_players)

            if st.button("Record Match", type="primary"):
                match = {
                    "p1": opp1,
                    "p2": opp2,
                    "s1": s1,
                    "s2": s2,
                    "scorers1": scorers1,
                    "scorers2": scorers2,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                st.session_state.data["matches"].append(match)
                
                # Update stats
                for o in [opp1, opp2]:
                    if o in st.session_state.data["opponents"]:
                        t = st.session_state.data["opponents"][o]["stats"]
                        if opp1 == o: # This was the first team selected
                            t["gf"] += s1
                            t["ga"] += s2
                            if s1 > s2: t["wins"] += 1
                            elif s1 < s2: t["losses"] += 1
                            else: t["draws"] += 1
                            if s2 == 0: t["clean_sheets"] += 1
                        else: # This was the second team selected
                            t["gf"] += s2
                            t["ga"] += s1
                            if s2 > s1: t["wins"] += 1
                            elif s2 < s1: t["losses"] += 1
                            else: t["draws"] += 1
                            if s1 == 0: t["clean_sheets"] += 1
                
                st.success("Match Saved!")
                st.rerun()

# --- H2H Analytics ---
elif menu == "H2H Analytics":
    st.header("H2H Analytics")
    
    if not st.session_state.data["opponents"]:
        st.warning("No opponents added yet.")
    else:
        selected_opp = st.selectbox("Select Opponent to View Stats", options=list(st.session_state.data["opponents"].keys()))
        
        stats = get_stats_for_opponent(selected_opp)
        
        if stats:
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Wins", stats["wins"])
            col2.metric("Losses", stats["losses"])
            col3.metric("Draws", stats["draws"])
            col4.metric("Clean Sheets", stats["clean_sheets"])
            
            st.write(f"### {selected_opp} Summary")
            c1, c2 = st.columns(2)
            c1.metric("Goals For", stats["gf"])
            c2.metric("Goals Against", stats["ga"])
            
            st.write("### Match History")
            for m in reversed(st.session_state.data["matches"]):
                if m["p1"] == selected_opp or m["p2"] == selected_opp:
                    st.write(f"[{m['date']}] {m['p1']} {m['s1']} - {m['s2']} {m['p2']} | Scorers: {m['scorers1']}, {m['scorers2']}")
