"""연습용 가짜 지출 30건을 ledger.db에 넣는 프로그램."""

import random
from datetime import date

from main import DB_PATH, get_connection

# 카테고리마다 (항목 이름, 가장 적은 금액, 가장 많은 금액)
SAMPLES = {
    "식비": [
        ("점심 식사", 8000, 13000),
        ("저녁 식사", 10000, 30000),
        ("커피", 2000, 6500),
        ("편의점 간식", 1500, 7000),
        ("배달 음식", 15000, 32000),
    ],
    "교통": [
        ("버스", 1500, 3000),
        ("지하철", 1500, 3200),
        ("택시", 5000, 20000),
        ("교통카드 충전", 10000, 50000),
    ],
    "생활": [
        ("마트 장보기", 15000, 60000),
        ("생활용품", 3000, 20000),
        ("세탁비", 5000, 15000),
        ("약국", 3000, 15000),
    ],
    "문화": [
        ("영화", 10000, 18000),
        ("도서 구입", 12000, 25000),
        ("전시회", 10000, 20000),
        ("음악 구독", 8000, 11000),
    ],
}


def make_expenses(count=30):
    """(날짜, 항목, 금액, 카테고리) 묶음을 count개 만들어 돌려준다."""
    categories = list(SAMPLES)
    expenses = []
    for i in range(count):
        # 카테고리는 순서대로 돌아가며 고른다. 그래야 골고루 나온다.
        category = categories[i % len(categories)]
        item, low, high = random.choice(SAMPLES[category])
        # 앞의 절반은 10월, 뒤의 절반은 11월.
        if i < count // 2:
            expense_date = date(2026, 10, random.randint(1, 31))
        else:
            expense_date = date(2026, 11, random.randint(1, 30))
        # 100원 단위 금액
        amount = random.randrange(low, high + 1, 100)
        expenses.append((expense_date.isoformat(), item, amount, category))
    return expenses


def seed(db_path=DB_PATH):
    """DB가 비어 있을 때만 가짜 지출을 넣는다. 아무것도 지우지 않는다."""
    conn = get_connection(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        if count > 0:
            print("이미 데이터가 있습니다")
            return
        expenses = make_expenses()
        # with conn: 30건이 모두 저장되거나, 문제가 생기면 하나도 저장되지 않는다.
        with conn:
            conn.executemany(
                "INSERT INTO expenses (date, item, amount, category) VALUES (?, ?, ?, ?)",
                expenses,
            )
        print(f"가짜 지출 {len(expenses)}건을 저장했어요!")
    finally:
        conn.close()


if __name__ == "__main__":
    seed()
