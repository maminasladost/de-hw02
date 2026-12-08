CREATE SCHEMA IF NOT EXISTS dma
;

CREATE TABLE IF NOT EXISTS dma.items (
    user_id BIGINT NOT NULL
    , item_id BIGINT PRIMARY KEY
    , microcategory_id BIGINT NOT NULL
    , price NUMERIC(12, 2) NOT NULL
)
;

CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS ods;

CREATE TABLE IF NOT EXISTS stg.items (
    batch_id integer NOT NULL,
    item_id text NOT NULL,
    user_id text,
    microcategory_id text,
    price text,
    PRIMARY KEY (batch_id, item_id)
);

CREATE TABLE IF NOT EXISTS ods.items (
    item_id bigint PRIMARY KEY,
    user_id bigint NOT NULL,
    microcategory_id bigint NOT NULL,
    price numeric(12, 2) NOT NULL
);
