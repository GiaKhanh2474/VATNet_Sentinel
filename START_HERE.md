# VATNet Sentinel 3.0.0

Guided review for investigators and supervisors. Use the English installation and user guide in `docs/` for the full procedure. The ZIP includes the application, the guided demo, Metro 2026, the original Classic lab, templates, tests and source code.

## Start on one trusted computer

1. Extract the whole archive. Keep the folders together and leave `data/city/invoices.csv.xz` compressed.
2. Install 64-bit Python 3.10 or later with SQLite and LZMA support. The app uses the standard library. No pip install, database setup, API key or cloud account is required.
3. From the folder containing `app.py`, double-click `Start_Windows.bat` or run `py -3 -B app.py` on Windows. On macOS or Linux run `python3 -B app.py`.
4. Keep the terminal open. Visit the printed local address, normally http://127.0.0.1:8765/ . Append `--port 0` if the port is busy. Plan for at least 2 GB of free temporary storage for Metro and 4 GB or more for large imports.
5. Choose **Try guided demo**. Start with the first example, LOT-104. All four invoices add up, yet the same lot returns to its first seller. The receipt for the final transfer is missing.

## Give a three-minute demonstration

- Open **Guided review**, inspect the source invoices in date order and select **See network**. The arrows show who billed whom. Return to **Guided review** and compare the possible pattern with a return or buyback.
- Use the three checks to identify a missing receipt. Choose **Prepare document request** to edit a local draft. Copy it before closing. The app sends nothing.
- Choose **Ask the agent** and try “What else could explain this?” or “What documents are missing?”. Then open **Supervisor brief** to see the outstanding question and supporting references.
- Select **Record a decision**. Request more evidence to leave the question open. For an exercise, choose **Close review**, acknowledge the limits and save an English rationale explaining what remains unresolved. **Download review ZIP** preserves the selected signal, checks, decision history and records. Verify it with `py -3 -B tools/check_packet.py "path/to/review.zip"`.
- In **Browse signals**, search **INV-1006** for a repeat bill with zero acknowledged units. Compare **INV-1007** against its contract price or search **FLINT** for three intermediary routes. The demo contains 24 fictional firms and 52 invoices. Eight signals occur across seven checks. One invoice may appear under several checks.

## Work at scale or bring another file

- **Analyze Metro 2026** loads the included 20,000-company, 3-million-invoice benchmark for arithmetic and network review. Check G079 and INV-2925930. The separate **Classic lab** preserves the two original small exercises.
- **Import my CSV** accepts a de-identified invoice file and optional registry. On your computer there is no limit on file size, rows or companies. Keep free disk space of about three times the file size. The online copy accepts files up to 4 MB only. For a small test, import both files in `data/walkthrough/`. Check all 15 fields, YYYY-MM-DD and CNY. Use **Check headers** and **Validate and analyze**.
- The two separate Product_02 scenario archives support all seven checks. Extract one dataset at a time. Select `invoices.csv` and `companies.csv` from the same folder. Use `R77986916` for City or `R97639181` for National. The guide lists control totals on page 5 and field definitions on page 7.
- A dash in the coverage table means the check lacks usable inputs. Thresholds are demonstration settings. Signals cannot establish movement of goods, payment, intent or wrongdoing. No automated referral, external reporting or legal finding is available.

## End the session

Export closed reviews before changing files or dates, or stopping the service. **Clear workspace** removes the local analysis. Press Ctrl+C in the terminal to stop the server. The session can expire after 30 idle minutes. Protect downloaded files separately.

For implementation details and repeatable verification, read `docs/TECHNICAL_NOTES.md`. Use only synthetic or authorized, de-identified company data. This is a single-user competition prototype. Keep the service off shared and public networks.
