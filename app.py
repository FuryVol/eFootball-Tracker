import streamlit as st
import json
import os
from datetime import datetime

# --- Data Handling ---
# We use session_state to keep data while the app is running.
# Since we can't write files easily to the cloud, we use Export/Import.
if 'data' not in st.session_state:
    st.session_state.data = {
        "opponents": [],
        "teams": {}, # Key: Opponent Name, Value: {"players": [], "stats": {"wins":0, "losses":0, "draws":0, "gf":0, "ga":0, "clean_sheets":0}}
        "my_team": [],
        "matches": []
    }

def save_data():
    st.session_state.data["matches"] = st.session_state.data["matches"] # Just a reminder

def get_stats_for_opponent(opp_name):
    # This calculates stats specifically for one opponent vs "Me"
    if opp_name not in st.session_state.data["opponents"]:
        return None
    
    stats = {
        "wins": 0, "losses": 0, "draws": 0, 
        "gf": 0, "ga": 0, "clean_sheets": 0
    }
    
    for m in st.session_state.data["matches"]:
        # Check if this match was between Me and this specific Opponent
        # We assume p1 is Opponent and p2 is Me, or vice versa
        is_match = (m["p1"] == opp_name and m["p2"] == "Me") or (m["p1"] == "Me" and m["p2"] == opp_name)
        
        if is_match:
            # Determine who is who
            p1_name = m["p1"]
            p2_name = m["p2"]
            s1 = m["s1"]
            s2 = m["s2"]
            
            # If p1 is the opponent
            if p1_name == opp_name:
                stats["gf"] += s1
                stats["ga"] += s2
                if s1 > s2: stats["wins"] += 1
                elif s1 < s2: stats["losses"] += 1
                else: stats["draws"] += 1
                if s2 == 0: stats["clean_sheets"] += 1
            else: # p2 is the opponent
                stats["gf"] += s2
                stats["ga"] += s1
                if s2 > s1: stats["wins"] += 1
                elif s2 < s1: stats["losses"] += 1
                else: stats["draws"] += 1
                if s1 == 0: stats["clean_sheets"] += 1
                
    return stats

# --- UI Logic ---
st.set_page_config(page_title="eFootball Manager", layout="wide")
st.title("⚽ eFootball Manager Pro")

# Sidebar - Navigation
menu = st.sidebar.radio("Navigation", ["Opponent Management", "My Team Management", "Log Match", "H2H Analytics"])

# --- 1. Opponent Management ---
if menu == "Opponent Management":
    st.header("Manage Your Rivals")
    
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

    st.write("### Current Opponents")
    for opp in st.session_state.data["opponents"]:
        st.write(f"• {opp}")

# --- 2. My Team Management ---
elif menu == "My Team Management":
    st.header("Manage Your Squad")
    
    col1, col2 = st.columns(2)
    with col1:
        new_p_name = st.text_input("Player Name")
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
            opp1 = st.selectbox("Opponent 1", opponents)
            s1 = st.number_input("Score 1", min_value=0, step=1)
        with col2:
            opp2 = st.selectbox("Opponent 2", opponents)
            s2 = st.number_input("Score 2", min_value=0, step=1)

        st.divider()
        
        # Get players for both sides
        team1_players = [p["name"] for p in st.session_state.data["teams"].get(opp1, {}).get("players", [])]
        team2_players = [p["name"] for p in st.session_state.data["my_team"]]
        
        # If the second opponent is "Me", we show my team. Otherwise, we show the other opponent's team.
        # For simplicity, we'll assume you are always playing "Yourself" vs an "Opponent"
        # If you want a full 2-player system, we'd need a different logic, but this follows your request.
        
        st.write(f"**{opp1} Squad Scorers**")
        scorers1 = st.multiselect("Select who scored for " + opp1, options=team1_players)
        
        st.write(f"**Your Squad Scorers**")
        scorers2 = st.multiselect("Select who scored for You", options=team2_players)

        if st.button("Record Match", type="primary"):
            match = {
                "p1": opp1,
                "p2": "Me",
                "s1": s1,
                "s2": s2,
                "scorers1": scorers1,
                "scorers2": scorers2,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            st.session_state.data["matches"].append(match)
            
            # Update stats for the opponent
            if opp1 in st.session_state.data["teams"]:
                t = st.session_state.data["teams"][opp1]["stats"]
                t["gf"] += s1
                t["ga"] += s2
                if s1 > s2: t["wins"] += 1
                elif s1 < s2: t["losses"] += 1
                else: t["draws"] += 1
                if s2 == 0: t["clean_sheets"] += 1
            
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

# --- Export / Import ---
st.sidebar.divider()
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
