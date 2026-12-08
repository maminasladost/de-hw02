from os import environ

import pandas as pd
import psycopg


def connect():
    return psycopg.connect(
        host=environ["POSTGRES_HOST"],
        port=environ["POSTGRES_PORT"],
        dbname=environ["POSTGRES_DB"],
        user=environ["POSTGRES_USER"],
        password=environ["POSTGRES_PASSWORD"],
    )


def load_batch(batch_id):
    first, last = {1: (10001, 10025), 2: (10026, 10050)}[batch_id]
    items = pd.read_csv("/opt/airflow/data/items.csv", dtype=str)
    batch = items.loc[items["item_id"].astype(int).between(first, last)].copy()

    if batch.empty:
        raise ValueError(f"Пакет {batch_id} пуст")

    batch["batch_id"] = batch_id
    columns = ["batch_id", "item_id", "user_id", "microcategory_id", "price"]

    with connect() as db, db.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO stg.items (batch_id, item_id, user_id, microcategory_id, price)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (batch_id, item_id) DO NOTHING
            """,
            batch[columns].itertuples(index=False, name=None),
        )


def merge_batch(batch_id):
    with connect() as db:
        db.execute(
            """
            INSERT INTO ods.items AS o (item_id, user_id, microcategory_id, price)
            SELECT item_id::bigint, user_id::bigint, microcategory_id::bigint, price::numeric(12, 2)
            FROM stg.items
            WHERE batch_id = %s
            ON CONFLICT (item_id) DO UPDATE
            SET user_id = excluded.user_id,
                microcategory_id = excluded.microcategory_id,
                price = excluded.price
            WHERE (o.user_id, o.microcategory_id, o.price)
                IS DISTINCT FROM (excluded.user_id, excluded.microcategory_id, excluded.price)
            """,
            (batch_id,),
        )


def check_items():
    with connect() as db:
        missing = db.execute(
            """
            SELECT item_id::bigint FROM stg.items
            EXCEPT
            SELECT item_id FROM ods.items
            LIMIT 1
            """
        ).fetchone()

        invalid = db.execute(
            """
            SELECT item_id, user_id, microcategory_id, price
            FROM ods.items
            WHERE user_id <= 0
               OR item_id <= 0
               OR microcategory_id <= 0
               OR price < 0
               OR price >= 1000000000
            LIMIT 1
            """
        ).fetchone()

    if missing:
        raise ValueError(f"В ods.items отсутствует item_id={missing[0]}")

    if invalid:
        item_id, user_id, microcategory_id, price = invalid
        raise ValueError(
            f"Некорректные данные: item_id={item_id}, user_id={user_id}, "
            f"microcategory_id={microcategory_id}, price={price}"
        )
