# Campaign Data Reconciliation Tool

A lightweight web application that compares campaign data from two sources and highlights significant discrepancies for further investigation.

## Live Demo

[Open the live application](https://campaign-data-reconciliation-tool.streamlit.app/)

## Purpose

Campaign and attribution data can differ across platforms because of reporting windows, attribution logic, integration issues, or missing tracking signals. This tool provides a simple first-pass comparison before investigating the root cause.

## Key Features

* Compares campaign-level data from two sources
* Calculates the absolute and percentage difference
* Flags discrepancies above a configurable threshold
* Highlights affected rows for faster review
* Provides campaign-level discrepancy visualization
* Supports sample data and CSV file uploads

## How It Works

1. Load the included sample data or upload two CSV exports.
2. Select the acceptable discrepancy threshold.
3. Review the comparison table and flagged rows.
4. Use the results as a starting point for technical investigation.

A flagged discrepancy does not automatically mean that either data source is incorrect. Further investigation may include checking attribution settings, time zones, reporting windows, campaign mapping, and tracking implementation.

## Technologies

* Python
* Streamlit
* pandas
* Altair

## Project Context

I built this project to strengthen my practical understanding of campaign measurement, data reconciliation, and client-facing technical troubleshooting. It reflects the type of structured first-pass analysis a Technical Account Manager can use to identify inconsistencies and guide the next investigation steps.

## Data Privacy

The application uses fictional sample data. No customer, employer, or confidential production data is included.
