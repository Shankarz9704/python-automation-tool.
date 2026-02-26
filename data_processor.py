import argparse
import csv
import json
import os
import sys
import logging

# Configure logging to console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def read_json(file_path):
    """
    Reads a JSON file and returns its content.
    Demonstrates exception handling to ensure robustness.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Ensure the output is a list of dictionaries for consistency
            if isinstance(data, dict):
                return [data]
            elif isinstance(data, list):
                return data
            else:
                logging.warning(f"Unexpected JSON structure in {file_path}. Returning raw data.")
                return data
    except FileNotFoundError:
        logging.error(f"Error: The file '{file_path}' does not exist.")
        raise
    except json.JSONDecodeError as e:
        logging.error(f"Error parsing JSON in '{file_path}': {e}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error reading '{file_path}': {e}")
        raise

def read_csv(file_path):
    """
    Reads a CSV file and returns its content as a list of dictionaries.
    """
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return [row for row in reader]
    except FileNotFoundError:
        logging.error(f"Error: The file '{file_path}' does not exist.")
        raise
    except Exception as e:
        logging.error(f"Unexpected error reading '{file_path}': {e}")
        raise

def process_data(data):
    """
    Modular data processing function.
    Reduces manual processing effort by cleaning up the data programmatically.
    Currently, it simply strips whitespace from string values and removes None/empty values.
    """
    logging.info(f"Processing {len(data)} records...")
    processed_data = []
    
    for count, row in enumerate(data, start=1):
        try:
            if isinstance(row, dict):
                # Clean up the dictionary: strip strings, remove empty/null values
                cleaned_row = {
                    k.strip(): (v.strip() if isinstance(v, str) else v)
                    for k, v in row.items() if v is not None and str(v).strip() != ""
                }
                
                # Add a custom flag just as an example of processing data
                cleaned_row['processed'] = True
                
                processed_data.append(cleaned_row)
            else:
                # If data isn't a dict, keep it as is
                processed_data.append(row)
                
        except Exception as e:
            logging.error(f"Error processing row {count}: {e}")
            # Continue processing even if one row fails to ensure robustness
            continue

    logging.info(f"Successfully processed {len(processed_data)} records.")
    return processed_data

def write_json(data, output_path):
    """Writes data to a JSON file."""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        logging.info(f"Data successfully saved to '{output_path}'")
    except Exception as e:
        logging.error(f"Failed to write JSON to '{output_path}': {e}")
        raise

def write_csv(data, output_path):
    """Writes a list of dictionaries to a CSV file."""
    if not data:
        logging.warning("No data to write to CSV.")
        return

    try:
        # Assuming all dictionaries have the same keys; use the first row for headers
        # Collect all unique keys in case some rows have missing keys
        headers = set()
        for row in data:
            if isinstance(row, dict):
                headers.update(row.keys())
        headers = list(headers)

        with open(output_path, mode='w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
        logging.info(f"Data successfully saved to '{output_path}'")
    except Exception as e:
        logging.error(f"Failed to write CSV to '{output_path}': {e}")
        raise

def determine_file_type(file_path):
    """Determines file type based on extension."""
    _, ext = os.path.splitext(file_path)
    return ext.lower()

def main():
    parser = argparse.ArgumentParser(description="Structured Data Processing Automation Script")
    parser.add_argument("input_file", help="Path to the input file (CSV or JSON)")
    parser.add_argument("output_file", help="Path to save the processed file")
    
    args = parser.parse_args()

    input_file = args.input_file
    output_file = args.output_file

    input_ext = determine_file_type(input_file)
    output_ext = determine_file_type(output_file)

    # 1. Read Data
    logging.info(f"Starting automation script. Reading from '{input_file}'...")
    try:
        if input_ext == '.json':
            raw_data = read_json(input_file)
        elif input_ext == '.csv':
            raw_data = read_csv(input_file)
        else:
            logging.error(f"Unsupported input file format: {input_ext}. Please use .json or .csv")
            sys.exit(1)
    except Exception:
        sys.exit(1)

    # 2. Process Data
    processed_data = process_data(raw_data)

    # 3. Write Data
    logging.info(f"Writing processed data to '{output_file}'...")
    try:
        if output_ext == '.json':
            write_json(processed_data, output_file)
        elif output_ext == '.csv':
            write_csv(processed_data, output_file)
        else:
            logging.error(f"Unsupported output file format: {output_ext}. Please use .json or .csv")
            sys.exit(1)
    except Exception:
        sys.exit(1)

    logging.info("Automation completed successfully. Manual processing effort reduced!")

if __name__ == "__main__":
    main()
