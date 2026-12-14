"""SQLite로 지출을 저장하는 간단한 가계부 프로그램."""

import sqlite3
from datetime import date, datetime

DB_PATH = "ledger.db"

# IF NOT EXISTS: 테이블이 없을 때만 새로 만든다.
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS expenses (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    date      TEXT    NOT NULL,
    item      TEXT    NOT NULL,
    amount    INTEGER NOT NULL CHECK (amount > 0),
    category  TEXT    NOT NULL
)
"""


def get_connection(db_path=DB_PATH):
    """DB에 연결하고, expenses 테이블이 없으면 만든다."""
    conn = sqlite3.connect(db_path)
    conn.execute(CREATE_TABLE_SQL)
    conn.commit()
    return conn


def add_expense(conn, expense_date, item, amount, category):
    """지출 한 건을 저장한다. 값은 반드시 ? 자리 표시자로 넣는다."""
    with conn:
        conn.execute(
            "INSERT INTO expenses (date, item, amount, category) VALUES (?, ?, ?, ?)",
            (expense_date, item, amount, category),
        )


def list_expenses(conn):
    """모든 지출을 날짜순으로 돌려준다."""
    return conn.execute(
        "SELECT date, item, amount, category FROM expenses ORDER BY date, id"
    ).fetchall()


# ---------- 아래는 화면 입출력 부분 ----------


def ask_date():
    """날짜를 입력받는다. 그냥 Enter를 치면 오늘 날짜."""
    while True:
        text = input("날짜 (YYYY-MM-DD, Enter = 오늘): ").strip()
        if text == "":
            return date.today().isoformat()
        try:
            # 2026-1-5처럼 입력해도 2026-01-05로 맞춰야 날짜순 정렬이 정확하다.
            return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("  날짜 형식이 올바르지 않아요. 예: 2026-12-14")


def ask_text(prompt):
    """빈 칸이 아닌 글자를 입력받는다."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("  비워 둘 수 없어요.")


def ask_amount():
    """1 이상의 정수를 입력받는다. 쉼표(4,500)도 허용."""
    while True:
        text = input("금액(원): ").strip().replace(",", "")
        try:
            amount = int(text)
        except ValueError:
            print("  숫자만 입력해 주세요. 예: 4500")
            continue
        if amount > 0:
            return amount
        print("  0보다 큰 숫자를 입력해 주세요.")


def record_expense(conn):
    """메뉴 1: 날짜, 항목, 금액, 카테고리를 차례로 입력받아 저장한다."""
    expense_date = ask_date()
    item = ask_text("항목: ")
    amount = ask_amount()
    category = ask_text("카테고리 (예: 식비, 교통, 생활): ")
    add_expense(conn, expense_date, item, amount, category)
    print("저장했어요!")


def show_expenses(conn):
    """메뉴 2: 전체 지출을 날짜순으로 보여 준다."""
    rows = list_expenses(conn)
    if not rows:
        print("아직 기록이 없어요.")
        return
    for expense_date, item, amount, category in rows:
        print(f"{expense_date} | {item} | {amount:,}원 | {category}")


def main():
    conn = get_connection()
    try:
        while True:
            print("\n=== 가계부 ===")
            print("1. 지출 기록")
            print("2. 전체 보기")
            print("3. 종료")
            choice = input("번호를 고르세요: ").strip()
            if choice == "1":
                record_expense(conn)
            elif choice == "2":
                show_expenses(conn)
            elif choice == "3":
                print("안녕히 가세요!")
                break
            else:
                print("1~3 중에서 골라 주세요.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
