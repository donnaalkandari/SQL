-- Pivot candidate: monthly performance by intake channel.
WITH cohort AS (
    SELECT substr(received_date, 1, 7) AS intake_month,
           channel, COUNT(*) AS inquiries,
           SUM(CASE WHEN status = 'Closed' THEN 1 ELSE 0 END) AS closed,
           SUM(CASE WHEN response_hours <= 4 THEN 1 ELSE 0 END) AS within_4h
      FROM intake
     GROUP BY 1, 2
)
SELECT intake_month, channel, inquiries, closed, within_4h,
       ROUND(100.0 * within_4h / inquiries, 1) AS within_4h_pct
  FROM cohort
 ORDER BY intake_month, channel;

