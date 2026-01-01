from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

# Database helper function
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Helper function to determine league from team name
def get_team_league(team_name):
    # EPL teams
    epl_teams = ['Arsenal', 'Liverpool', 'Manchester City', 'Chelsea', 'Manchester United', 
                 'Tottenham', 'Aston Villa', 'Newcastle United', 'Brighton', 'West Ham',
                 'Everton', 'Fulham', 'Crystal Palace', 'Brentford', 'Bournemouth', 'Wolves',
                 'Leeds United', 'Burnley', 'Nott\'ham Forest', 'Sunderland']
    
    # La Liga teams
    laliga_teams = ['Barcelona', 'Real Madrid', 'Atlético Madrid', 'Sevilla', 'Valencia',
                    'Villarreal', 'Athletic Club', 'Real Sociedad', 'Betis', 'Celta Vigo',
                    'Getafe', 'Girona', 'Mallorca', 'Osasuna', 'Rayo Vallecano', 'Alavés',
                    'Espanyol', 'Elche', 'Levante', 'Oviedo']
    
    if team_name in epl_teams:
        return 'EPL'
    elif team_name in laliga_teams:
        return 'La Liga'
    return 'Unknown'

# Helper function to calculate league standings
def calculate_standings(matches, league):
    standings = {}
    
    for match in matches:
        home_team = match['Home']
        away_team = match['Away']
        score = match['Score']
        
        # Skip if no score yet
        if not score or score == 'vs' or '-' not in score:
            continue
        
        # Check if both teams are in the same league
        if get_team_league(home_team) != league or get_team_league(away_team) != league:
            continue
        
        # Parse score
        try:
            home_goals, away_goals = map(int, score.split('-'))
        except:
            continue
        
        # Initialize teams if not in standings
        for team in [home_team, away_team]:
            if team not in standings:
                standings[team] = {
                    'team': team,
                    'played': 0,
                    'won': 0,
                    'drawn': 0,
                    'lost': 0,
                    'goals_for': 0,
                    'goals_against': 0,
                    'goal_difference': 0,
                    'points': 0,
                    'logo': f'teams_logos/{team}.png'
                }
        
        # Update home team stats
        standings[home_team]['played'] += 1
        standings[home_team]['goals_for'] += home_goals
        standings[home_team]['goals_against'] += away_goals
        
        # Update away team stats
        standings[away_team]['played'] += 1
        standings[away_team]['goals_for'] += away_goals
        standings[away_team]['goals_against'] += home_goals
        
        # Determine result
        if home_goals > away_goals:
            # Home win
            standings[home_team]['won'] += 1
            standings[home_team]['points'] += 3
            standings[away_team]['lost'] += 1
        elif home_goals < away_goals:
            # Away win
            standings[away_team]['won'] += 1
            standings[away_team]['points'] += 3
            standings[home_team]['lost'] += 1
        else:
            # Draw
            standings[home_team]['drawn'] += 1
            standings[away_team]['drawn'] += 1
            standings[home_team]['points'] += 1
            standings[away_team]['points'] += 1
    
    # Calculate goal difference
    for team in standings.values():
        team['goal_difference'] = team['goals_for'] - team['goals_against']
    
    # Sort by points (desc), then goal difference (desc), then goals for (desc)
    sorted_standings = sorted(
        standings.values(),
        key=lambda x: (x['points'], x['goal_difference'], x['goals_for']),
        reverse=True
    )
    
    # Add position
    for i, team in enumerate(sorted_standings, 1):
        team['position'] = i
    
    return sorted_standings

def get_team_league_original(team_name):
    # EPL teams
    epl_teams = ['Arsenal', 'Liverpool', 'Manchester City', 'Chelsea', 'Manchester United', 
                 'Tottenham', 'Aston Villa', 'Newcastle United', 'Brighton', 'West Ham',
                 'Everton', 'Fulham', 'Crystal Palace', 'Brentford', 'Bournemouth', 'Wolves',
                 'Leeds United', 'Burnley', 'Nott\'ham Forest', 'Sunderland']
    
    # La Liga teams
    laliga_teams = ['Barcelona', 'Real Madrid', 'Atlético Madrid', 'Sevilla', 'Valencia',
                    'Villarreal', 'Athletic Club', 'Real Sociedad', 'Betis', 'Celta Vigo',
                    'Getafe', 'Girona', 'Mallorca', 'Osasuna', 'Rayo Vallecano', 'Alavés',
                    'Espanyol', 'Elche', 'Levante', 'Oviedo']
    
    if team_name in epl_teams:
        return 'EPL'
    elif team_name in laliga_teams:
        return 'La Liga'
    return 'Unknown'

@app.route("/")
def home():
    return render_template("page.html")

@app.route("/epl/teams")
def epl_teams():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT teams FROM "40teams"')
    all_teams = cursor.fetchall()
    conn.close()
    
    # Filter EPL teams
    teams_data = []
    for team in all_teams:
        team_name = team['teams']
        league = get_team_league(team_name)
        if league == 'EPL':
            teams_data.append({
                'name': team_name,
                'logo': f'teams_logos/{team_name}.png',
                'league': league
            })
    
    # Get EPL fixtures
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM matches ORDER BY Week, Date, Time')
    all_matches = cursor.fetchall()
    conn.close()
    
    # Filter EPL matches
    fixtures = []
    for match in all_matches:
        home_league = get_team_league(match['Home'])
        away_league = get_team_league(match['Away'])
        if home_league == 'EPL' and away_league == 'EPL':
            fixtures.append(dict(match))
    
    return render_template("teams.html", teams=teams_data, fixtures=fixtures, league_name="Premier League", league_code="epl")

@app.route("/laliga/teams")
def laliga_teams():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT teams FROM "40teams"')
    all_teams = cursor.fetchall()
    conn.close()
    
    # Filter La Liga teams
    teams_data = []
    for team in all_teams:
        team_name = team['teams']
        league = get_team_league(team_name)
        if league == 'La Liga':
            teams_data.append({
                'name': team_name,
                'logo': f'teams_logos/{team_name}.png',
                'league': league
            })
    
    # Get La Liga fixtures
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM matches ORDER BY Week, Date, Time')
    all_matches = cursor.fetchall()
    conn.close()
    
    # Filter La Liga matches
    fixtures = []
    for match in all_matches:
        home_league = get_team_league(match['Home'])
        away_league = get_team_league(match['Away'])
        if home_league == 'La Liga' and away_league == 'La Liga':
            fixtures.append(dict(match))
    
    return render_template("teams.html", teams=teams_data, fixtures=fixtures, league_name="La Liga", league_code="laliga")

@app.route("/epl/fixtures")
def epl_fixtures():
    return epl_teams()  # Reuse teams page for now

@app.route("/laliga/fixtures")
def laliga_fixtures():
    return laliga_teams()  # Reuse teams page for now

@app.route("/epl/rankings")
def epl_rankings():
    # Get all matches
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM matches')
    all_matches = cursor.fetchall()
    conn.close()
    
    # Calculate EPL standings
    standings = calculate_standings(all_matches, 'EPL')
    
    return render_template("rankings.html", standings=standings, league_name="Premier League", league_code="epl")

@app.route("/laliga/rankings")
def laliga_rankings():
    # Get all matches
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM matches')
    all_matches = cursor.fetchall()
    conn.close()
    
    # Calculate La Liga standings
    standings = calculate_standings(all_matches, 'La Liga')
    
    return render_template("rankings.html", standings=standings, league_name="La Liga", league_code="laliga")

if __name__ == "__main__":
    app.run(debug=True)

