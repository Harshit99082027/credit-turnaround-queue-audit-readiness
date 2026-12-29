# Credit Turnaround, Queue Prioritisation and Audit Readiness

Simulated portfolio project. All 5,000 applications are simulated.

## Method
Simulated arrivals over 20 working days (250/day) against 215 decisions/day. Compared FIFO processing (incompleteness discovered at decision, adding rework) with a documentation gate at intake plus a priority queue sequenced by ageing, value and risk band. Audit-ready means mandatory documents complete and reviewer sign-off present.

## Key results
- 5-day turnaround breach fell from 13.92% under FIFO to 5.26% with the gate and priority queue (62.2% fewer breaches, same capacity).
- 22.76% of files were documentation-incomplete, taking 6 days median versus 2 for complete files and adding 3,949 rework days.
- Only 73.58% of files were audit-ready; Rs 1,017.6 crore sat in incomplete files.

## Run
`python3 analysis.py` (writes `outputs/p3_summary.json`, `p3_queue_comparison.csv`)
