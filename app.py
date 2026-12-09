from datetime import datetime
import json
import os
from flask import Flask, render_template_string

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROSTER_FILE = os.path.join(BASE_DIR, "players.json")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Octagram Monthly Leaderboard</title>
    <style>
        body {
            background-color: #141824;
            color: #FFFFFF;
            font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .header {
            background-color: #1E2538;
            width: 100%;
            text-align: center;
            padding: 18px 12px;
            box-sizing: border-box;
        }
        .header h1 {
            margin: 0;
            font-size: 1.35rem;
            color: #F5C542;
        }
        .header p {
            margin: 6px 0 0;
            font-size: 0.85rem;
            color: #9AA5B8;
        }
        .container {
            width: 100%;
            max-width: 480px;
            padding: 16px;
            box-sizing: border-box;
        }
        .card {
            background-color: #1E2538;
            border: 1px solid #2C3652;
            border-radius: 6px;
            padding: 12px 14px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .rank-1 { border: 2px solid #F5C542; }
        .rank-2 { border-color: #C0C0C0; }
        .rank-3 { border-color: #CD7F32; }
        .left {
            font-size: 1rem;
        }
        .rank-1 .left { color: #F5C542; font-weight: bold; }
        .rank-2 .left, .rank-3 .left { font-weight: bold; }
        .right {
            font-size: 0.9rem;
            color: #9AA5B8;
        }
        .rank-1 .right {
            color: #56CCF2;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏆 OFFICIAL LADDER LEADERBOARD 🏆</h1>
        <p>Updated: {{ timestamp }} &nbsp;•&nbsp; {{ players|length }} Duelists</p>
    </div>

    <div class="container">
        {% for p in players %}
            {% set rank = loop.index %}
            {% set status = "Placement" if p.matches < 20 else "Standard" %}
            <div class="card {% if rank <= 3 %}rank-{{ rank }}{% endif %}">
                <div class="left">
                    {% if rank == 1 %}👑 #1{% else %}#{{ rank }}{% endif %} &nbsp; {{ p.name }}
                </div>
                <div class="right">
                    {{ p.rating }} ({{ p.matches }} sets • {{ status }})
                </div>
            </div>
        {% endfor %}
    </div>
</body>
</html>
"""


def load_players():
  if not os.path.exists(ROSTER_FILE):
    return {}
  with open(ROSTER_FILE, "r", encoding="utf-8") as f:
    return json.load(f)


@app.route("/")
def leaderboard():
  players = load_players()
  sorted_players = sorted(
      players.values(),
      key=lambda p: (p["rating"], p["matches"]),
      reverse=True,
  )
  timestamp = datetime.now().strftime("%b %d, %Y  |  %I:%M %p")
  return render_template_string(
      HTML_TEMPLATE, players=sorted_players, timestamp=timestamp
  )


if __name__ == "__main__":
  app.run(debug=True)
