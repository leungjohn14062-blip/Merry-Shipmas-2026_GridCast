# Hourly CSV guide

Start with [example.csv](data/example.csv). It holds two weeks of Peacock history plus one day to predict. Use only non-sensitive data. The app processes uploads on the server.

| Header | Meaning |
|---|---|
| ds | ISO 8601, one row per hour in ascending order. Use consistent offsets. Offset-aware timestamps are converted to UTC. |
| y | Numeric meter value. Leave the final 1–168 rows blank. Earlier blanks are missing observations. The last measured row sets the cutoff. |
| w_* | Optional numeric weather variables. Include values in history and every future row. Use weather forecasts available at the cutoff. |
| is_holiday | Optional 0 or 1 throughout. |
| actual | Optional future measurements for evaluation only. Leave unknown values blank. |
| available_at | Optional timestamp for each row's inputs. Every timestamp must precede the forecast start or the file is rejected. |
| filled | Optional interpolation flag, ignored by the model. |

Provide 168 or more history hours. The most recent 1,344 are used, with at least 24 measured values. Six consecutive readings at or below 5% of the median absolute level trigger a meter warning. Limit files to 5 MB, 50,000 rows and 32 columns.

The download includes timestamps, P10, P50, P90 and any supplied actuals. The central 80% interval is a model estimate. Coverage can vary. Scores use only available measurements. For unknown future values leave actual empty. No forecasts are fed back as measurements.
