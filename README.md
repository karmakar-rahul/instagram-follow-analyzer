# Instagram Follow Analyzer

A Python-based application for analyzing Instagram relationship data using the official Instagram data export. The project provides both a Command Line Interface (CLI) and an interactive Streamlit dashboard for comparing followers and following lists, generating reports, and optionally verifying the current status of public Instagram accounts.

**Live Application:**
https://instagram-follow-analyzer.streamlit.app/


---

## Overview

Instagram Follow Analyzer processes the JSON files obtained from Instagram's **Download Your Information** feature to generate insights into account relationships.

The application performs all core analysis locally without requiring Instagram credentials. An optional status verification module can query public Instagram profile pages to determine whether an account is currently active, unavailable, or has an unknown status.

This project is currently under active development, and additional analytical features will be introduced in future releases.

---

## Features

### Relationship Analysis

* Identify accounts that do not follow you back
* Identify followers that you do not follow back
* Identify mutual followers
* Calculate follow-back ratio
* Generate relationship statistics

### Report Generation

* CSV exports
* Color-coded Excel workbook
* Summary statistics
* Legend sheet for report interpretation

### Account Status Verification

* Optional live verification of public Instagram profiles
* Status classification:

  * Active
  * Dead / Unavailable
  * Unknown
* Local status caching to minimize repeated requests

### Streamlit Dashboard

* Upload Instagram export ZIP
* Interactive analytics dashboard
* Summary metrics
* Plotly visualizations
* Searchable data tables
* Downloadable Excel report
* Downloadable CSV reports

---

# Screenshots

## Dashboard

![Dashboard](assets/dashboard.png)

## Analytics

![Analytics](assets/charts.png)

## Excel Report

![Excel Report](assets/excel_report.png)

---

# Project Structure

```text
instagram-follow-analyzer/
│
├── assets/
│   ├── dashboard.png
│   ├── charts.png
│   └── excel_report.png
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
│
├── streamlit_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

# Installation

Clone the repository:

```bash
git clone https://github.com/karmakar-rahul/instagram-follow-analyzer.git
```

Move into the project directory:

```bash
cd instagram-follow-analyzer
```

Install the required packages:

```bash
pip install -r requirements.txt
```

---

# Obtaining Instagram Data

1. Open Instagram.
2. Navigate to **Accounts Center**.
3. Select **Your Information and Permissions**.
4. Click **Download Your Information**.
5. Select only:

   * Followers
   * Following
6. Choose **JSON** format.
7. Download and extract the archive.

For CLI usage, place the extracted **connections** folder inside the project's `data/` directory.

For the Streamlit application, simply upload the downloaded ZIP file through the dashboard.

---

# Running the CLI

Basic analysis:

```bash
python src/main.py
```

Run with optional account verification:

```bash
python src/main.py --check-status
```

Limit the number of status checks:

```bash
python src/main.py --check-status --max-checks 100
```

Specify a delay between requests:

```bash
python src/main.py --check-status --max-checks 100 --delay 2
```

---

# Running the Streamlit Application

Launch the dashboard:

```bash
streamlit run streamlit_app.py
```

After launching, the dashboard provides:

* ZIP upload
* Relationship metrics
* Interactive visualizations
* Status verification
* Downloadable reports

---

# Excel Report

The generated workbook contains multiple worksheets:

| Worksheet             | Description                                     |
| --------------------- | ----------------------------------------------- |
| Summary               | Overall account statistics                      |
| Not Following Back    | Accounts you follow that do not follow you back |
| Mutual Followers      | Mutual relationships                            |
| You Don't Follow Back | Followers you do not follow                     |
| Legend                | Color reference used throughout the workbook    |

The workbook uses conditional formatting to visually distinguish account categories and verification status.

---

# Account Status Verification

Status verification is optional because it requires sending HTTP requests to public Instagram profile pages.

Possible classifications include:

| Status             | Description                                        |
| ------------------ | -------------------------------------------------- |
| Active             | Public profile is reachable                        |
| Dead / Unavailable | Profile is unavailable or removed                  |
| Unknown            | Verification could not determine the account state |

Results are cached locally in:

```text
data/status_cache.json
```

Previously verified accounts are loaded from the cache to reduce unnecessary network requests.

---

# Technologies Used

| Category        | Technology              |
| --------------- | ----------------------- |
| Language        | Python                  |
| Dashboard       | Streamlit               |
| Data Processing | Pandas                  |
| Charts          | Plotly                  |
| HTTP Requests   | Requests                |
| Excel Reports   | OpenPyXL                |
| JSON Processing | Python Standard Library |

---

# Privacy

The project follows a privacy-first approach.

* No Instagram login is required.
* Personal data is processed locally.
* No follower data is uploaded to external servers.
* Live account verification is optional.
* Cached verification data remains on the user's machine.

---

# Current Limitations

* Live verification depends on Instagram's publicly accessible profile pages.
* Instagram may rate-limit excessive requests.
* Username changes after exporting data may affect verification accuracy.
* Private or inaccessible profiles may be classified as **Unknown**.

---

# Roadmap

Planned improvements include:

* Historical comparison between multiple exports
* Enhanced account status detection
* Improved analytics dashboard
* User filtering and search improvements
* Dark mode support
* Automated testing
* Docker support
* Continuous Integration (GitHub Actions)

---

# Contributing

Suggestions, bug reports, and feature requests are welcome. Feel free to open an issue or submit a pull request.

---

# License

This project is currently intended for educational and personal use. A formal open-source license will be added in a future release.

---

# Author

**Rahul Karmakar**

Physics Graduate | Python Developer | Data Analytics Enthusiast


