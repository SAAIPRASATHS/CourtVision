"""
NBA Data Loader and Preprocessor
Handles data loading, cleaning, and aggregation
"""

import pandas as pd
import numpy as np
from pathlib import Path
import os

# NBA Teams with conferences
NBA_TEAMS = {
    # Eastern Conference
    'Atlanta Hawks': 'East', 'Boston Celtics': 'East', 'Brooklyn Nets': 'East',
    'Charlotte Hornets': 'East', 'Chicago Bulls': 'East', 'Cleveland Cavaliers': 'East',
    'Detroit Pistons': 'East', 'Indiana Pacers': 'East', 'Miami Heat': 'East',
    'Milwaukee Bucks': 'East', 'New York Knicks': 'East', 'Orlando Magic': 'East',
    'Philadelphia 76ers': 'East', 'Toronto Raptors': 'East', 'Washington Wizards': 'East',
    # Western Conference
    'Dallas Mavericks': 'West', 'Denver Nuggets': 'West', 'Golden State Warriors': 'West',
    'Houston Rockets': 'West', 'Los Angeles Clippers': 'West', 'Los Angeles Lakers': 'West',
    'Memphis Grizzlies': 'West', 'Minnesota Timberwolves': 'West', 'New Orleans Pelicans': 'West',
    'Oklahoma City Thunder': 'West', 'Phoenix Suns': 'West', 'Portland Trail Blazers': 'West',
    'Sacramento Kings': 'West', 'San Antonio Spurs': 'West', 'Utah Jazz': 'West'
}

TEAM_LIST = list(NBA_TEAMS.keys())

# Sample player names pool
FIRST_NAMES = ['LeBron', 'Stephen', 'Kevin', 'Giannis', 'Luka', 'Joel', 'Jayson', 'Nikola', 
               'Damian', 'Anthony', 'Devin', 'Ja', 'Trae', 'Donovan', 'Zion', 'James',
               'Russell', 'Chris', 'Kawhi', 'Paul', 'Kyrie', 'Bradley', 'DeMar', 'Jimmy',
               'Karl', 'Bam', 'Draymond', 'Klay', 'Khris', 'Jrue', 'Pascal', 'Fred',
               'Tyler', 'Mikal', 'Desmond', 'Tyrese', 'Cade', 'Evan', 'Scottie', 'Paolo']

LAST_NAMES = ['James', 'Curry', 'Durant', 'Antetokounmpo', 'Doncic', 'Embiid', 'Tatum', 'Jokic',
              'Lillard', 'Davis', 'Booker', 'Morant', 'Young', 'Mitchell', 'Williamson', 'Harden',
              'Westbrook', 'Paul', 'Leonard', 'George', 'Irving', 'Beal', 'DeRozan', 'Butler',
              'Towns', 'Adebayo', 'Green', 'Thompson', 'Middleton', 'Holiday', 'Siakam', 'VanVleet',
              'Herro', 'Bridges', 'Bane', 'Haliburton', 'Cunningham', 'Mobley', 'Barnes', 'Banchero']


def generate_synthetic_nba_data(start_season: int = 2004, end_season: int = 2024) -> pd.DataFrame:
    """
    Generate synthetic NBA data that mirrors real statistical distributions.
    Creates player-level game statistics across multiple seasons.
    """
    np.random.seed(42)  # For reproducibility
    
    all_data = []
    
    for season in range(start_season, end_season + 1):
        # Generate players for this season (around 450 active players)
        num_players = np.random.randint(420, 480)
        
        for player_idx in range(num_players):
            # Generate player name
            first_name = np.random.choice(FIRST_NAMES)
            last_name = np.random.choice(LAST_NAMES)
            player_name = f"{first_name} {last_name}"
            
            # Assign to a team
            team = np.random.choice(TEAM_LIST)
            conference = NBA_TEAMS[team]
            
            # Player archetype affects stats (star, starter, bench)
            archetype = np.random.choice(['star', 'starter', 'bench'], p=[0.08, 0.32, 0.60])
            
            # Games played based on archetype
            if archetype == 'star':
                games_played = np.random.randint(65, 82)
                ppg_base = np.random.uniform(22, 32)
                rpg_base = np.random.uniform(5, 12)
                apg_base = np.random.uniform(4, 10)
            elif archetype == 'starter':
                games_played = np.random.randint(55, 78)
                ppg_base = np.random.uniform(12, 22)
                rpg_base = np.random.uniform(3, 8)
                apg_base = np.random.uniform(2, 6)
            else:
                games_played = np.random.randint(20, 65)
                ppg_base = np.random.uniform(4, 12)
                rpg_base = np.random.uniform(1, 5)
                apg_base = np.random.uniform(0.5, 3)
            
            # Era adjustment (scoring has increased over years)
            era_factor = 1 + (season - 2004) * 0.008
            ppg = ppg_base * era_factor + np.random.normal(0, 1)
            
            # Generate game-by-game stats
            for game_num in range(games_played):
                is_home = np.random.choice([True, False])
                opponent = np.random.choice([t for t in TEAM_LIST if t != team])
                
                # Home advantage
                home_boost = 1.05 if is_home else 0.95
                
                # Game stats with variation
                pts = max(0, int(ppg * home_boost + np.random.normal(0, 5)))
                reb = max(0, int(rpg_base + np.random.normal(0, 2)))
                ast = max(0, int(apg_base + np.random.normal(0, 1.5)))
                stl = max(0, int(np.random.exponential(0.8)))
                blk = max(0, int(np.random.exponential(0.5)))
                tov = max(0, int(np.random.exponential(1.5)))
                
                # Shooting stats
                fga = max(1, int(pts / 2.2 + np.random.normal(0, 3)))
                fgm = max(0, min(fga, int(fga * np.random.uniform(0.38, 0.55))))
                
                fta = max(0, int(pts * 0.25 + np.random.normal(0, 2)))
                ftm = max(0, min(fta, int(fta * np.random.uniform(0.70, 0.90))))
                
                tpa = max(0, int(fga * np.random.uniform(0.25, 0.45)))
                tpm = max(0, min(tpa, int(tpa * np.random.uniform(0.30, 0.42))))
                
                min_played = max(5, min(48, int(np.random.normal(25 if archetype != 'bench' else 15, 8))))
                
                # Win/loss (slight home advantage)
                win_prob = 0.55 if is_home else 0.45
                did_win = np.random.random() < win_prob
                
                # Team score
                team_score = int(np.random.normal(108 * era_factor, 12))
                opp_score = team_score + np.random.randint(-20, 20)
                if did_win:
                    team_score, opp_score = max(team_score, opp_score), min(team_score, opp_score)
                else:
                    team_score, opp_score = min(team_score, opp_score), max(team_score, opp_score)
                
                all_data.append({
                    'season': season,
                    'season_label': f"{season}-{str(season+1)[-2:]}",
                    'player_name': player_name,
                    'team': team,
                    'conference': conference,
                    'opponent': opponent,
                    'is_home': is_home,
                    'game_type': 'Home' if is_home else 'Away',
                    'did_win': did_win,
                    'result': 'W' if did_win else 'L',
                    'team_score': team_score,
                    'opponent_score': opp_score,
                    'minutes': min_played,
                    'points': pts,
                    'rebounds': reb,
                    'assists': ast,
                    'steals': stl,
                    'blocks': blk,
                    'turnovers': tov,
                    'fgm': fgm,
                    'fga': fga,
                    'fg_pct': round(fgm / fga * 100, 1) if fga > 0 else 0,
                    'tpm': tpm,
                    'tpa': tpa,
                    'tp_pct': round(tpm / tpa * 100, 1) if tpa > 0 else 0,
                    'ftm': ftm,
                    'fta': fta,
                    'ft_pct': round(ftm / fta * 100, 1) if fta > 0 else 0,
                    'plus_minus': np.random.randint(-25, 25),
                    'archetype': archetype
                })
    
    df = pd.DataFrame(all_data)
    return df


def load_data(data_path: str = None) -> pd.DataFrame:
    """Load NBA data from CSV or generate synthetic data if not available."""
    if data_path is None:
        data_path = Path(__file__).parent.parent / 'data' / 'nba_data.csv'
    
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
    else:
        # Generate synthetic data
        df = generate_synthetic_nba_data()
        # Save for future use
        os.makedirs(os.path.dirname(data_path), exist_ok=True)
        df.to_csv(data_path, index=False)
    
    return df


def get_season_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Get league-wide season summaries."""
    season_stats = df.groupby('season').agg({
        'points': 'mean',
        'rebounds': 'mean',
        'assists': 'mean',
        'team_score': 'mean',
        'tpm': 'sum',
        'tpa': 'sum',
        'fgm': 'sum',
        'fga': 'sum'
    }).reset_index()
    
    season_stats['avg_ppg'] = season_stats['points'].round(1)
    season_stats['avg_rpg'] = season_stats['rebounds'].round(1)
    season_stats['avg_apg'] = season_stats['assists'].round(1)
    season_stats['avg_team_score'] = season_stats['team_score'].round(1)
    season_stats['league_fg_pct'] = (season_stats['fgm'] / season_stats['fga'] * 100).round(1)
    season_stats['league_tp_pct'] = (season_stats['tpm'] / season_stats['tpa'] * 100).round(1)
    
    return season_stats


def get_team_stats(df: pd.DataFrame, season: int = None) -> pd.DataFrame:
    """Get team-level statistics."""
    if season:
        df = df[df['season'] == season]
    
    # Group by team and season for unique games
    team_games = df.groupby(['season', 'team', 'conference']).agg({
        'did_win': 'sum',
        'team_score': 'mean',
        'opponent_score': 'mean',
        'points': 'mean',
        'rebounds': 'mean',
        'assists': 'mean'
    }).reset_index()
    
    # Count games per team-season
    game_counts = df.groupby(['season', 'team']).size().reset_index(name='games')
    team_games = team_games.merge(game_counts, on=['season', 'team'])
    
    # Approximate wins from player data
    team_games['wins'] = team_games['did_win'].astype(int)
    team_games['losses'] = team_games['games'] - team_games['wins']
    team_games['win_pct'] = (team_games['wins'] / team_games['games'] * 100).round(1)
    team_games['avg_team_score'] = team_games['team_score'].round(1)
    team_games['avg_opp_score'] = team_games['opponent_score'].round(1)
    team_games['point_diff'] = (team_games['avg_team_score'] - team_games['avg_opp_score']).round(1)
    
    return team_games


def get_player_stats(df: pd.DataFrame, season: int = None, min_games: int = 20) -> pd.DataFrame:
    """Get player-level aggregated statistics."""
    if season:
        df = df[df['season'] == season]
    
    player_stats = df.groupby(['season', 'player_name', 'team', 'conference']).agg({
        'points': ['sum', 'mean', 'std'],
        'rebounds': ['sum', 'mean'],
        'assists': ['sum', 'mean'],
        'steals': ['sum', 'mean'],
        'blocks': ['sum', 'mean'],
        'turnovers': ['sum', 'mean'],
        'fgm': 'sum',
        'fga': 'sum',
        'ftm': 'sum',
        'fta': 'sum',
        'minutes': 'sum'
    }).reset_index()
    
    # Flatten column names
    player_stats.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                            for col in player_stats.columns]
    
    # Rename columns
    player_stats = player_stats.rename(columns={
        'points_sum': 'total_points',
        'points_mean': 'ppg',
        'points_std': 'ppg_std',
        'rebounds_sum': 'total_rebounds',
        'rebounds_mean': 'rpg',
        'assists_sum': 'total_assists',
        'assists_mean': 'apg',
        'steals_sum': 'total_steals',
        'steals_mean': 'spg',
        'blocks_sum': 'total_blocks',
        'blocks_mean': 'bpg',
        'turnovers_sum': 'total_turnovers',
        'turnovers_mean': 'topg',
        'minutes_sum': 'total_minutes',
        'fgm_sum': 'fgm',
        'fga_sum': 'fga',
        'ftm_sum': 'ftm',
        'fta_sum': 'fta'
    })
    
    # Count games
    game_counts = df.groupby(['season', 'player_name']).size().reset_index(name='games_played')
    player_stats = player_stats.merge(game_counts, on=['season', 'player_name'])
    
    # Filter by minimum games
    player_stats = player_stats[player_stats['games_played'] >= min_games]
    
    # Calculate shooting percentages
    player_stats['fg_pct'] = (player_stats['fgm'] / player_stats['fga'] * 100).round(1)
    player_stats['ft_pct'] = (player_stats['ftm'] / player_stats['fta'] * 100).round(1)
    
    # Round stats
    for col in ['ppg', 'rpg', 'apg', 'spg', 'bpg', 'topg']:
        if col in player_stats.columns:
            player_stats[col] = player_stats[col].round(1)

    
    return player_stats


def get_home_away_stats(df: pd.DataFrame, season: int = None) -> pd.DataFrame:
    """Get home vs away performance comparison."""
    if season:
        df = df[df['season'] == season]
    
    home_away = df.groupby(['season', 'team', 'conference', 'is_home']).agg({
        'did_win': 'sum',
        'team_score': 'mean',
        'points': 'mean'
    }).reset_index()
    
    # Count games
    game_counts = df.groupby(['season', 'team', 'is_home']).size().reset_index(name='games')
    home_away = home_away.merge(game_counts, on=['season', 'team', 'is_home'])
    
    home_away['win_pct'] = (home_away['did_win'] / home_away['games'] * 100).round(1)
    home_away['avg_score'] = home_away['team_score'].round(1)
    home_away['game_type'] = home_away['is_home'].map({True: 'Home', False: 'Away'})
    
    return home_away


if __name__ == '__main__':
    # Generate and save data
    print("Generating synthetic NBA data...")
    df = generate_synthetic_nba_data()
    data_path = Path(__file__).parent.parent / 'data' / 'nba_data.csv'
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    df.to_csv(data_path, index=False)
    print(f"Data saved to {data_path}")
    print(f"Total records: {len(df):,}")
    print(f"Seasons: {df['season'].min()} - {df['season'].max()}")
    print(f"Unique players: {df['player_name'].nunique():,}")
    print(f"Teams: {df['team'].nunique()}")
