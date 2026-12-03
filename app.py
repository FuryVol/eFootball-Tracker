import streamlit as st
import json
from datetime import datetime

# --- Data Handling ---
if 'data' not in st.session_state:
    st.session_state.data = {
        "opponents": [],
        "teams": {}, # Key: Opponent Name, Value: {"players": [], "stats": {"wins":0, "losses":0, "draws":0, "gf":0, "ga":0, "clean_sheets":0}}
        "my_team": [],
        "matches": []
    }

def save_data():
    # Data is saved in session_state; for cloud persistence, use Export/Import
    pass

def get_stats_for_opponent(opp_name):
    if opp_name not in st.session_state.data["opponents"]:
        return None
    
    stats = {
        "wins": 0, "losses": 0, "draws": 0, 
        "gf": 0, "ga": 0, "clean_sheets": 0
    }
    
    for m in st.session_state.data["matches"]:
        is_match = (m["p1"] == opp_name and m["p2"] == "Me") or (m["p1"] == "Me" and m["p2"] == opp_name)
        if is_match:
            p1_name = m["p1"]
            p2_name = m["p2"]
            s1 = m["s1"]
            s2 = m["s2"]
            
            if p1_name == opp_name:
                stats["gf"] += s1
                stats["ga"] += s2
                if s1 > s2: stats["wins"] += 1
                elif s1 < s2: stats["losses"] += 1
                else: stats["draws"] += 1
                if s2 == 0: stats["clean_sheets"] += 1
            else:
                stats["gf"] += s2
                stats["ga"] += s1
                if s2 > s1: stats["wins"] += 1
                elif s2 < s1: stats["losses"] += 1
                else: stats["draws"] += 1
                if s1 == 0: stats["clean_sheets"] += 1
                
    return stats

# --- UI ---
st.set_page_config(page_title="eFootball Manager Pro", layout="wide")
st.title("⚽ eFootball Manager Pro")

menu = st.sidebar.radio("Navigation", ["Opponent Management", "My Team Management", "Log Match", "H2H Analytics"])

# --- 1. Opponent Management ---
if menu == "Opponent Management":
    st.header("Rival Management")
    
    col1, col2 = st.columns(2)
    with col1:
        new_opp = st.text_input("Add New Opponent Name")
        if st.button("Add Opponent"):
            if new_opp and new_opp not in st.session_state.data["opponents"]:
                st.session_state.data["opponents"].append(new_opp)
                st.session_state.data["teams"][new_opp] = {"players": [], "stats": {"wins":0, "losses":0, "draws":0, "gf":0, "ga":0, "clean_sheets":0}}
                st.rerun()
            else:
                st.warning("Invalid name or already exists.")

    with col2:
        opp_to_del = st.text_input("Opponent to Remove")
        if st.button("Delete"):
            if opp_to_del in st.session_state.data["opponents"]:
                st.session_state.data["opponents"].remove(opp_to_del)
                if opp_to_del in st.session_state.data["teams"]:
                    del st.session_state.data["teams"][opp_to_del]
                st.rerun()

    st.divider()
    selected_opp_manage = st.selectbox("Select Opponent to Manage Roster", options=st.session_state.data["opponents"])
    
    if selected_opp_manage:
        st.subheader(f"Roster: {selected_opp_manage}")
        
        # Manage Roster for this specific opponent
        c1, c2 = st.columns(2)
        with c1:
            new_p_name = st.text_input(f"Add Player to {selected_opp_manage}")
            new_p_ovr = st.number_input("Overall Rating (OVR)", min_value=0, max_value=100, value=90)
            if st.button(f"Add to {selected_opp_manage}"):
                if new_p_name:
                    st.session_state.data["teams"][selected_opp_manage]["players"].append({"name": new_p_name, "ovr": new_p_ovr})
                    st.rerun()
        
        with c2:
            p_to_del = st.text_input("Player name to remove")
            if st.button("Remove Player"):
                if p_to_del in [p["name"] for p in st.session_state.data["teams"][selected_opp_manage]["players"]]:
                    st.session_state.data["teams"][selected_opp_manage]["players"] = \
                        [p for p in st.session_state.data["teams"][selected_opp_manage]["players"] if p["name"] != p_to_del]
                    st.rerun()
        
        st.write("### Current Squad")
        for p in st.session_state.data["teams"][selected_opp_manage]["players"]:
            st.write(f"⭐ {p['name']} — **OVR: {p['ovr']}**")

# --- 2. My Team Management ---
elif menu == "My Team Management":
    st.header("Your Personal Squad")
    
    col1, col2 = st.columns(2)
    with col1:
        new_p_name = st.text_input("Add Player to My Team")
        new_p_ovr = st.number_input("Overall Rating (OVR)", min_value=0, max_value=100, value=90)
        if st.button("Add to My Team"):
            if new_p_name:
                st.session_state.data["my_team"].append({"name": new_p_name, "ovr": new_p_ovr})
                st.rerun()
                
    with col2:
        p_to_del = st.text_input("Player to Remove")
        if st.button("Remove Player"):
            if p_to_del in [p["name"] for p in st.session_state.data["my_team"]]:
                st.session_state.data["my_team"] = [p for p in st.session_state.data["my_team"] if p["name"] != p_to_del]
                st.rerun()

    st.write("### Your Squad")
    for p in st.session_state.data["my_team"]:
        st.write(f"⭐ {p['name']} — **OVR: {p['ovr']}**")

# --- 3. Log Match ---
elif menu == "Log Match":
    st.header("Log New Match")
    
    opponents = st.session_state.data["opponents"]
    if len(opponents) < 2:
        st.warning("Please add at least 2 opponents first.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            opp1 = st.selectbox("Opponent 1", options=opponents)
            s1 = st.number_input("Score 1", min_value=0, step=1)
        with col2:
            opp2 = st.selectbox("Opponent 2", options=opponents)
            s2 = st.number_input("Score 2", min_value=0, step=1)

        st.divider()
        
        # Dynamic Player Lists
        my_team_list = [p["name"] for p in st.session_state.data["my_team"]]
        opp1_list = [p["name"] for p in st.session_state.data["teams"].get(opp1, {}).get("players", [])]
        opp2_list = [p["name"] for p in st.session_state.data["teams"].get(opp2, {}).get("players", [])]

        st.write(f"**{opp1} Squad**")
        scorers1 = st.multiselect(f"Select Scorers for {opp1}", options=opp1_list)
        
        st.write(f"**{opp2} Squad**")
        scorers2 = st.multiselect(f"Select Scorers for {opp2}", options=opp2_list)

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
            
            # Update stats for both opponents
            for o in [opp1, opp2]:
                if o in st.session_state.data["teams"]:
                    t = st.session_state.data["teams"][o]["stats"]
                    # Logic: if they were p1 in the match record, they are the ones who scored s1
                    # This is a simplified logic for the multi-opponents view
                    t["gf"] += s1 if o == opp1 else s2
                    t["ga"] += s2 if o == opp1 else s1
                    if s1 > s2: 
                        if o == opp1: t["wins"] += 1
                        else: t["losses"] += 1
                    elif s1 < s2:
                        if o == opp1: t["losses"] += 1
                        else: t["wins"] += 1
                    else:
                        t["draws"] += 1
                    
                    if (s2 == 0 and o == opp1) or (s1 == 0 and o == opp2):
                        t["clean_sheets"] += 1
            
            st.success("Match Saved!")
            st.rerun()

# --- 4. H2H Analytics ---
elif menu == "H2H Analytics":
    st.header("H2H Analytics")
    
    if not st.session_state.data["opponents"]:
        st.warning("No opponents added yet.")
    else:
        selected_opp = st.selectbox("Select Opponent to View Stats", st.session_state.data["opponents"])
        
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
