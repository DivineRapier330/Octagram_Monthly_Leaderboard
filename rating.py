import math

def bo3(p1, p2, p1won, p2won, scale = 800, no_show = None, penalty = -50, compensation = 10):
    # check if someone disconnected

    if no_show == "p1":
        p1change = penalty
        p2change = compensation

    elif no_show == "p2":
        p2change = penalty
        p1change = compensation

    else:
        # point limit for each win
        max_a = 62 if p1["matches"] < 20 else 42
        max_b = 62 if p2["matches"] < 20 else 42

        # prediction
        predict_a = 1 / (1 + 10 ** ((p2["rating"] - p1["rating"]) / scale))
        predict_b = 1 - predict_a

        # points distribution
        if p1won > p2won:
            p1change = max(1, math.floor(max_a * (1.0 - predict_a)))
            p2change = math.floor(max_b * (0.0 - predict_b))
        else:
            p1change = math.floor(max_a * (0.0 - predict_a))
            p2change = max(1, math.floor(max_b * (1.0 - predict_b)))

        p1["matches"] += 1
        p2["matches"] += 1

    # update rating
    p1["rating"] += p1change
    p2["rating"] += p2change

    return p1, p2, p1change, p2change

