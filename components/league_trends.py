"""
League Trends Analysis Component
Visualizes season-wise scoring trends and league-level changes
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st


def render_league_trends(season_stats: pd.DataFrame):
    """Render the League Trends Analysis section."""
    
    st.markdown("""
    <div class="section-header">
        <h2>📈 League Trends Analysis</h2>
        <p class="insight-text">Track how the NBA game has evolved from 2004 to present</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    latest = season_stats.iloc[-1]
    earliest = season_stats.iloc[0]
    
    with col1:
        change = latest['avg_ppg'] - earliest['avg_ppg']
        st.metric(
            "Current Avg PPG",
            f"{latest['avg_ppg']:.1f}",
            f"{change:+.1f} since 2004"
        )
    
    with col2:
        change = latest['avg_team_score'] - earliest['avg_team_score']
        st.metric(
            "Avg Team Score",
            f"{latest['avg_team_score']:.1f}",
            f"{change:+.1f} pts"
        )
    
    with col3:
        st.metric(
            "3PT % (League)",
            f"{latest['league_tp_pct']:.1f}%",
            f"{latest['league_tp_pct'] - earliest['league_tp_pct']:+.1f}%"
        )
    
    with col4:
        st.metric(
            "FG % (League)",
            f"{latest['league_fg_pct']:.1f}%",
            f"{latest['league_fg_pct'] - earliest['league_fg_pct']:+.1f}%"
        )
    
    st.markdown("---")
    
    # Scoring Evolution Chart
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Average Points Per Game Over Time', 'Team Scoring Trend'),
        horizontal_spacing=0.1
    )
    
    # PPG Line Chart
    fig.add_trace(
        go.Scatter(
            x=season_stats['season'],
            y=season_stats['avg_ppg'],
            mode='lines+markers',
            name='Avg PPG',
            line=dict(color='#7C3AED', width=3),
            marker=dict(size=8, color='#7C3AED'),
            hovertemplate='Season: %{x}<br>PPG: %{y:.1f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Team Score Bar Chart
    colors = ['#E5E7EB' if s < 2015 else '#D1D5DB' if s < 2020 else '#F7931E' 
              for s in season_stats['season']]
    
    fig.add_trace(
        go.Bar(
            x=season_stats['season'],
            y=season_stats['avg_team_score'],
            name='Team Score',
            marker_color=colors,
            hovertemplate='Season: %{x}<br>Avg Score: %{y:.1f}<extra></extra>'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        margin=dict(l=40, r=40, t=60, b=40),
        template='plotly_white'
    )
    
    fig.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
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
    
    # Era Comparison
    st.markdown("### 🏀 Scoring by Era")
    
    era_data = []
    eras = [
        ('2004-2009', 2004, 2009, '#E5E7EB'),
        ('2010-2014', 2010, 2014, '#D1D5DB'),
        ('2015-2019', 2015, 2019, '#7C3AED'),
        ('2020-2024', 2020, 2024, '#F7931E')
    ]
    
    for era_name, start, end, color in eras:
        era_subset = season_stats[
            (season_stats['season'] >= start) & 
            (season_stats['season'] <= end)
        ]
        if len(era_subset) > 0:
            era_data.append({
                'Era': era_name,
                'Avg PPG': era_subset['avg_ppg'].mean(),
                'Avg Team Score': era_subset['avg_team_score'].mean(),
                'color': color
            })
    
    era_df = pd.DataFrame(era_data)
    
    fig_era = go.Figure()
    
    fig_era.add_trace(go.Bar(
        x=era_df['Era'],
        y=era_df['Avg Team Score'],
        marker_color=[e['color'] for e in era_data],
        text=era_df['Avg Team Score'].round(1),
        textposition='outside',
        hovertemplate='Era: %{x}<br>Avg Team Score: %{y:.1f}<extra></extra>'
    ))
    
    fig_era.update_layout(
        height=350,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#111827'),
        yaxis_title='Average Team Score',
        margin=dict(l=40, r=40, t=20, b=40),
        template='plotly_white'
    )
    
    fig_era.update_xaxes(showgrid=False, tickfont=dict(color='#6B7280'))
    fig_era.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='#F3F4F6',
        tickfont=dict(color='#6B7280')
    )
    
    st.plotly_chart(fig_era, use_container_width=True)
    
    # Insight Box
    st.markdown("""
    <div class="insight-box">
        <h4>💡 Key Insight</h4>
        <p>The NBA has experienced a significant scoring evolution. The modern era (2020-2024) 
        features the highest scoring output in league history, driven by:</p>
        <ul>
            <li><strong>Three-Point Revolution:</strong> Teams now attempt significantly more 3-pointers</li>
            <li><strong>Pace of Play:</strong> Faster transitions and more possessions per game</li>
            <li><strong>Rule Changes:</strong> Emphasis on freedom of movement favorored offensive play</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
