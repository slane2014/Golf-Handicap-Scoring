import requests
import json
import csv


# ================== CONFIG ==================

username = input("Enter your username/email: ")
password = input("Enter your password: ")
ghin_number = input("Enter your GHIN number: ")
from_date_played = input("Enter from date played (YYYY-MM-DD): ")
to_date_played = input("Enter to date played (YYYY-MM-DD): ")
ghin_list = [int(ghin_number)]  # list of GHIN numbers you want to report on

API_BASE = "https://api.ghin.com/api/v1"

# ================== API HELPERS ==================

def login(username, password):
    """Log in to GHIN and return golfer_user_token."""
    login_url = f"{API_BASE}/golfer_login.json"
    headers = {"accept": "application/json", "Content-Type": "application/json"}

    data = {
        "user": {
            "email_or_ghin": username,
            "password": password,
            "remember_me": True,
        },
        "token": "123",
    }

    resp = requests.post(login_url, headers=headers, json=data)
    resp.raise_for_status()
    j = resp.json()
    return j["golfer_user"]["golfer_user_token"]


def get_scores(ghin, token, from_date, to_date):
    """
    Get all scores for a given GHIN.
    Assumes the API returns a list under key 'Scores',
    and that each score dict has a 'hole_details' field.
    """
    headers = {"accept": "application/json", "Authorization": f"Bearer {token}"}
    url = (
        f"{API_BASE}/scores/search.json?"
        f"per_page=100&page=1&golfer_id={ghin}"
        f"&from_date_played={from_date}&to_date_played={to_date}"
    )

    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    data = resp.json()

    # Depending on API, key may be 'Scores' or 'scores'
    if "Scores" in data:
        return data["Scores"]
    elif "scores" in data:
        return data["scores"]
    else:
        print("Unexpected scores response keys:", list(data.keys()))
        return []


# ================== PRINTING LOGIC ==================

def print_round_holes(score):
    """
    Given a single score dict, print the 18 hole scores.
    Expects a 'hole_details' field that is either:
      - a list of hole dicts, or
      - a JSON string representing such a list.
    Each hole dict should have 'hole_number' and 'raw_score'.
    """
    hole_details = score.get("hole_details")

    if not hole_details:
        print("  (No hole_details data on this score)")
        return

    # Some GHIN responses send this as a JSON-encoded string
    if isinstance(hole_details, str):
        try:
            hole_details = json.loads(hole_details)
        except json.JSONDecodeError:
            print("  Could not parse hole_details JSON string")
            return

    # Sort by hole number just to be safe
    try:
        hole_details = sorted(hole_details, key=lambda h: h["hole_number"])
    except Exception:
        pass  # if sorting fails, just iterate as-is

    #print("DEBUG KEYS:", score.keys())
    #print("DEBUG SCORE OBJECT:", score)

    # Header for this round

    course_rating = score.get("course_rating") or "Unknown rating"
    slope_rating = score.get("slope_rating") or  "Unknown slope"
    tee_name = score.get("tee_name") or score.get("tee_box_name") or "Unknown tee"
    date_played = score.get("date_played") or score.get("played_at") or "Unknown date"
    course_name = score.get("course_name") or score.get("golf_course_name") or "Unknown course"

    total_score = (
        score.get("adjusted_gross_score")  # GHIN gross total
        or score.get("net_score")          # backup if you ever use net
        or "?"
    )
    
    print("\n======================================")
    print(f"Round on {date_played} at {course_name}")
    print(f"Total Score: {total_score}")
    print("--------------------------------------")
    #print("Hole | Score")
    #print("--------------------------------------")

    row_scores = []
    row_putts = []
    row_drive_accuracy = []
    row_approach_shot_accuracy = []

    for h in hole_details:
        hole_num = h.get("hole_number") or h.get("number") or "?"
        hole_score = h.get("raw_score") or h.get("score") or "?"

        # FAIRWAY ACCURACY
        fw = h.get("fairway_hit")
        #print("fw = ", fw)

        if fw is True:
            hole_drive_accuracy = "Hit"
        elif fw is False:
            hole_drive_accuracy = h.get("drive_accuracy")
            #print("hole_drive_accuracy = ", hole_drive_accuracy)
        else:
            hole_drive_accuracy = "X"     # null

        # APPROACH / GIR
        gir = h.get("gir_flag")
        #print(gir)

        if gir is True:
            hole_approach_shot_accuracy = "GIR"
        else:
            hole_approach_shot_accuracy = h.get("approach_shot_accuracy") or "0"
            #print("hole_approach_shot_accuracy = ", hole_approach_shot_accuracy)

        # PUTTS
        hole_putts = h.get("putts", "0")

        row_scores.append(hole_score)
        row_putts.append(hole_putts)
        row_drive_accuracy.append(hole_drive_accuracy)
        row_approach_shot_accuracy.append(hole_approach_shot_accuracy)

    while len(row_scores) < 18:
        row_scores.append("X")
    while len(row_putts) < 18:
        row_putts.append("X")
    while len(row_drive_accuracy) < 18:
        row_drive_accuracy.append("X")
    while len(row_approach_shot_accuracy) < 18:
        row_approach_shot_accuracy.append("X")

        # Print ONE single combined line:
    print(date_played,",",course_name,",",tee_name,",",total_score,",",course_rating,",",slope_rating,",,,,,,,,,,,",
        ",".join(str(s) for s in row_scores)
        + ",,"
        + ",".join(str(s) for s in row_putts)
        + ",,"
        + ",".join(str(s) for s in row_drive_accuracy)
        + ",,"
        + ",".join(str(s) for s in row_approach_shot_accuracy)
    )

    # Return for CSV
    return (
        date_played,
        course_name,
        tee_name,
        total_score,
        course_rating,
        slope_rating,
        row_scores,
        row_putts,
        row_drive_accuracy,
        row_approach_shot_accuracy,
    )

    #    print(f"{str(hole_num).rjust(4)} | {hole_score}")

    #print("======================================\n")
""" while len(row_scores) < 18:
        row_scores.append("X")   # or "" or 0 — whatever you want
    print(",".join(str(s) for s in row_scores))

    while len(row_scores) < 18:
        row_putts.append("X")   # or "" or 0 — whatever you want
    print(",".join(str(s) for s in row_putts))

    while len(row_scores) < 18:
        row_drive_accuracy.append("X")   # or "" or 0 — whatever you want
    print(",".join(str(s) for s in row_drive_accuracy))

    while len(row_scores) < 18:
        row_approach_shot_accuracy.append("X")   # or "" or 0 — whatever you want
    print(",".join(str(s) for s in row_approach_shot_accuracy)) """

    #print(json.dumps(score, indent=2))

    # Ensure each list has 18 entries


# ================== MAIN ==================

if __name__ == "__main__":
    token = login(username, password)

    # Create CSV
    csv_file = open("ghin_export.csv", "w", newline="")
    writer = csv.writer(csv_file)

    # Loop GHINs
    for ghin in ghin_list:
        print(f"\n=== Scores for GHIN {ghin} ===")
        scores = get_scores(ghin, token, from_date_played, to_date_played)

        for score in scores:
            result = print_round_holes(score)
            if result:
                date_played, course_name, tee_name, total_score, course_rating, slope_rating, row_scores, row_putts, row_drive_accuracy, row_approach_shot_accuracy = result

                # Write CSV row
                writer.writerow(
                    [
                        date_played,
                        course_name,
                        tee_name,
                        total_score,
                        course_rating,
                        slope_rating,
                    ]
                    + [""] * 10                          # your required 10 empty fields
                    + row_scores
                    + [""]                               # separator
                    + row_putts
                    + [""]                               # separator
                    + row_drive_accuracy
                    + [""]                               # separator
                    + row_approach_shot_accuracy
                )

    csv_file.close()
    print("\nCSV export complete: ghin_export.csv")