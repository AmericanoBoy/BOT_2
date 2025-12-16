from dataclasses import dataclass
from datetime import date

import aiosqlite


@dataclass
class Habit:
    id: int
    user_id: int
    name: str
    frequency: str
    created_at: date


class Database:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    async def create_tables(self) -> None:
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS habits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    name TEXT,
                    frequency TEXT,
                    created_at TEXT
                );

                CREATE TABLE IF NOT EXISTS habit_checks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    habit_id INTEGER,
                    check_date TEXT,
                    note TEXT,

                    CONSTRAINT habit_checks_habits_fk
                    FOREIGN KEY (habit_id) REFERENCES habits(id)
                    ON DELETE CASCADE
                );
                """
            )
            await connection.commit()

    async def add_habit(self, user_id: int, name: str, frequency: str) -> int:
        async with aiosqlite.connect(self.db_path) as connection:
            cur = await connection.execute(
                "INSERT INTO habits (user_id, name, frequency, created_at) VALUES (?, ?, ?, date('now'))",
                (user_id, name, frequency),
            )
            await connection.commit()
            # lastrowid хранит ID последней вставленной записи в таблицу -
            # т.е. айдишник последней привычки
            return cur.lastrowid

    async def get_habit(self, user_id: int, habit_id: int) -> Habit:
        async with aiosqlite.connect(self.db_path) as connection:
            # row_factory отвечает за то, каким образом записи
            # внутри базы данных представляются в Python:
            # по умолчанию это кортеж, но aiosqlite.Row
            # заставляет использовать словари
            connection.row_factory = aiosqlite.Row
            cur = await connection.execute("SELECT * FROM habits WHERE id = ? AND user_id = ?", [habit_id, user_id])
            row = await cur.fetchone()
            # ** - распаковка словаря, эквивалент:
            # Habit(id=row["id"], user_id=row["user_id"], ...)
            return Habit(**row) if row else None

    async def update_habit(self, user_id: int, habit_id: int, name: str, frequency: str) -> bool:
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                "UPDATE habits SET name = ?, frequency = ? WHERE id = ? AND user_id = ?",
                (name, frequency, user_id, habit_id),
            )
            await connection.commit()
            return True

    async def list_habits_by_user(self, user_id: int) -> list[Habit]:
        async with aiosqlite.connect(self.db_path) as connection:
            connection.row_factory = aiosqlite.Row
            cur = await connection.execute(
                "SELECT * FROM habits WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
            )
            rows = await cur.fetchall()
            return [Habit(**r) for r in rows]


    async def delete_habit(self, user_id: int, habit_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute("DELETE FROM habits WHERE id = ? AND user_id = ?", [user_id, habit_id])
            await connection.commit()

            # count должен быть равен нулю, если удаление было успешным
            raw_count = await connection.execute("SELECT COUNT(*) FROM habits WHERE id = ?", [habit_id])
            count = await raw_count.fetchone()

            return count == 0

    """
    CREATE TABLE IF NOT EXISTS habit_checks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        habit_id INTEGER,
        check_date TEXT,
        note TEXT

        CONSTRAINT habit_checks_habits_fk
        FOREIGN KEY (habit_id) REFERENCES habits(id)
        ON DELETE CASCADE
    );
    """

    async def check_habit(
        self,
        user_id: int,
        habit_id: int,
        check_date: date | None = None,
        note: str | None = None,
    ) -> bool:
        if (await self.get_habit(user_id, habit_id)) is None:
            # Если привычки с таким айди нет (или нет пользователя).
            # считаем, что "отметить привычку" не получилось
            return False

        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                "INSERT INTO habit_checks (habit_id, check_date, note) VALUES (?, ?, ?)",
                [habit_id, check_date, note]
            )
            await connection.commit()
            return True

    async def uncheck_habit(
            self,
            user_id: int,
            habit_id: int,
            check_date: date | None = None,
    ) -> bool:
        if (await self.get_habit(user_id, habit_id)) is None:
            return False

        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                "DELETE FROM habit_checks WHERE user_id = ? and habit_id=? and check_date =?",
                [user_id, habit_id, check_date]
            )
            await connection.commit()
            return True


DB_PATH = "habits.db"
db = Database(DB_PATH)
