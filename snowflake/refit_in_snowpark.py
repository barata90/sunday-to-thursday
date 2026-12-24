"""Refit Sunday's model inside Snowflake, next to the data, with Snowpark.

The features and the fit are the same functions that the pipeline uses (week/sunday.py). Only the place changes. Deploy it once:

    python snowflake/refit_in_snowpark.py        # needs the SNOWFLAKE_* variables from snowflake/README.md
    CALL WEEK.MART.REFIT_SUNDAY('2011-09-04');   -- from then on, in SQL
"""

import os

import pandas as pd
from snowflake.snowpark import Session

from week.sunday import equation, fit, known, prepare


def refit(session: Session, sunday: str) -> str:
    """Learn from every Sunday whose 90 days were over on the given one, and store the eight numbers of the model."""
    features = session.table("MART.SUNDAY_FEATURES").to_pandas().sort_values(["SUNDAY", "CUSTOMER_ID"]).reset_index(drop=True)
    daily = session.sql("SELECT DAY, SUM(NET_SALES) AS SALES FROM CLEAN.CUSTOMER_DAYS GROUP BY DAY ORDER BY DAY").to_pandas()
    features.columns = [c.lower() for c in features.columns]
    sales = pd.Series(daily["SALES"].to_numpy(float), index=pd.to_datetime(daily["DAY"]))
    train, _ = known(prepare(features, sales), pd.Timestamp(sunday))
    weights = equation(fit(train))
    weights.columns = [c.upper() for c in weights.columns]
    session.create_dataframe(weights).write.mode("overwrite").save_as_table("MART.SUNDAY_MODEL")
    return f"Learned from {len(train):,} customer weeks before {sunday}."


def deploy() -> None:
    session = Session.builder.configs(
        {
            "account": os.environ["SNOWFLAKE_ACCOUNT"],
            "user": os.environ["SNOWFLAKE_USER"],
            "private_key_file": os.environ["SNOWFLAKE_PRIVATE_KEY_FILE"],
            "role": "WEEK_BUILDER",
            "warehouse": "WEEK_XS",
            "database": "WEEK",
            "schema": "MART",
        }
    ).create()
    session.sql("CREATE STAGE IF NOT EXISTS RAW.CODE").collect()
    session.sproc.register(
        refit,
        name="MART.REFIT_SUNDAY",
        is_permanent=True,
        replace=True,
        stage_location="@RAW.CODE",
        packages=["snowflake-snowpark-python", "pandas", "scikit-learn", "lightgbm"],
        imports=["week"],
    )
    print(session.call("MART.REFIT_SUNDAY", "2011-09-04"))


if __name__ == "__main__":
    deploy()
