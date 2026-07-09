DailyMed Healthcare Data Cleaning Pipeline
 How do I run the script?
Run the script from the terminal by providing the input CSV file path, target output CSV path, and destination validation JSON report path as positional command-line arguments:

```bash
python prepare_dailymed_csv.py dailymed_sample_messy.csv dailymed_cleaned.csv validation_report.json

2. What cleaning steps did I apply?

* I removed blank rows and identical rows that were duplicated.

* I standardized text fields by removing extra spaces from the beginning and end and replacing multiple tabs, newlines or spaces with a single space. I did not convert text to lowercase to preserve drug names and dosages.

* I used expressions to extract identifiers from the end of URLs for certain fields like umis and section IDs.

* I broke down fields with values into individual parts removed any extra spaces or empty parts and rejoined them with a pipe symbol.

* I checked each record for required fields and assigned flags or logs if any were missing.

3. What data quality issues did I find?

* There were lines with spaces inside the raw input file.

* Some rows were duplicated.

* Some URLs were. Did not have the right syntax, which resulted in missing information.

* Some clinical descriptions were missing or too short to be meaningful.

4. What assumptions did I make?

* I assumed that clinical descriptions that are short less than 10 characters do not provide useful medical information and flagged them as short_text.

* I assumed that URLs follow a structure where the key identification token is at the end of the URL after a forward slash.

* I assumed that the case of brand names as well as dosage units like mg or mL is important and should be preserved.

5. What would I improve if this became a production pipeline?

* I would add schema verification using tools like models or Great Expectations.

* I would improve the way large files are handled either by streaming them in chunks or by using a tool like Apache Spark to reduce the need, for a lot of RAM.

* I would add automated validation of extracted CUIs using the NIH UMLS Metathesaurus API.

* I would add logging and thorough unit testing to ensure the pipeline works correctly.
