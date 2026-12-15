
# Task 4 - Bug Fix Documentation


| # | Ticket | Side | Cause in Code | Fix | Test That Proves It |
|---|---|---|---|---|---|
| 1 | T1 - Quote validation failed | Client | Incorrect query parameter name was used. | Updated the parameter to `start_hour`. | `buildQuoteUrl` test |
| 2 | T2 - Quote total shows NaN | Client | JavaScript used `total_amount` instead of `total`. | Updated `quoteSummary()` to use `quote.total`. | `quoteSummary` test |
| 3 | T3 - 6 PM peak pricing | Server | Peak pricing condition used `>` instead of `>=`. | Changed condition to `hour >= PEAK_FROM`. | `test_quote_api` |
| 4 | T4 - 9 PM booking rejected | Server | Closing-time validation rejected bookings ending exactly at 22:00. | Changed condition to allow an end time of 22:00. | `test_booking_ending_at_10_pm_is_allowed` |
| 5 | T5 - GST rounding error | Server | GST calculation truncated decimal values. | Added nearest-rupee rounding with .5 rounded up. | `test_cricket_net_gst_rounds_to_68` |
| 6 | T6 - Date shows yesterday | Client | `toISOString()` used UTC instead of Indian Standard Time. | Adjusted the date to IST before formatting. | `todayISO` test |
