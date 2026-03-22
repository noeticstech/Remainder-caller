import requests
import json
from datetime import datetime, time
from zoneinfo import ZoneInfo
import ctypes

USERNAME = "Noeticstech"
LEETCODE_URL = "https://leetcode.com/graphql"
REMINDER_TIME = time(21, 0)  # 9:00 PM


def get_india_now():
    return datetime.now(ZoneInfo("Asia/Kolkata"))


def show_alert(message: str, title: str = "LeetCode Reminder"):
    ctypes.windll.user32.MessageBoxW(0, message, title, 0x40)


def fetch_submission_calendar(username: str, year: int) -> dict:
    query = """
    query userProfileCalendar($username: String!, $year: Int) {
      matchedUser(username: $username) {
        userCalendar(year: $year) {
          submissionCalendar
        }
      }
    }
    """

    variables = {
        "username": username,
        "year": year
    }

    payload = {
        "query": query,
        "variables": variables
    }

    headers = {
        "Content-Type": "application/json",
        "Referer": f"https://leetcode.com/u/{username}/"
    }

    response = requests.post(LEETCODE_URL, json=payload, headers=headers, timeout=20)
    response.raise_for_status()

    data = response.json()
    calendar_str = data["data"]["matchedUser"]["userCalendar"]["submissionCalendar"]
    return json.loads(calendar_str)


def find_today_count(calendar: dict) -> int:
    india_now = get_india_now()
    today_str = india_now.strftime("%Y-%m-%d")

    for unix_ts_str, count in calendar.items():
        unix_ts = int(unix_ts_str)
        day_in_india = datetime.fromtimestamp(unix_ts, ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")

        if day_in_india == today_str:
            return count

    return 0


def main():
    india_now = get_india_now()
    current_year = india_now.year

    calendar = fetch_submission_calendar(USERNAME, current_year)
    today_count = find_today_count(calendar)

    print("India time now:", india_now.strftime("%Y-%m-%d %H:%M:%S"))
    print("Today's LeetCode submission count:", today_count)

    if today_count > 0:
        print("DONE - You already submitted today.")
        print("No reminder needed.")
    else:
        if india_now.time() < REMINDER_TIME:
            print("MISS - No submission found today.")
            print("ALERT NEEDED - It is before 9 PM.")
            show_alert("You have 0 LeetCode submissions today. Solve one problem right now.")
        else:
            print("MISS - No submission found today.")
            print("TOO LATE - 9 PM has already passed.")


if __name__ == "__main__":
    main()