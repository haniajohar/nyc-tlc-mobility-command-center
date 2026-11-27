import duckdb
from pathlib import Path

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PARQUET_GLOB = str(RAW_DIR / "yellow_tripdata_*.parquet").replace("\\", "/")
ZONE_CSV = str(RAW_DIR / "taxi_zone_lookup.csv").replace("\\", "/")

def main() -> None:
    con = duckdb.connect(database=":memory:")

    print("1/3 Building dim_zones.parquet...")
    con.execute(f"""
        COPY (
            SELECT
                CAST(LocationID AS INTEGER) AS location_id,
                COALESCE(Borough, 'Unknown') AS borough,
                COALESCE(Zone, 'Unknown') AS zone,
                COALESCE(service_zone, 'Unknown') AS service_zone,
                CASE
                    WHEN LocationID IN (1, 132, 138) THEN 'Airports (JFK/LGA/EWR)'
                    WHEN Borough = 'Manhattan' AND service_zone = 'Yellow Zone' THEN 'Manhattan Core'
                    WHEN Borough IN ('Unknown', 'N/A') THEN 'Unknown'
                    ELSE 'Outer Boroughs & Upper Manhattan'
                END AS zone_category
            FROM read_csv_auto('{ZONE_CSV}')
        ) TO '{(OUT_DIR / "dim_zones.parquet").as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)

    print("2/3 Aggregating fact_trips_agg.parquet...")
    con.execute(f"""
        COPY (
            SELECT
                CAST(tpep_pickup_datetime AS DATE) AS pickup_date,
                EXTRACT(HOUR FROM tpep_pickup_datetime)::INTEGER AS pickup_hour,
                CAST(PULocationID AS INTEGER) AS pickup_location_id,
                CAST(DOLocationID AS INTEGER) AS dropoff_location_id,
                CAST(payment_type AS INTEGER) AS payment_type,
                CAST(VendorID AS INTEGER) AS vendor_id,
                COUNT(*)::BIGINT AS trip_count,
                ROUND(SUM(fare_amount), 2) AS total_fare,
                ROUND(SUM(tip_amount), 2) AS total_tip,
                ROUND(SUM(total_amount), 2) AS total_amount,
                ROUND(SUM(trip_distance), 2) AS total_distance,
                ROUND(
                    SUM(EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) / 60.0),
                    2
                ) AS total_duration_min
            FROM read_parquet('{PARQUET_GLOB}', union_by_name=true)
            WHERE tpep_pickup_datetime IS NOT NULL
              AND tpep_pickup_datetime >= TIMESTAMP '2025-01-01'
              AND tpep_pickup_datetime <  TIMESTAMP '2025-07-01'
              AND tpep_dropoff_datetime > tpep_pickup_datetime
              AND EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) BETWEEN 60 AND 14400
              AND trip_distance > 0 AND trip_distance < 200
              AND fare_amount > 0 AND fare_amount < 1000
              AND total_amount > 0 AND total_amount < 1500
              AND PULocationID BETWEEN 1 AND 265
              AND DOLocationID BETWEEN 1 AND 265
            GROUP BY 1, 2, 3, 4, 5, 6
        ) TO '{(OUT_DIR / "fact_trips_agg.parquet").as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)

    print("3/3 Building dim_calendar.parquet...")
    con.execute(f"""
        COPY (
            WITH bounds AS (
                SELECT MIN(pickup_date) AS min_d, MAX(pickup_date) AS max_d
                FROM read_parquet('{(OUT_DIR / "fact_trips_agg.parquet").as_posix()}')
            ),
            dates AS (
                SELECT UNNEST(generate_series(min_d, max_d, INTERVAL 1 DAY))::DATE AS date
                FROM bounds
            )
            SELECT
                date,
                EXTRACT(YEAR FROM date)::INTEGER AS year,
                EXTRACT(MONTH FROM date)::INTEGER AS month,
                STRFTIME(date, '%b') AS month_name,
                STRFTIME(date, '%Y-%m') AS year_month,
                EXTRACT(ISODOW FROM date)::INTEGER AS day_of_week,
                STRFTIME(date, '%a') AS day_name,
                CASE WHEN EXTRACT(ISODOW FROM date) IN (6, 7) THEN TRUE ELSE FALSE END AS is_weekend
            FROM dates
        ) TO '{(OUT_DIR / "dim_calendar.parquet").as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)

    stats = con.execute(f"""
        SELECT
            COUNT(*) AS agg_rows,
            SUM(trip_count) AS total_raw_trips,
            MIN(pickup_date) AS start_date,
            MAX(pickup_date) AS end_date
        FROM read_parquet('{(OUT_DIR / "fact_trips_agg.parquet").as_posix()}')
    """).fetchone()

    print(f"Done! Compressed {stats[1]:,} raw trips into {stats[0]:,} aggregated rows ({stats[2]} to {stats[3]}).")

if __name__ == "__main__":
    main()
