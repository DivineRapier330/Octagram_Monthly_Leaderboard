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
    <title>Official Ladder Standings</title>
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
            max-width: 500px;
            padding: 16px;
            box-sizing: border-box;
            position: relative;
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
            position: relative;
            will-change: transform, box-shadow;
        }
        .rank-1 { border: 2px solid #F5C542; }
        .rank-2 { border-color: #C0C0C0; }
        .rank-3 { border-color: #CD7F32; }

        .left {
            font-size: 1rem;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .rank-1 .left { color: #F5C542; font-weight: bold; }
        .rank-2 .left, .rank-3 .left { font-weight: bold; }

        .right {
            font-size: 0.9rem;
            color: #9AA5B8;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .rank-1 .right .rating-num {
            color: #56CCF2;
            font-weight: bold;
        }
        .rating-num {
            color: #FFFFFF;
            font-weight: 600;
        }

        .badge {
            font-size: 0.72rem;
            font-weight: bold;
            padding: 2px 6px;
            border-radius: 4px;
            letter-spacing: 0.3px;
        }
        .badge-up {
            background-color: rgba(46, 204, 113, 0.18);
            color: #2ECC71;
            border: 1px solid rgba(46, 204, 113, 0.45);
        }
        .badge-down {
            background-color: rgba(231, 76, 60, 0.18);
            color: #E74C3C;
            border: 1px solid rgba(231, 76, 60, 0.45);
        }
        .badge-new {
            background-color: rgba(86, 204, 242, 0.18);
            color: #56CCF2;
            border: 1px solid rgba(86, 204, 242, 0.45);
        }
        .delta-pos { color: #2ECC71; font-weight: bold; font-size: 0.82rem; }
        .delta-neg { color: #E74C3C; font-weight: bold; font-size: 0.82rem; }

        .moving-up {
            z-index: 10;
            box-shadow: 0 6px 20px rgba(46, 204, 113, 0.35);
        }
        .moving-down {
            z-index: 5;
            box-shadow: 0 4px 14px rgba(231, 76, 60, 0.25);
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🏆 OFFICIAL LADDER LEADERBOARD 🏆</h1>
        <p>Updated: {{ timestamp }} &nbsp;•&nbsp; {{ players|length }} Duelists</p>
    </div>

    <div class="container" id="leaderboard">
        {% for p in players %}
            {% set rank = loop.index %}
            {% set status = "Placement" if p.matches < 20 else "Standard" %}
            <div class="card {% if rank <= 3 %}rank-{{ rank }}{% endif %}"
                 data-name="{{ p.name }}"
                 data-rank="{{ rank }}"
                 data-rating="{{ p.rating }}">
                <div class="left">
                    <span>{% if rank == 1 %}👑 #1{% else %}#{{ rank }}{% endif %} &nbsp; {{ p.name }}</span>
                    <span class="rank-badge-slot"></span>
                </div>
                <div class="right">
                    <span class="rating-num">{{ p.rating }}</span>
                    <span class="rating-delta-slot"></span>
                    <span>({{ p.matches }} sets • {{ status }})</span>
                </div>
            </div>
        {% endfor %}
    </div>

    <script>
        (function () {
            const STORAGE_KEY = "ladder_prev_snapshot_v1";
            const cards = Array.from(document.querySelectorAll(".card"));
            if (!cards.length) return;

            let prevSnapshot = null;
            try {
                prevSnapshot = JSON.parse(localStorage.getItem(STORAGE_KEY));
            } catch (e) {
                prevSnapshot = null;
            }

            const currentSnapshot = {};
            cards.forEach((card) => {
                const name = card.dataset.name;
                currentSnapshot[name] = {
                    rank: parseInt(card.dataset.rank, 10),
                    rating: parseInt(card.dataset.rating, 10)
                };
            });

            function animateCounter(el, startVal, endVal, duration) {
                if (startVal === endVal) return;
                const startTime = performance.now();
                function tick(now) {
                    const progress = Math.min((now - startTime) / duration, 1);
                    const eased = 1 - Math.pow(1 - progress, 3);
                    const current = Math.round(startVal + (endVal - startVal) * eased);
                    el.textContent = current;
                    if (progress < 1) {
                        requestAnimationFrame(tick);
                    } else {
                        el.textContent = endVal;
                    }
                }
                requestAnimationFrame(tick);
            }

            if (prevSnapshot && Object.keys(prevSnapshot).length > 0) {
                const firstTop = cards[0].getBoundingClientRect().top;
                const rowStep = cards.length > 1
                    ? cards[1].getBoundingClientRect().top - firstTop
                    : cards[0].offsetHeight + 10;

                const movingCards = [];

                cards.forEach((card) => {
                    const name = card.dataset.name;
                    const newRank = parseInt(card.dataset.rank, 10);
                    const newRating = parseInt(card.dataset.rating, 10);
                    const rankBadgeSlot = card.querySelector(".rank-badge-slot");
                    const ratingDeltaSlot = card.querySelector(".rating-delta-slot");
                    const ratingNumEl = card.querySelector(".rating-num");

                    const prev = prevSnapshot[name];

                    if (!prev) {
                        rankBadgeSlot.innerHTML = `<span class="badge badge-new">NEW</span>`;
                        card.style.opacity = "0";
                        card.style.transform = "translateY(16px)";
                        movingCards.push({ card, isNew: true });
                        return;
                    }

                    const rankDiff = prev.rank - newRank;
                    const ratingDiff = newRating - prev.rating;

                    if (rankDiff > 0) {
                        rankBadgeSlot.innerHTML = `<span class="badge badge-up">▲ +${rankDiff}</span>`;
                        card.classList.add("moving-up");
                    } else if (rankDiff < 0) {
                        rankBadgeSlot.innerHTML = `<span class="badge badge-down">▼ ${rankDiff}</span>`;
                        card.classList.add("moving-down");
                    }

                    if (ratingDiff > 0) {
                        ratingDeltaSlot.innerHTML = `<span class="delta-pos">(+${ratingDiff})</span>`;
                        animateCounter(ratingNumEl, prev.rating, newRating, 1100);
                    } else if (ratingDiff < 0) {
                        ratingDeltaSlot.innerHTML = `<span class="delta-neg">(${ratingDiff})</span>`;
                        animateCounter(ratingNumEl, prev.rating, newRating, 1100);
                    }

                    if (rankDiff !== 0) {
                        const deltaY = (prev.rank - newRank) * rowStep;
                        card.style.transform = `translateY(${deltaY}px)`;
                        movingCards.push({ card, isNew: false });
                    }
                });

                document.body.offsetHeight;

                requestAnimationFrame(() => {
                    movingCards.forEach(({ card, isNew }) => {
                        card.style.transition = "transform 1.1s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.8s ease";
                        card.style.transform = "translateY(0)";
                        if (isNew) card.style.opacity = "1";
                    });

                    setTimeout(() => {
                        movingCards.forEach(({ card }) => {
                            card.classList.remove("moving-up", "moving-down");
                        });
                    }, 1300);
                });
            }

            try {
                localStorage.setItem(STORAGE_KEY, JSON.stringify(currentSnapshot));
            } catch (e) {}
        })();
    </script>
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
    normalized = []
    for key, p in players.items():
        normalized.append({
            "name": p.get("name", key),
            "rating": p.get("rating", 1000),
            "matches": p.get("matches", 0),
        })

    sorted_players = sorted(
        normalized,
        key=lambda p: (-p["rating"], -p["matches"], p["name"].lower()),
    )
    timestamp = datetime.now().strftime("%b %d, %Y  |  %I:%M %p")
    return render_template_string(
        HTML_TEMPLATE, players=sorted_players, timestamp=timestamp
    )


if __name__ == "__main__":
    app.run(debug=True)
