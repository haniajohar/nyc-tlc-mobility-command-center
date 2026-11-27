NYC TLC Big Data Analytics & Executive Dashboard

An end-to-end big data analytics pipeline and interactive Power BI executive dashboard analyzing millions of New York City Taxi & Limousine Commission (TLC) trip records. Engineered with a 2-tier decoupled architecture, the project uses Python & DuckDB to compress raw Parquet trip logs into an optimized star schema, paired with a bespoke Figma-to-Power BI dark-mode glassmorphic interface.

Architecture Overview

┌─────────────────────┐      ┌──────────────────────────┐      ┌─────────────────────────┐
│  Raw TLC Data       │      │  DuckDB + Python ETL     │      │  Power BI Star Schema   │
│  (.parquet files)   │ ───► │  Out-of-Core Aggregation │ ───► │  Fact & Dimension Tables│
└─────────────────────┘      └──────────────────────────┘      └────────────┬────────────┘
                                                                            │
┌─────────────────────┐      ┌──────────────────────────┐                   │
│  Figma UI System    │      │  Custom JSON Theme &     │                   ▼
│  (1920x1080 Frames) │ ───► │  2x Background Canvases  │ ───► ┌─────────────────────────┐
└─────────────────────┘      └──────────────────────────┘      │  Interactive Dashboard  │
                                                               │  (DAX + Visual Layer)   │
                                                               └─────────────────────────┘


Why This Architecture?

Zero-Memory-Bottleneck ETL: DuckDB queries multi-gigabyte Parquet files directly on disk using vectorized SQL, compressing millions of granular rows into fast, pre-aggregated analytical tables without exhausting local RAM.

Star-Schema Performance: A clean 1-to-many star schema (fact_trips_agg, dim_zones, dim_calendar) guarantees sub-second slicer response times in Power BI.

Bespoke UI/UX Layer: Separating visual layout design in Figma from data modeling in Power BI eliminates visual clutter, reduces visual object overhead on the report canvas, and delivers a cohesive dark-mode product experience.

Repository Structure

nyc-taxi-bigdata-powerbi/
├── data/
│   ├── raw/                  # Local NYC TLC Parquet files (git-ignored)
│   └── processed/            # Compressed star-schema Parquet/CSV outputs for Power BI
├── design/
│   ├── exports/              # 1920x1080 2x PNG backgrounds exported from Figma
│   ├── nyc_taxi_ui.fig       # Source Figma UI design file
│   └── nyc_taxi_dark_theme.json # Power BI custom color & typography theme
├── docs/
│   └── screenshots/          # Final dashboard page captures for portfolio showcase
├── etl/
│   ├── build_star_schema.py  # DuckDB aggregation & transformation pipeline
│   └── requirements.txt      # Python dependencies (duckdb, pandas, pyarrow)
├── powerbi/
│   └── nyc_taxi_analytics.pbix # Main Power BI report & DAX data model
├── .gitignore
└── README.md


Dashboard Pages & Analytical Scope

Executive Overview (01_Executive_Overview)

High-level KPI cards: Total Trips, Gross Revenue, Average Fare, and Credit Card Tip %.

Monthly revenue and trip volume trajectories with Month-over-Month (MoM) variance.

Borough-level revenue distribution and payment method breakdown.

Spatial Demand & Zone Intelligence (02_Spatial_Demand)

Top high-yield pickup and dropoff taxi zones across NYC.

Comparative performance of Airport Hubs (JFK, LaGuardia, Newark) vs. Manhattan Core and Outer Boroughs.

Origin-Destination corridor matrix highlighting peak commuter and tourist flows.

Temporal Patterns & Pricing Dynamics (03_Temporal_Pricing)

Day-of-week × Hour-of-day demand heatmap identifying rush-hour and late-night surges.

Tipping behavior and fare-per-mile efficiency across trip distances and durations.

Getting Started

Prerequisites

Python 3.10+

Power BI Desktop (Latest version)

Raw trip record .parquet files and Taxi Zone Lookup CSV from the NYC TLC Trip Record Data Portal.

1. Run the Data Pipeline

# Clone the repository
git clone https://github.com/<your-username>/nyc-taxi-bigdata-powerbi.git
cd nyc-taxi-bigdata-powerbi

# Install dependencies
pip install -r etl/requirements.txt

# Place raw Parquet files in data/raw/ and execute the DuckDB pipeline
python etl/build_star_schema.py


2. Open the Power BI Report

Open powerbi/nyc_taxi_analytics.pbix in Power BI Desktop.

Update the data source folder parameter to point to your local data/processed/ directory and click Refresh.

Contributors

Data Engineering, Star Schema & DAX Modeling: [Your Name]

UI/UX Architecture, Figma Design System & Power BI Theming: Laraib
