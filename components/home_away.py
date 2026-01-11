"""
Home vs Away Performance Component
Analyzes home court advantage patterns
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st


def render_home_away(home_away_stats: pd.DataFrame, seasons: list, teams: list):
    """Render the Home vs Away Performance section."""
    
    st.markdown("""
    <div class="section-header">
        <h2>🏠 Home vs Away Performance</h2>
        <p class="insight-text">Explore home court advantage across teams and seasons</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filters
    col1, col2 = st.columns(2)
    
    with col1:
        selected_season = st.selectbox(
            "Select Season",
            options=sorted(seasons, reverse=True),
            key="home_away_season"
        )
    
    with col2:
        selected_teams = st.multiselect(
            "Compare Teams (max 8)",
            options=teams,
            default=teams[:5] if len(teams) >= 5 else teams,
            max_selections=8,
            key="home_away_teams"
        )
    
    # Filter data
    filtered = home_away_stats[home_away_stats['season'] == selected_season].copy()
    
    if selected_teams:
        filtered = filtered[filtered['team'].isin(selected_teams)]
    
    st.markdown("---")
    
    # League-wide home advantage
    st.markdown("### 🌍 League-Wide Home Court Advantage")
    
    all_season = home_away_stats[home_away_stats['season'] == selected_season]
    
    home_stats = all_season[all_season['game_type'] == 'Home'].agg({
        'win_pct': 'mean',
        'avg_score': 'mean'
    })
    
    away_stats = all_season[all_season['game_type'] == 'Away'].agg({
        'win_pct': 'mean',
        'avg_score': 'mean'
    })
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Home Win %",
            f"{home_stats['win_pct']:.1f}%",
            f"+{home_stats['win_pct'] - 50:.1f}% vs 50%"
        )
    
    with col2:
        st.metric(
            "Away Win %",
            f"{away_stats['win_pct']:.1f}%",
            f"{away_stats['win_pct'] - 50:.1f}% vs 50%"
        )
    
    with col3:
        st.metric(
            "Home Avg Score",
            f"{home_stats['avg_score']:.1f}",
            f"+{home_stats['avg_score'] - away_stats['avg_score']:.1f} pts"
        )
    
    with col4:
        st.metric(
            "Home Advantage",
            f"+{home_stats['win_pct'] - away_stats['win_pct']:.1f}%",
            "Win % difference"
        )
    
    st.markdown("---")
    
    # Team comparison
    st.markdown("### 📊 Team Home vs Away Comparison")
    
    if len(filtered) > 0:
        # Pivot for grouped bar
        pivot = filtered.pivot_table(
            index='team',
            columns='game_type',
            values=['win_pct', 'avg_score'],
            aggfunc='mean'
        ).reset_index()
        
        pivot.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                         for col in pivot.columns]
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Win Percentage', 'Average Score')
        )
        
        teams_list = pivot['team'].tolist()
        
        # Win percentage comparison
        if 'win_pct_Home' in pivot.columns and 'win_pct_Away' in pivot.columns:
            fig.add_trace(
                go.Bar(
                    name='Home',
                    x=teams_list,
                    y=pivot['win_pct_Home'],
                    marker_color='#10B981', # Green
                    text=pivot['win_pct_Home'].round(1),
                    textposition='outside',
                    hovertemplate='%{x}<br>Home Win %: %{y:.1f}%<extra></extra>'
                ),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Bar(
                    name='Away',
                    x=teams_list,
                    y=pivot['win_pct_Away'],
                    marker_color='#F7931E', # Orange
                    text=pivot['win_pct_Away'].round(1),
                    textposition='outside',
                    hovertemplate='%{x}<br>Away Win %: %{y:.1f}%<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Average score comparison
        if 'avg_score_Home' in pivot.columns and 'avg_score_Away' in pivot.columns:
            fig.add_trace(
                go.Bar(
                    name='Home',
                    x=teams_list,
                    y=pivot['avg_score_Home'],
                    marker_color='#10B981',
                    text=pivot['avg_score_Home'].round(1),
                    textposition='outside',
                    showlegend=False,
                    hovertemplate='%{x}<br>Home Score: %{y:.1f}<extra></extra>'
                ),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Bar(
                    name='Away',
                    x=teams_list,
                    y=pivot['avg_score_Away'],
                    marker_color='#F7931E',
                    text=pivot['avg_score_Away'].round(1),
                    textposition='outside',
                    showlegend=False,
                    hovertemplate='%{x}<br>Away Score: %{y:.1f}<extra></extra>'
                ),
                row=1, col=2
            )
        
        fig.update_layout(
            height=400,
            barmode='group',
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            legend=dict(orientation='h', y=1.15, font=dict(color='#6B7280')),
            margin=dict(l=40, r=40, t=80, b=100),
            template='plotly_white'
        )
        
        fig.update_xaxes(
            showgrid=False,
            tickangle=45,
            tickfont=dict(color='#6B7280')
        )
        fig.update_yaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select teams to view their home vs away comparison.")
    
    st.markdown("---")
    
    # Home advantage trend over time
    st.markdown("### 📈 Home Advantage Trend Over Time")
    
    # Calculate home advantage per season
    advantage_trend = []
    for season in sorted(seasons):
        season_data = home_away_stats[home_away_stats['season'] == season]
        home_win = season_data[season_data['game_type'] == 'Home']['win_pct'].mean()
        away_win = season_data[season_data['game_type'] == 'Away']['win_pct'].mean()
        advantage_trend.append({
            'season': season,
            'home_advantage': home_win - away_win,
            'home_win_pct': home_win,
            'away_win_pct': away_win
        })
    
    trend_df = pd.DataFrame(advantage_trend)
    
    fig_trend = go.Figure()
    
    fig_trend.add_trace(go.Scatter(
        x=trend_df['season'],
        y=trend_df['home_advantage'],
        mode='lines+markers',
        name='Home Advantage',
        line=dict(color='#7C3AED', width=3),
        marker=dict(size=8, color='#7C3AED'),
        fill='tozeroy',
        fillcolor='rgba(124, 58, 237, 0.1)',
        hovertemplate='Season: %{x}<br>Home Advantage: %{y:.1f}%<extra></extra>'
    ))
    
    # Add average line
    avg_advantage = trend_df['home_advantage'].mean()
    fig_trend.add_hline(
        y=avg_advantage,
        line_dash='dash',
        line_color='#6B7280',
        annotation_text=f'Avg: {avg_advantage:.1f}%',
        annotation_position='right',
        annotation_font=dict(color='#6B7280')
    )
    
    fig_trend.update_layout(
        height=350,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        xaxis_title='Season',
        yaxis_title='Home Advantage (Win % Difference)',
        showlegend=False,
        margin=dict(l=40, r=40, t=20, b=40),
        template='plotly_white'
    )
    
    fig_trend.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    fig_trend.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    
    st.plotly_chart(fig_trend, use_container_width=True)
    
    # Teams with highest home advantage
    st.markdown("---")
    st.markdown("### 🏡 Teams with Strongest Home Court Advantage")
    
    season_data = home_away_stats[home_away_stats['season'] == selected_season].copy()
    
    # Calculate home advantage per team
    team_advantage = []
    for team in season_data['team'].unique():
        team_data = season_data[season_data['team'] == team]
        home_win = team_data[team_data['game_type'] == 'Home']['win_pct'].values
        away_win = team_data[team_data['game_type'] == 'Away']['win_pct'].values
        
        if len(home_win) > 0 and len(away_win) > 0:
            team_advantage.append({
                'team': team,
                'home_advantage': home_win[0] - away_win[0],
                'home_win_pct': home_win[0],
                'away_win_pct': away_win[0]
            })
    
    adv_df = pd.DataFrame(team_advantage)
    adv_df = adv_df.sort_values('home_advantage', ascending=False).head(10)
    
    fig_adv = go.Figure()
    
    fig_adv.add_trace(go.Bar(
        y=adv_df['team'],
        x=adv_df['home_advantage'],
        orientation='h',
        marker_color=['#10B981' if x > 0 else '#EF4444' for x in adv_df['home_advantage']],
        text=adv_df['home_advantage'].round(1).astype(str) + '%',
        textposition='outside',
        hovertemplate='%{y}<br>Home Advantage: %{x:.1f}%<extra></extra>'
    ))
    
    fig_adv.update_layout(
        height=400,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        xaxis_title='Home Advantage (Win % Difference)',
        margin=dict(l=180, r=60, t=20, b=40),
        template='plotly_white'
    )
    
    fig_adv.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    fig_adv.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color='#6B7280'))
    
    st.plotly_chart(fig_adv, use_container_width=True)
    
    # Insight box
    if len(trend_df) > 0:
        recent_adv = trend_df.iloc[-1]['home_advantage']
        early_adv = trend_df.iloc[0]['home_advantage']
        change = recent_adv - early_adv
        
        direction = "decreased" if change < 0 else "increased"
        
        st.markdown(f"""
        <div class="insight-box">
            <h4>💡 Home Court Insight</h4>
            <p>Home court advantage has <strong>{direction}</strong> by <strong>{abs(change):.1f}%</strong> 
            from 2004 to present. The current league-wide home advantage stands at <strong>{recent_adv:.1f}%</strong>. 
            Factors influencing this include travel fatigue, crowd energy, and familiarity with court dimensions.</p>
        </div>
        """, unsafe_allow_html=True)
