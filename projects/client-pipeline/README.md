# Client Pipeline CRM

Open index.html in a current browser. It requires no install, internet connection or account. For dependable browser-local persistence, serve from localhost rather than relying on file-URL storage behavior. The data and organization aliases are fictional; no messages, appointments, proposals or payments are sent.

1. Review the starting pipeline: 15 leads, 10 open, 3 overdue, $7,150 open estimated value, and 60% decided-lead win rate (3 won out of 5 decided). June 17, 2026 is the demo's fixed reporting date.
2. Search Northstar. L-101 appears overdue. Choose Qualified, set the next action due June 24, and save. It remains active but drops out of the next-action queue.
3. Filter stage to Proposal. The sample has two proposals. Search Aster, mark it Won, and save. Clear the stage and search filters to include its closed outcome in the rate.
4. Add a fake intake request with a due date of June 17. It appears as an inquiry and enters the next-action queue. Reset sample returns the original records; browser-local changes never sync elsewhere.

Decided-lead win rate = Won divided by Won plus Lost; unresolved leads are excluded. The open pipeline estimate is the sum of quoted one-time amounts for open leads without probability weighting. It is not earned, invoiced, or collected revenue. Overdue means the due date precedes June 17; due-today items appear as next actions without being overdue.

Validation performed: exact embedded JavaScript model assertions and a controlled DOM harness covering baseline rendering, compound filters, status updates, closing, add, persistence, and reset. Visual and real-browser testing are separate checks.

