# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

`ledger`는 uv로 관리하는 파이썬 3.13 프로젝트입니다(`uv init --no-package`로 생성, 패키지가 아닌 스크립트형 프로젝트). 진입점은 `main.py`의 `main()` 함수이며, 데이터는 SQLite 파일 `ledger.db`에 저장합니다.

## 명령어

- 프로그램 실행: `uv run main.py`
- 파이썬 파일 실행: `uv run <파일명>.py`
- 패키지 설치: `uv add <패키지명>`

## 규칙

- 사용자는 코딩 초보자입니다. 설명은 쉬운 한국어로 해 주세요.
- 파이썬 실행은 항상 `uv run`을, 패키지 설치는 항상 `uv add`를 사용합니다. (`python`, `pip`를 직접 쓰지 않습니다.)
- 사용자 입력(`input()` 등)을 받는 프로그램은 직접 실행하지 말고, 사용자가 실행할 명령만 알려 줍니다.
- 데이터는 SQLite(파이썬 표준 `sqlite3` 모듈)로 `ledger.db` 파일에 저장합니다.
- SQL에 값을 넣을 때는 문자열을 이어 붙이거나 f-string을 쓰지 말고, 반드시 `?` 자리 표시자를 사용합니다.
  - 예: `cur.execute("INSERT INTO items (name, amount) VALUES (?, ?)", (name, amount))`
- `UPDATE`와 `DELETE` 문에는 반드시 `WHERE` 조건을 넣습니다.
