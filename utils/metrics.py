"""
NBA Metrics Calculator
Player Efficiency Index and other custom metrics
"""

import pandas as pd
import numpy as np


def calculate_player_efficiency_index(player_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate Player Efficiency Index (PEI) - a non-predictive,
    explainable composite metric for player performance.
    
    Formula:
    PEI = (PTS + REB + AST + STL + BLK - (FGA - FGM) - (FTA - FTM) - TO) / GP
    
    Normalized to 0-100 scale for easier interpretation.
    """
    df = player_stats.copy()
    
    # Calculate raw PEI components
    positive_contributions = (
        df['total_points'] + 
        df['total_rebounds'] + 
        df['total_assists'] + 
        df['total_steals'] + 
        df['total_blocks']
    )
    
    negative_contributions = (
        (df['fga'] - df['fgm']) +  # Missed field goals
        (df['fta'] - df['ftm']) +  # Missed free throws
        df['total_turnovers']
    )
    
    # Raw PEI per game
    df['pei_raw'] = (positive_contributions - negative_contributions) / df['games_played']
    
    # Normalize to 0-100 scale
    min_pei = df['pei_raw'].min()
    max_pei = df['pei_raw'].max()
    df['pei'] = ((df['pei_raw'] - min_pei) / (max_pei - min_pei) * 100).round(1)
    
    # PEI tier classification
    df['pei_tier'] = pd.cut(
        df['pei'],
        bins=[0, 25, 50, 75, 90, 100],
        labels=['Bench', 'Role Player', 'Starter', 'All-Star', 'MVP Caliber']
    )
    
    return df


def calculate_consistency_score(player_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate player consistency score based on standard deviation of performance.
    Lower variability = higher consistency.
    """
    df = player_stats.copy()
    
    # Use PPG standard deviation (inverse relationship with consistency)
    if 'ppg_std' in df.columns:
        # Fill NaN with mean std
        df['ppg_std'] = df['ppg_std'].fillna(df['ppg_std'].mean())
        
        # Normalize: higher score = more consistent
        max_std = df['ppg_std'].max()
        df['consistency_score'] = ((max_std - df['ppg_std']) / max_std * 100).round(1)
    else:
        df['consistency_score'] = 50.0  # Default if no std available
    
    return df


def calculate_team_performance_score(team_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate a composite team performance score.
    Based on: win percentage, point differential, and scoring
    """
    df = team_stats.copy()
    
    # Normalize each component to 0-100
    for col in ['win_pct', 'point_diff', 'avg_team_score']:
        if col in df.columns:
            min_val = df[col].min()
            max_val = df[col].max()
            if max_val > min_val:
                df[f'{col}_norm'] = ((df[col] - min_val) / (max_val - min_val) * 100).round(1)
            else:
                df[f'{col}_norm'] = 50.0
    
    # Weighted team score
    df['team_performance_score'] = (
        df.get('win_pct_norm', 50) * 0.5 +
        df.get('point_diff_norm', 50) * 0.3 +
        df.get('avg_team_score_norm', 50) * 0.2
    ).round(1)
    
    return df


def calculate_home_advantage_index(home_away_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate home court advantage index per team.
    Compares home vs away win percentages and scoring.
    """
    df = home_away_stats.copy()
    
    # Pivot to get home and away side by side
    pivot_wins = df.pivot_table(
        index=['season', 'team', 'conference'],
        columns='game_type',
        values='win_pct',
        aggfunc='mean'
    ).reset_index()
    
    pivot_scores = df.pivot_table(
        index=['season', 'team', 'conference'],
        columns='game_type',
        values='avg_score',
        aggfunc='mean'
    ).reset_index()
    
    # Merge pivots
    result = pivot_wins.merge(
        pivot_scores,
        on=['season', 'team', 'conference'],
        suffixes=('_winpct', '_score')
    )
    
    # Calculate advantage metrics
    if 'Home' in result.columns and 'Away' in result.columns:
        result['home_win_advantage'] = (result['Home'] - result['Away']).round(1)
    
    # Rename columns for clarity
    result.columns = [str(col).replace('_winpct', '').replace('_score', '_pts') 
                      for col in result.columns]
    
    return result


def get_standout_players(player_stats: pd.DataFrame, season: int, top_n: int = 10) -> pd.DataFrame:
    """
    Identify standout players for a given season based on PEI.
    """
    df = player_stats[player_stats['season'] == season].copy()
    
    # Calculate PEI if not present
    if 'pei' not in df.columns:
        df = calculate_player_efficiency_index(df)
    
    # Sort by PEI and get top players
    standouts = df.nlargest(top_n, 'pei')
    
    return standouts[['player_name', 'team', 'conference', 'games_played', 
                      'ppg', 'rpg', 'apg', 'pei', 'pei_tier']]


def get_era_comparison(season_stats: pd.DataFrame) -> dict:
    """
    Compare different NBA eras based on scoring trends.
    """
    eras = {
        'Early 2000s (2004-2009)': (2004, 2009),
        'Post-Recession (2010-2014)': (2010, 2014),
        'Analytics Era (2015-2019)': (2015, 2019),
        'Modern Era (2020-2024)': (2020, 2024)
    }
    
    comparison = {}
    for era_name, (start, end) in eras.items():
        era_data = season_stats[
            (season_stats['season'] >= start) & 
            (season_stats['season'] <= end)
        ]
        if len(era_data) > 0:
            comparison[era_name] = {
                'avg_ppg': era_data['avg_ppg'].mean().round(1),
                'avg_team_score': era_data['avg_team_score'].mean().round(1),
                'seasons': len(era_data)
            }
    
    return comparison
