"""
Team Consistency & Rankings Component
Displays win-loss patterns and team rankings
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st


def render_team_rankings(team_stats: pd.DataFrame, seasons: list):
    """Render the Team Consistency & Rankings section."""
    
    st.markdown("""
    <div class="section-header">
        <h2>🥇 Team Consistency & Rankings</h2>
        <p class="insight-text">Explore team performance patterns and historical rankings</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Filters
    col1, col2 = st.columns(2)
    
    with col1:
        selected_season = st.selectbox(
            "Select Season",
            options=sorted(seasons, reverse=True),
            key="ranking_season_filter"
        )
    
    with col2:
        view_type = st.selectbox(
            "View",
            options=['Current Season', 'Historical Trends'],
            key="ranking_view"
        )
    
    st.markdown("---")
    
    if view_type == 'Current Season':
        # Current season rankings
        season_data = team_stats[team_stats['season'] == selected_season].copy()
        season_data = season_data.sort_values('win_pct', ascending=False)
        
        # Top teams visualization
        st.markdown("### 🏆 Season Standings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Eastern Conference**")
            east = season_data[season_data['conference'] == 'East'].head(8)
            
            fig_east = go.Figure()
            fig_east.add_trace(go.Bar(
                y=east['team'],
                x=east['win_pct'],
                orientation='h',
                marker_color='#7C3AED',
                text=[f"{w:.0f}-{l:.0f}" for w, l in zip(east['wins'], east['losses'])],
                textposition='outside',
                hovertemplate='%{y}<br>Win %: %{x:.1f}%<br>Record: %{text}<extra></extra>'
            ))
            
            fig_east.update_layout(
                height=350,
                paper_bgcolor='#FFFFFF',
                plot_bgcolor='#FFFFFF',
                font=dict(color='#111827'),
                xaxis_title='Win Percentage',
                margin=dict(l=150, r=60, t=20, b=40),
                template='plotly_white'
            )
            fig_east.update_xaxes(
                showgrid=True,
                gridwidth=1,
                gridcolor='#F3F4F6',
                range=[0, 100],
                tickfont=dict(color='#6B7280')
            )
            fig_east.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color='#6B7280'))
            
            st.plotly_chart(fig_east, use_container_width=True)
        
        with col2:
            st.markdown("**Western Conference**")
            west = season_data[season_data['conference'] == 'West'].head(8)
            
            fig_west = go.Figure()
            fig_west.add_trace(go.Bar(
                y=west['team'],
                x=west['win_pct'],
                orientation='h',
                marker_color='#F7931E',
                text=[f"{w:.0f}-{l:.0f}" for w, l in zip(west['wins'], west['losses'])],
                textposition='outside',
                hovertemplate='%{y}<br>Win %: %{x:.1f}%<br>Record: %{text}<extra></extra>'
            ))
            
            fig_west.update_layout(
                height=350,
                paper_bgcolor='#FFFFFF',
                plot_bgcolor='#FFFFFF',
                font=dict(color='#111827'),
                xaxis_title='Win Percentage',
                margin=dict(l=150, r=60, t=20, b=40),
                template='plotly_white'
            )
            fig_west.update_xaxes(
                showgrid=True,
                gridwidth=1,
                gridcolor='#F3F4F6',
                range=[0, 100],
                tickfont=dict(color='#6B7280')
            )
            fig_west.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color='#6B7280'))
            
            st.plotly_chart(fig_west, use_container_width=True)
        
        st.markdown("---")
        
        # Win-Loss distribution
        st.markdown("### 📊 League-Wide Win Distribution")
        
        fig_dist = go.Figure()
        
        fig_dist.add_trace(go.Histogram(
            x=season_data['win_pct'],
            nbinsx=15,
            marker_color='#7C3AED',
            opacity=0.8,
            hovertemplate='Win %: %{x:.0f}-%{x:.0f}<br>Teams: %{y}<extra></extra>'
        ))
        
        fig_dist.update_layout(
            height=300,
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            xaxis_title='Win Percentage',
            yaxis_title='Number of Teams',
            margin=dict(l=40, r=40, t=20, b=40),
            template='plotly_white'
        )
        
        fig_dist.update_xaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        fig_dist.update_yaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        
        st.plotly_chart(fig_dist, use_container_width=True)
        
    else:
        # Historical trends
        st.markdown("### 📈 Historical Performance Trends")
        
        # Calculate average win percentage per team across all seasons
        team_avg = team_stats.groupby('team').agg({
            'win_pct': ['mean', 'std'],
            'wins': 'sum',
            'conference': 'first'
        }).reset_index()
        
        team_avg.columns = ['team', 'avg_win_pct', 'win_pct_std', 'total_wins', 'conference']
        team_avg = team_avg.sort_values('avg_win_pct', ascending=False)
        
        # Top performers
        st.markdown("**Most Consistent Top Performers (2004-2024)**")
        
        top_teams = team_avg.head(10)
        
        fig_top = go.Figure()
        
        colors = ['#7C3AED' if c == 'East' else '#F7931E' for c in top_teams['conference']]
        
        fig_top.add_trace(go.Bar(
            y=top_teams['team'],
            x=top_teams['avg_win_pct'],
            orientation='h',
            marker_color=colors,
            error_x=dict(
                type='data',
                array=top_teams['win_pct_std'],
                visible=True,
                color='#E5E7EB'
            ),
            text=top_teams['avg_win_pct'].round(1),
            textposition='outside',
            hovertemplate='%{y}<br>Avg Win %: %{x:.1f}%<br>Std Dev: ±%{error_x.array:.1f}<extra></extra>'
        ))
        
        fig_top.update_layout(
            height=400,
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            xaxis_title='Average Win Percentage (with std dev)',
            margin=dict(l=180, r=60, t=20, b=40),
            template='plotly_white'
        )
        
        fig_top.update_xaxes(
            showgrid=True,
            gridwidth=1,
            gridcolor='#F3F4F6',
            tickfont=dict(color='#6B7280')
        )
        fig_top.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(color='#6B7280'))
        
        st.plotly_chart(fig_top, use_container_width=True)
        
        st.markdown("---")
        
        # Heatmap of team performance across seasons
        st.markdown("### 🌡️ Team Performance Heatmap")
        
        # Pivot for heatmap
        pivot_data = team_stats.pivot_table(
            index='team',
            columns='season',
            values='win_pct',
            aggfunc='mean'
        )
        
        # Sort by average performance
        pivot_data['avg'] = pivot_data.mean(axis=1)
        pivot_data = pivot_data.sort_values('avg', ascending=False).drop('avg', axis=1)
        
        # Take top 15 teams
        pivot_data = pivot_data.head(15)
        
        fig_heat = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=[str(s) for s in pivot_data.columns],
            y=pivot_data.index,
            colorscale='RdYlGn',
            zmin=20,
            zmax=80,
            hovertemplate='Team: %{y}<br>Season: %{x}<br>Win %: %{z:.1f}%<extra></extra>',
            colorbar=dict(title='Win %')
        ))
        
        fig_heat.update_layout(
            height=500,
            paper_bgcolor='#FFFFFF',
            plot_bgcolor='#FFFFFF',
            font=dict(color='#111827'),
            margin=dict(l=180, r=40, t=20, b=60),
            xaxis=dict(tickangle=45, tickfont=dict(color='#6B7280')),
            yaxis=dict(tickfont=dict(color='#6B7280')),
            template='plotly_white'
        )
        
        st.plotly_chart(fig_heat, use_container_width=True)
    
    # Insight box
    if view_type == 'Current Season':
        season_data = team_stats[team_stats['season'] == selected_season]
        top_team = season_data.nlargest(1, 'win_pct').iloc[0]
        st.markdown(f"""
        <div class="insight-box">
            <h4>💡 Season Insight</h4>
            <p>The <strong>{top_team['team']}</strong> leads the {selected_season}-{str(selected_season+1)[-2:]} season 
            with a <strong>{top_team['win_pct']:.1f}% win rate</strong>. Their average scoring of 
            {top_team['avg_team_score']:.1f} points per game places them among the league's elite offenses.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box">
            <h4>💡 Historical Pattern</h4>
            <p>The heatmap reveals <strong>dynasty periods</strong> - sustained stretches of dominance by certain teams. 
            The error bars in the top performers chart indicate consistency; lower deviation means more 
            reliable performance across seasons.</p>
        </div>
        """, unsafe_allow_html=True)
