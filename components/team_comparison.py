"""
Team & Conference Comparison Component
Compares team performance across seasons and conferences
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st


def render_team_comparison(df: pd.DataFrame, team_stats: pd.DataFrame, seasons: list, teams: list):
    """Render the Team & Conference Comparison section."""
    
    st.markdown("""
    <div class="section-header">
        <h2>🏆 Team & Conference Comparison</h2>
        <p class="insight-text">Compare team performance across seasons and conferences</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_season = st.selectbox(
            "Select Season",
            options=sorted(seasons, reverse=True),
            key="team_season_filter"
        )
    
    with col2:
        conference_filter = st.selectbox(
            "Conference",
            options=['All', 'East', 'West'],
            key="conference_filter"
        )
    
    with col3:
        selected_teams = st.multiselect(
            "Compare Teams (max 6)",
            options=teams,
            default=teams[:3] if len(teams) >= 3 else teams,
            max_selections=6,
            key="team_select"
        )
    
    # Filter team stats
    filtered_stats = team_stats[team_stats['season'] == selected_season].copy()
    
    if conference_filter != 'All':
        filtered_stats = filtered_stats[filtered_stats['conference'] == conference_filter]
    
    if selected_teams:
        compare_stats = filtered_stats[filtered_stats['team'].isin(selected_teams)]
    else:
        compare_stats = filtered_stats.head(6)
    
    st.markdown("---")
    
    # Conference comparison
    st.markdown("### 🌍 East vs West Conference")
    
    conf_stats = filtered_stats.groupby('conference').agg({
        'win_pct': 'mean',
        'avg_team_score': 'mean',
        'point_diff': 'mean'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_conf = go.Figure()
        
        colors = {'East': '#7C3AED', 'West': '#F7931E'}
        
        for conf in ['East', 'West']:
            conf_data = conf_stats[conf_stats['conference'] == conf]
            if len(conf_data) > 0:
                fig_conf.add_trace(go.Bar(
                    x=['Win %', 'Avg Score', 'Point Diff'],
                    y=[
                        conf_data['win_pct'].values[0],
                        conf_data['avg_team_score'].values[0],
                        conf_data['point_diff'].values[0] + 50  # Offset for visibility
                    ],
                    name=conf,
                    marker_color=colors[conf],
                    text=[
                        f"{conf_data['win_pct'].values[0]:.1f}%",
                        f"{conf_data['avg_team_score'].values[0]:.1f}",
                        f"{conf_data['point_diff'].values[0]:+.1f}"
                    ],
                    textposition='outside'
                ))
        
        fig_conf.update_layout(
            height=350,
            barmode='group',
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            legend=dict(orientation='h', y=1.1, font=dict(color='#6B7280')),
            margin=dict(l=40, r=40, t=40, b=40),
            template='plotly_white'
        )
        
        fig_conf.update_xaxes(showgrid=False, tickfont=dict(color='#6B7280'))
        fig_conf.update_yaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        
        st.plotly_chart(fig_conf, use_container_width=True)
    
    with col2:
        # Conference pie chart for wins
        conf_wins = filtered_stats.groupby('conference')['wins'].sum().reset_index()
        
        fig_pie = go.Figure(data=[go.Pie(
            labels=conf_wins['conference'],
            values=conf_wins['wins'],
            hole=0.5,
            marker=dict(colors=['#7C3AED', '#F7931E']),
            textinfo='label+percent',
            textfont=dict(color='white')
        )])
        
        fig_pie.update_layout(
            height=350,
            paper_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            showlegend=False,
            annotations=[dict(text='Wins', x=0.5, y=0.5, font_size=16, showarrow=False, font_color='#111827')],
            margin=dict(l=40, r=40, t=40, b=40),
            template='plotly_white'
        )
        
        st.plotly_chart(fig_pie, use_container_width=True)
    
    st.markdown("---")
    
    # Team comparison chart
    st.markdown("### 📊 Team Performance Comparison")
    
    if len(compare_stats) > 0:
        fig_team = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Win Percentage', 'Average Team Score')
        )
        
        # Sort by win percentage
        compare_stats = compare_stats.sort_values('win_pct', ascending=True)
        
        # Win percentage horizontal bar
        colors = ['#7C3AED' if c == 'East' else '#F7931E' for c in compare_stats['conference']]
        
        fig_team.add_trace(
            go.Bar(
                y=compare_stats['team'],
                x=compare_stats['win_pct'],
                orientation='h',
                marker_color=colors,
                text=compare_stats['win_pct'].round(1),
                textposition='outside',
                hovertemplate='%{y}<br>Win %: %{x:.1f}%<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Average score horizontal bar
        fig_team.add_trace(
            go.Bar(
                y=compare_stats['team'],
                x=compare_stats['avg_team_score'],
                orientation='h',
                marker_color=colors,
                text=compare_stats['avg_team_score'].round(1),
                textposition='outside',
                hovertemplate='%{y}<br>Avg Score: %{x:.1f}<extra></extra>'
            ),
            row=1, col=2
        )
        
        fig_team.update_layout(
            height=max(300, len(compare_stats) * 40 + 100),
            showlegend=False,
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            margin=dict(l=150, r=40, t=60, b=40),
            template='plotly_white'
        )
        
        fig_team.update_xaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        fig_team.update_yaxes(showgrid=False, tickfont=dict(color='#6B7280'))
        
        st.plotly_chart(fig_team, use_container_width=True)
    else:
        st.info("Select teams to compare their performance.")
    
    # Historical trend for selected teams
    if selected_teams and len(selected_teams) <= 4:
        st.markdown("### 📈 Historical Win % Trend")
        
        historical = team_stats[team_stats['team'].isin(selected_teams)]
        
        fig_trend = go.Figure()
        
        color_palette = ['#7C3AED', '#F7931E', '#10B981', '#3B82F6']
        
        for i, team in enumerate(selected_teams):
            team_hist = historical[historical['team'] == team].sort_values('season')
            fig_trend.add_trace(go.Scatter(
                x=team_hist['season'],
                y=team_hist['win_pct'],
                mode='lines+markers',
                name=team,
                line=dict(color=color_palette[i % len(color_palette)], width=2),
                hovertemplate=f'{team}<br>Season: %{{x}}<br>Win %: %{{y:.1f}}%<extra></extra>'
            ))
        
        fig_trend.update_layout(
            height=350,
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            legend=dict(orientation='h', y=1.15, font=dict(color='#6B7280')),
            yaxis_title='Win Percentage',
            xaxis_title='Season',
            margin=dict(l=40, r=40, t=60, b=40),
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
    
    # Insight box
    east_avg = conf_stats[conf_stats['conference'] == 'East']['win_pct'].values
    west_avg = conf_stats[conf_stats['conference'] == 'West']['win_pct'].values
    
    if len(east_avg) > 0 and len(west_avg) > 0:
        stronger = "Eastern" if east_avg[0] > west_avg[0] else "Western"
        st.markdown(f"""
        <div class="insight-box">
            <h4>💡 Conference Analysis</h4>
            <p>In the {selected_season}-{str(selected_season+1)[-2:]} season, the <strong>{stronger} Conference</strong> 
            showed stronger overall performance. Conference balance has shifted throughout NBA history, 
            with periods of dominance by each conference.</p>
        </div>
        """, unsafe_allow_html=True)
