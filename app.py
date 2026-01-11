"""
NBA Analytics Dashboard
A comprehensive, interactive dashboard for exploring NBA statistics from 2004 to present.

Features:
- League Trends Analysis
- Team & Conference Comparison  
- Player Performance Insights
- Team Consistency & Rankings
- Home vs Away Performance

Built with Streamlit, Plotly, and Pandas.
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from utils.data_loader import (
    load_data,
    get_season_summary,
    get_team_stats,
    get_player_stats,
    get_home_away_stats,
    NBA_TEAMS
)
from utils.metrics import (
    calculate_player_efficiency_index,
    calculate_consistency_score,
    calculate_team_performance_score
)
from components.league_trends import render_league_trends
from components.team_comparison import render_team_comparison
from components.player_insights import render_player_insights
from components.team_rankings import render_team_rankings
from components.home_away import render_home_away


# Page configuration
st.set_page_config(
    page_title="CourtVision | VisioniX",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern clean aesthetic (extracted from user images)
st.markdown("""
<style>
    /* Main theme */
    .stApp {
        background-color: #F9FAFB;
    }
    
    /* Header styling */
    .main-header {
        background: #7C3AED;
        color: white;
        font-size: 2.5rem;
        font-weight: 800;
        text-align: center;
        padding: 1.5rem 0;
        margin: -4rem -4rem 2rem -4rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .sub-header {
        color: #6B7280;
        text-align: center;
        font-size: 1.1rem;
        margin-bottom: 2.5rem;
    }
    
    /* Section headers */
    .section-header h2 {
        color: #1F2937;
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .insight-text {
        color: #4B5563;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }
    
    /* Insight boxes (Orange accent) */
    .insight-box {
        background: #FFFFFF;
        border-left: 5px solid #F7931E;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }
    
    .insight-box h4 {
        color: #F7931E;
        margin-bottom: 0.5rem;
        font-size: 1.1rem;
    }
    
    .insight-box p {
        color: #374151;
        line-height: 1.6;
        margin-bottom: 0.5rem;
    }
    
    /* Metrics styling */
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #E5E7EB;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    
    [data-testid="stMetricLabel"] {
        color: #6B7280 !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-size: 2rem !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background: transparent;
        padding: 0 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: #F3F4F6;
        border-radius: 8px 8px 0 0;
        padding: 12px 24px;
        color: #4B5563;
        border: 1px solid #E5E7EB;
        border-bottom: none;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: #F7931E;
        color: #ffffff !important;
        border-color: #F7931E;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    
    [data-testid="stSidebar"] .stMarkdown h1 {
        color: #7C3AED;
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background: #FFFFFF;
        border: 1px solid #D1D5DB;
        border-radius: 8px;
    }
    
    /* Custom button style (Orange like Add Student) */
    .stButton>button {
        background-color: #F7931E;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_all_data():
    """Load and preprocess all data with caching."""
    # Load raw data
    df = load_data()
    
    # Get aggregated stats
    season_stats = get_season_summary(df)
    team_stats = get_team_stats(df)
    player_stats = get_player_stats(df, min_games=20)
    home_away_stats = get_home_away_stats(df)
    
    # Calculate advanced metrics
    player_stats = calculate_player_efficiency_index(player_stats)
    player_stats = calculate_consistency_score(player_stats)
    team_stats = calculate_team_performance_score(team_stats)
    
    return df, season_stats, team_stats, player_stats, home_away_stats


def main():
    """Main application entry point."""
    
    # Header
    st.markdown('<h1 class="main-header">🏀 CourtVision</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Advanced NBA Analytics Powered by <b>VisioniX</b></p>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading NBA data..."):
        df, season_stats, team_stats, player_stats, home_away_stats = load_all_data()
    
    # Get available filter values
    seasons = sorted(df['season'].unique().tolist())
    teams = sorted(df['team'].unique().tolist())
    
    # Sidebar
    with st.sidebar:
        st.markdown("# 🏀 VisioniX")
        st.markdown("---")
        
        st.markdown("### Quick Stats")
        st.markdown(f"**Seasons Covered:** {min(seasons)}-{max(seasons)}")
        st.markdown(f"**Total Games:** {len(df):,}")
        st.markdown(f"**Teams:** {len(teams)}")
        st.markdown(f"**Unique Players:** {df['player_name'].nunique():,}")
        
        st.markdown("---")
        
        st.markdown("### About")
        st.markdown("""
        This dashboard provides comprehensive analytics on NBA performance trends, 
        team comparisons, and player statistics spanning two decades of basketball history.
        
        **Features:**
        - 📈 League scoring trends
        - 🏆 Conference comparisons
        - ⭐ Player efficiency metrics
        - 🥇 Team rankings
        - 🏠 Home court analysis
        """)
        
        st.markdown("---")
        st.markdown("*Built with Streamlit & Plotly*")
    
    # Main content tabs
    tabs = st.tabs([
        "📈 League Trends",
        "🏆 Team Comparison",
        "⭐ Player Insights",
        "🥇 Team Rankings",
        "🏠 Home vs Away"
    ])
    
    with tabs[0]:
        render_league_trends(season_stats)
    
    with tabs[1]:
        render_team_comparison(df, team_stats, seasons, teams)
    
    with tabs[2]:
        render_player_insights(player_stats, seasons, teams)
    
    with tabs[3]:
        render_team_rankings(team_stats, seasons)
    
    with tabs[4]:
        render_home_away(home_away_stats, seasons, teams)


if __name__ == "__main__":
    main()
