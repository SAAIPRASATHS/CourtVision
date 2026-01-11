# 🏀 NBA Analytics Dashboard

An interactive analytics dashboard built with Python that visualizes 20 years of NBA statistics (2004-2024). This dashboard transforms basketball data into clear, engaging insights for fans and analysts.

## 🎯 Features

### 1. League Trends Analysis
- Season-wise average points per game visualization
- Scoring evolution timeline with era comparisons
- Key insights on how the game has changed over time

### 2. Team & Conference Comparison
- East vs West conference performance analysis
- Multi-team comparison charts
- Historical win percentage trends
- Interactive filters for deep-dive analysis

### 3. Player Performance Insights
- **Player Efficiency Index (PEI)** - A custom composite metric:
  ```
  PEI = (PTS + REB + AST + STL + BLK - Missed FG - Missed FT - TO) / GP
  ```
- Season leaders in scoring, rebounding, and assists
- Player consistency scatter plots
- Individual player radar charts

### 4. Team Consistency & Rankings
- Conference standings by season
- Win-loss distribution analysis
- Historical performance heatmap
- Most consistent top performers over 20 years

### 5. Home vs Away Performance
- League-wide home court advantage metrics
- Team-specific home/away comparisons
- Historical trend of home advantage
- Teams with the strongest home court impact

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. Clone or navigate to the project directory:
   ```bash
   cd nba_dashboard
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the dashboard:
   ```bash
   streamlit run app.py
   ```

4. Open your browser to `http://localhost:8501`

## 📦 Project Structure

```
nba_dashboard/
├── app.py                  # Main Streamlit application
├── data/
│   └── nba_data.csv        # NBA dataset (auto-generated)
├── utils/
│   ├── __init__.py
│   ├── data_loader.py      # Data loading and preprocessing
│   └── metrics.py          # Custom metrics calculations
├── components/
│   ├── __init__.py
│   ├── league_trends.py    # League trends visualizations
│   ├── team_comparison.py  # Team comparison charts
│   ├── player_insights.py  # Player analytics
│   ├── team_rankings.py    # Rankings and standings
│   └── home_away.py        # Home/away analysis
├── requirements.txt
└── README.md
```

## 📊 Data

The dashboard uses synthetic NBA data that mirrors realistic statistical distributions:
- **Seasons:** 2004-2024
- **Teams:** All 30 NBA franchises
- **Players:** ~450 per season with realistic stat distributions
- **Metrics:** Points, rebounds, assists, steals, blocks, shooting percentages, and more

## 🎨 Design Philosophy

- **Modern Dark Theme:** Sports-analytics inspired design with orange accents
- **Interactive Filters:** Season, team, conference, and player filters throughout
- **Tooltips:** Hover details on all charts for deeper exploration
- **Insight Boxes:** Key takeaways highlighted for each visualization
- **Responsive Layout:** Clean, uncluttered interface that adapts to screen size

## 💡 Key Insights Discovered

1. **Scoring Evolution:** The NBA has seen a significant increase in scoring, particularly in the modern era (2020-2024), driven by the three-point revolution and pace of play changes.

2. **Conference Balance:** Conference dominance has shifted throughout history, with periods of Eastern and Western superiority.

3. **Home Court Advantage:** While still significant, home court advantage has slightly decreased over the years as teams have adapted to travel and away environments.

4. **Player Efficiency:** The PEI metric reveals that the most efficient players combine high scoring with low turnovers and strong shooting percentages.

## 🛠️ Technology Stack

- **Python 3.8+**
- **Streamlit** - Dashboard framework
- **Plotly** - Interactive visualizations
- **Pandas** - Data processing
- **NumPy** - Numerical computations

## 📝 Notes

- This dashboard uses synthetic data for demonstration purposes
- No predictive modeling or forecasting is included
- All insights are based on historical pattern analysis
- The Player Efficiency Index is a simplified, explainable metric

---

*Built as a demonstration of data analytics and visualization best practices.*
