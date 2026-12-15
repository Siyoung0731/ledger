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
        "SELECT id, date, item, amount, category FROM expenses ORDER BY date, id"
    ).fetchall()


def list_expenses_between(conn, start_month, end_month):
    """start_month부터 end_month까지(양쪽 달 포함)의 지출을 날짜순으로 돌려준다."""
    # substr(date, 1, 7)은 '2026-12-15'에서 앞 7글자 '2026-12'만 잘라 낸다.
    # BETWEEN은 시작 값과 끝 값을 모두 포함한다.
    return conn.execute(
        "SELECT id, date, item, amount, category FROM expenses "
        "WHERE substr(date, 1, 7) BETWEEN ? AND ? ORDER BY date, id",
        (start_month, end_month),
    ).fetchall()


def find_expense(conn, expense_id):
    """번호(id)가 일치하는 지출 한 건을 돌려준다. 없으면 None."""
    return conn.execute(
        "SELECT id, date, item, amount, category FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()


def update_expense(conn, expense_id, amount, category):
    """번호(id)가 일치하는 지출의 금액과 카테고리를 바꾼다."""
    with conn:
        conn.execute(
            "UPDATE expenses SET amount = ?, category = ? WHERE id = ?",
            (amount, category, expense_id),
        )


def delete_expense(conn, expense_id):
    """번호(id)가 일치하는 지출 한 건만 지운다."""
    with conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))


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


def ask_month(label):
    """연도와 월을 입력받는다. 그냥 Enter를 치면 이번 달."""
    while True:
        text = input(f"{label} (YYYY-MM, Enter = 이번 달): ").strip()
        if text == "":
            return date.today().strftime("%Y-%m")
        try:
            # 2026-1처럼 입력해도 2026-01로 맞춰야 비교가 정확하다.
            return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("  형식이 올바르지 않아요. 예: 2026-12")


def ask_text(prompt):
    """빈 칸이 아닌 글자를 입력받는다."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("  비워 둘 수 없어요.")


def ask_amount(prompt="금액(원): ", default=None):
    """1 이상의 정수를 입력받는다. 쉼표(4,500)도 허용.

    default가 있으면, 그냥 Enter를 쳤을 때 default를 돌려준다.
    """
    while True:
        text = input(prompt).strip().replace(",", "")
        if text == "" and default is not None:
            return default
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
    for row in rows:
        print(format_expense(row))


def show_expenses_between(conn):
    """메뉴 5: 기간을 입력받아 그 기간의 지출과 합계를 보여 준다."""
    start_month = ask_month("시작 연월")
    end_month = ask_month("끝 연월")
    if start_month > end_month:
        print("시작 연월이 끝 연월보다 늦어요. 다시 확인해 주세요.")
        return
    rows = list_expenses_between(conn, start_month, end_month)
    if not rows:
        print("그 기간에는 기록이 없어요.")
    for row in rows:
        print(format_expense(row))
    # row[3]은 금액. 기록이 없으면 합계는 0이 된다.
    total = sum(row[3] for row in rows)
    print(f"합계: {total:,}원")


def format_expense(row):
    """지출 한 건을 화면에 보여 줄 한 줄 글자로 만든다."""
    expense_id, expense_date, item, amount, category = row
    return f"[{expense_id}] {expense_date} | {item} | {amount:,}원 | {category}"


def ask_expense(conn, prompt):
    """번호를 입력받아 해당 지출을 돌려준다. 없으면 알려 주고 None."""
    while True:
        text = input(prompt).strip()
        try:
            expense_id = int(text)
            break
        except ValueError:
            print("  숫자만 입력해 주세요. 예: 3")
    row = find_expense(conn, expense_id)
    if row is None:
        print("그런 번호가 없습니다")
    return row


def edit_expense(conn):
    """메뉴 3: 번호를 골라 금액과 카테고리를 수정한다."""
    row = ask_expense(conn, "수정할 번호: ")
    if row is None:
        return
    print(format_expense(row))
    expense_id, _, _, old_amount, old_category = row
    amount = ask_amount("새 금액(원, Enter = 그대로): ", default=old_amount)
    # 빈 칸(Enter)이면 `or` 뒤의 원래 카테고리를 그대로 쓴다.
    category = input("새 카테고리 (Enter = 그대로): ").strip() or old_category
    update_expense(conn, expense_id, amount, category)
    print("수정했어요!")


def remove_expense(conn):
    """메뉴 4: 번호를 골라, 한 번 더 확인한 뒤 삭제한다."""
    row = ask_expense(conn, "삭제할 번호: ")
    if row is None:
        return
    print(format_expense(row))
    # y(또는 Y)일 때만 지운다. 그 밖의 입력은 모두 취소.
    if input("정말 삭제할까요? (y/n) ").strip().lower() != "y":
        print("삭제를 취소했어요.")
        return
    delete_expense(conn, row[0])
    print("삭제했어요.")


def main():
    conn = get_connection()
    try:
        while True:
            print("\n=== 가계부 ===")
            print("1. 기록 추가")
            print("2. 전체 보기")
            print("3. 금액·카테고리 수정")
            print("4. 삭제")
            print("5. 기간별 보기")
            print("6. 종료")
            choice = input("번호를 고르세요: ").strip()
            if choice == "1":
                record_expense(conn)
            elif choice == "2":
                show_expenses(conn)
            elif choice == "3":
                edit_expense(conn)
            elif choice == "4":
                remove_expense(conn)
            elif choice == "5":
                show_expenses_between(conn)
            elif choice == "6":
                print("안녕히 가세요!")
                break
            else:
                print("1~6 중에서 골라 주세요.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
