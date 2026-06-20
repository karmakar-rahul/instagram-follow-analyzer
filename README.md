# Instagram Follow Analyzer

A Python-based tool for analyzing Instagram account relationships using the official Instagram data export. The project provides both a Command Line Interface (CLI) and a Streamlit web application to identify mutual followers, accounts that don't follow you back, and optionally verify whether public accounts are still active.

> **Note:** This project is currently under active development. Features, architecture, and documentation may change in future commits.

---

## Features

* Parse Instagram JSON exports locally
* Compare followers and following lists
* Identify:

  * Mutual followers
  * Accounts not following you back
  * Followers you don't follow back
* Optional live account status verification
* Cached status checking to avoid repeated requests
* Generate:

  * CSV reports
  * Color-coded Excel reports
* Interactive Streamlit dashboard
* Offline-first workflow (status checking is optional)

---

## Project Structure

```text
instagram-follow-analyzer/
│
├── data/
│   ├── connections/
│   └── status_cache.json
│
├── output/
│
├── src/
│   ├── analyzer.py
│   ├── excel_exporter.py
│   ├── exporter.py
│   ├── main.py
│   ├── parser.py
│   ├── status_checker.py
│   └── utils.py
|
│── streamlit_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Requirements

* Python 3.10+
* pip

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Obtaining Instagram Data

1. Open **Instagram → Accounts Center**
2. Navigate to **Your Information and Permissions**
3. Select **Download Your Information**
4. Choose:

   * JSON format
   * Followers and Following only
5. Download and extract the archive.
6. Copy the extracted `connections` folder into the project's `data/` directory.

---

## Running the CLI

Basic analysis:

```bash
python src/main.py
```

Run with optional account status verification:

```bash
python src/main.py --check-status
```

Limit the number of accounts checked:

```bash
python src/main.py --check-status --max-checks 100
```

Specify a delay between requests:

```bash
python src/main.py --check-status --max-checks 100 --delay 2
```

---

## Running the Streamlit Application

Start the dashboard using:

```bash
streamlit run src/streamlit_app.py
```

The dashboard provides:

* ZIP upload support
* Relationship statistics
* Interactive charts
* Optional account status verification
* Downloadable CSV reports
* Downloadable Excel reports

---

## Output

The CLI generates reports inside the `output/` directory.

Current outputs include:

| File                       | Description                                    |
| -------------------------- | ---------------------------------------------- |
| `mutuals.csv`              | Mutual followers                               |
| `not_following_back.csv`   | Accounts you follow that don't follow you back |
| `you_dont_follow_back.csv` | Followers you don't follow back                |
| `stats.json`               | Summary statistics                             |
| `*.xlsx`                   | Color-coded Excel report                       |

---

## Account Status Verification

Status verification is optional because it requires querying Instagram's public profile pages.

Possible classifications:

| Status          | Description                                       |
| --------------- | ------------------------------------------------- |
| Active          | Public profile is reachable                       |
| Dead / Inactive | Profile is unavailable or removed                 |
| Unknown         | Status could not be determined or was not checked |

Results are cached in:

```text
data/status_cache.json
```

Previously checked accounts are not queried again.

---

## Technologies Used

| Category        | Technology             |
| --------------- | ---------------------- |
| Language        | Python                 |
| Dashboard       | Streamlit              |
| Data Processing | Pandas                 |
| Excel Reports   | OpenPyXL               |
| Charts          | Plotly                 |
| HTTP Requests   | Requests               |
| JSON Parsing    | Built-in `json` module |

---

## Current Limitations

* Live status verification depends on Instagram's public endpoints.
* Instagram may rate-limit repeated requests.
* Private or restricted accounts may return an unknown status.
* Username changes after exporting data may affect live verification.

---

## Roadmap

Planned improvements include:

* Improved account status detection
* Better handling of renamed accounts
* Enhanced visual analytics
* Historical comparison between exports
* Desktop application
* Improved UI/UX
* Docker support
* Automated testing

---

## Privacy

This project is designed with privacy in mind.

* No Instagram login is required.
* Your exported data remains on your local machine.
* No data is uploaded to external servers.
* Live status verification is optional.

---

## License

This project is currently released for educational and personal use.

---

## Author

**Rahul Karmakar**

Physics Graduate ( Assam University ) | Big Data Analytics Enthusiast
