# Planning Permit Scraper

A Python-based web scraper for collecting planning permit data from the Melbourne City Council website. This tool extracts both basic permit information and detailed permit data, saving the results in multiple formats (CSV, Excel, and JSON).

## Features

- Scrapes planning permit data based on a specified date range
- Collects basic permit information including application ID, address, status, and more
- Gathers detailed information for each permit using multi-threaded processing
- Exports data in multiple formats (CSV, Excel, JSON)
- Implements retry logic for reliable web scraping
- Uses Selenium WebDriver for browser automation

## Prerequisites

Before running the scraper, ensure you have the following installed:

- Python 3.7 or higher
- Google Chrome browser
- pip (Python package installer)

## Installation

1. Clone this repository or download the source code.

2. Install the required Python packages:
```bash
pip install selenium pandas openpyxl webdriver-manager
```

## Project Structure

The script will create two main directories for storing the scraped data:
- `permit_exports/`: Contains the basic permit information
- `permit_details/`: Contains the detailed permit information

## Usage

Run the scraper from the command line using the following format:

```bash
python scraper.py --start DD/MM/YYYY --end DD/MM/YYYY
```

Example:
```bash
python scraper.py --start 01/01/2024 --end 31/01/2024
```

### Command Line Arguments

- `--start`: Start date in DD/MM/YYYY format
- `--end`: End date in DD/MM/YYYY format

## Output Files

The scraper generates three types of files for both basic permit data and detailed permit information:

1. CSV files (`.csv`)
2. Excel files (`.xlsx`)
3. JSON files (`.json`)

## Performance Considerations

- The script uses multi-threading for collecting detailed permit information
- Default thread limit is set to 5 concurrent threads
- You can adjust the `max_threads` parameter in the code if needed
- Adding delays between requests helps prevent overloading the server

## Error Handling

The scraper includes several error handling features:
- Retry logic for clicking elements
- Exception handling for network issues
- Graceful cleanup of browser sessions
- Proper thread management

## Limitations

- The scraper is specifically designed for the Melbourne City planning permit website
- Performance depends on internet connection speed and website responsiveness
- Some anti-bot measures might affect the scraper's functionality

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is open-source and available under the MIT License.
