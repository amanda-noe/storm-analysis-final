import pandas as pd
import os

# Folder containing raw data files
RAW_DIR = "data/raw"

# Inspect each file type using a loop
for filename in sorted(os.listdir(RAW_DIR)):

    # Making sure this only inspects compressed NOAA CSV files
    if filename.endswith(".csv.gz"):
        file_path = os.path.join(RAW_DIR, filename)

        # Divider to make output easier to read
        print("\n" + "=" * 60)

        # Printing name of file being printed
        print("FILE:", filename)

        # Read first five rows
        df = pd.read_csv(file_path, nrows=5)

        # Display column names
        print("\nCOLUMNS:")
        print(df.columns.tolist())

        # Display data types
        print("\nDATA TYPES:")
        print(df.dtypes)

        # Display the first five rows
        print("\nFIRST FIVE ROWS:")
        print(df.head())