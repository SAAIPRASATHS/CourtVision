"""
Player Performance Insights Component
Displays player statistics, efficiency metrics, and standout players
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st


def render_player_insights(player_stats: pd.DataFrame, seasons: list, teams: list):
    """Render the Player Performance Insights section."""
    
    st.markdown("""
    <div class="section-header">
        <h2>⭐ Player Performance Insights</h2>
        <p class="insight-text">Analyze individual player statistics and efficiency</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_season = st.selectbox(
            "Select Season",
            options=sorted(seasons, reverse=True),
            key="player_season_filter"
        )
    
    with col2:
        selected_conference = st.selectbox(
            "Conference",
            options=['All', 'East', 'West'],
            key="player_conf_filter"
        )
    
    with col3:
        min_games = st.slider(
            "Minimum Games Played",
            min_value=10,
            max_value=70,
            value=30,
            key="min_games_filter"
        )
    
    # Filter data
    filtered = player_stats[
        (player_stats['season'] == selected_season) &
        (player_stats['games_played'] >= min_games)
    ].copy()
    
    if selected_conference != 'All':
        filtered = filtered[filtered['conference'] == selected_conference]
    
    st.markdown("---")
    
    # Top scorers table
    st.markdown("### 🏀 Season Leaders")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Top Scorers (PPG)**")
        top_scorers = filtered.nlargest(5, 'ppg')[['player_name', 'team', 'ppg']]
        top_scorers.columns = ['Player', 'Team', 'PPG']
        st.dataframe(
            top_scorers.style.format({'PPG': '{:.1f}'}),
            hide_index=True,
            use_container_width=True
        )
    
    with col2:
        st.markdown("**Top Rebounders (RPG)**")
        top_rebounders = filtered.nlargest(5, 'rpg')[['player_name', 'team', 'rpg']]
        top_rebounders.columns = ['Player', 'Team', 'RPG']
        st.dataframe(
            top_rebounders.style.format({'RPG': '{:.1f}'}),
            hide_index=True,
            use_container_width=True
        )
    
    with col3:
        st.markdown("**Top Assisters (APG)**")
        top_assisters = filtered.nlargest(5, 'apg')[['player_name', 'team', 'apg']]
        top_assisters.columns = ['Player', 'Team', 'APG']
        st.dataframe(
            top_assisters.style.format({'APG': '{:.1f}'}),
            hide_index=True,
            use_container_width=True
        )
    
    st.markdown("---")
    
    # Player Efficiency Index (PEI)
    st.markdown("### 📊 Player Efficiency Index (PEI)")
    
    st.info("""
    **PEI Formula:** (Points + Rebounds + Assists + Steals + Blocks - Missed FG - Missed FT - Turnovers) / Games Played
    
    This non-predictive metric provides a holistic view of player contribution, normalized to a 0-100 scale.
    """)
    
    # Top PEI players
    top_pei = filtered.nlargest(15, 'pei')
    
    fig_pei = go.Figure()
    
    # Color by tier
    tier_colors = {
        'MVP Caliber': '#F59E0B', # Amber
        'All-Star': '#7C3AED',   # Purple
        'Starter': '#10B981',   # Emerald
        'Role Player': '#3B82F6', # Blue
        'Bench': '#9CA3AF'       # Gray
    }
    
    colors = [tier_colors.get(str(tier), '#9E9E9E') for tier in top_pei['pei_tier']]
    
    fig_pei.add_trace(go.Bar(
        y=top_pei['player_name'],
        x=top_pei['pei'],
        orientation='h',
        marker_color=colors,
        text=top_pei['pei'].round(1),
        textposition='outside',
        hovertemplate='%{y}<br>PEI: %{x:.1f}<br>Team: %{customdata}<extra></extra>',
        customdata=top_pei['team']
    ))
    
    fig_pei.update_layout(
        height=max(400, len(top_pei) * 30 + 100),
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        xaxis_title='Player Efficiency Index',
        margin=dict(l=150, r=80, t=20, b=40),
        template='plotly_white'
    )
    
    fig_pei.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    fig_pei.update_yaxes(showgrid=False, tickfont=dict(color='#6B7280'))
    
    st.plotly_chart(fig_pei, use_container_width=True)
    
    # PEI tier legend
    cols = st.columns(5)
    for col, (tier, color) in zip(cols, tier_colors.items()):
        col.markdown(f'<span style="color:{color}">●</span> {tier}', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Player consistency scatter plot
    st.markdown("### 🎯 Scoring vs Consistency")
    
    fig_scatter = go.Figure()
    
    # Conference colors
    for conf, color in [('East', '#7C3AED'), ('West', '#F7931E')]:
        conf_data = filtered[filtered['conference'] == conf]
        fig_scatter.add_trace(go.Scatter(
            x=conf_data['ppg'],
            y=conf_data['consistency_score'],
            mode='markers',
            name=conf,
            marker=dict(
                size=conf_data['games_played'] / 5,
                color=color,
                opacity=0.7,
                line=dict(width=1, color='white')
            ),
            text=conf_data['player_name'],
            hovertemplate='%{text}<br>PPG: %{x:.1f}<br>Consistency: %{y:.1f}<br>Games: %{customdata}<extra></extra>',
            customdata=conf_data['games_played']
        ))
    
    fig_scatter.update_layout(
        height=450,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        xaxis_title='Points Per Game',
        yaxis_title='Consistency Score',
        legend=dict(orientation='h', y=1.1, font=dict(color='#6B7280')),
        margin=dict(l=40, r=40, t=60, b=40),
        template='plotly_white'
    )
    
    fig_scatter.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    fig_scatter.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Player search
    st.markdown("---")
    st.markdown("### 🔍 Player Lookup")
    
    player_list = sorted(filtered['player_name'].unique())
    selected_player = st.selectbox(
        "Search for a player",
        options=[''] + player_list,
        key="player_search"
    )
    
    if selected_player:
        player_data = filtered[filtered['player_name'] == selected_player].iloc[0]
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f"### {player_data['player_name']}")
            st.markdown(f"**Team:** {player_data['team']}")
            st.markdown(f"**Conference:** {player_data['conference']}")
            st.markdown(f"**Games Played:** {player_data['games_played']}")
            st.markdown(f"**PEI:** {player_data['pei']:.1f} ({player_data['pei_tier']})")
        
        with col2:
            # Radar chart for player
            categories = ['Scoring', 'Rebounds', 'Assists', 'Steals', 'Efficiency']
            
            # Normalize values for radar
            max_ppg = filtered['ppg'].max()
            max_rpg = filtered['rpg'].max()
            max_apg = filtered['apg'].max()
            max_spg = filtered['spg'].max()
            
            values = [
                player_data['ppg'] / max_ppg * 100 if max_ppg > 0 else 0,
                player_data['rpg'] / max_rpg * 100 if max_rpg > 0 else 0,
                player_data['apg'] / max_apg * 100 if max_apg > 0 else 0,
                player_data['spg'] / max_spg * 100 if max_spg > 0 else 0,
                player_data['pei']
            ]
            
            fig_radar = go.Figure(data=go.Scatterpolar(
                r=values + [values[0]],  # Close the polygon
                theta=categories + [categories[0]],
                fill='toself',
                fillcolor='rgba(124, 58, 237, 0.2)',
                line=dict(color='#7C3AED', width=2)
            ))
            
            fig_radar.update_layout(
                height=350,
                polar=dict(
                    bgcolor='#FFFFFF',
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100],
                        showline=False,
                        gridcolor='#E5E7EB',
                        tickfont=dict(color='#6B7280')
                    ),
                    angularaxis=dict(
                        gridcolor='#E5E7EB',
                        tickfont=dict(color='#6B7280')
                    )
                ),
                paper_bgcolor='#FFFFFF',
                font=dict(color='#111827'),
                margin=dict(l=60, r=60, t=40, b=40),
                showlegend=False,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_radar, use_container_width=True)
    
    # Insight box
    if len(filtered) > 0:
        top_player = filtered.nlargest(1, 'pei').iloc[0]
        st.markdown(f"""
        <div class="insight-box">
            <h4>💡 Season Standout</h4>
            <p>In the {selected_season}-{str(selected_season+1)[-2:]} season, <strong>{top_player['player_name']}</strong> 
            of the <strong>{top_player['team']}</strong> leads with a PEI of <strong>{top_player['pei']:.1f}</strong>, 
            averaging {top_player['ppg']:.1f} PPG, {top_player['rpg']:.1f} RPG, and {top_player['apg']:.1f} APG 
            over {top_player['games_played']} games.</p>
        </div>
        """, unsafe_allow_html=True)
