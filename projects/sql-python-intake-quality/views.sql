-- Optional SQLite views for operations and audit review.
CREATE VIEW open_queue AS
SELECT request_id, received_date, channel, response_hours
FROM intake WHERE status = 'Open';

CREATE VIEW reject_summary AS
SELECT reason, COUNT(*) AS rejected
FROM rejects GROUP BY reason;

-- Run separately as needed:
-- SELECT * FROM open_queue ORDER BY received_date, request_id;
-- SELECT * FROM reject_summary ORDER BY rejected DESC, reason;

