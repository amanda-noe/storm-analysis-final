
#!/bin/bash

set -e

# Defining needed information for downloading
BASE_URL="https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"

YEARS=(2019 2020 2021 2022 2023)

FILE_TYPES=(details fatalities )

# Setting the download directory
RAW_DIR="data/raw"

mkdir -p "$RAW_DIR"

# Download the NOAA directory listing
curl -fsSL --connect-timeout 20 --max-time 300 \
    "$BASE_URL" -o "$RAW_DIR/noaa_directory.html"

# Create a download manifest
echo "year,file_type,creation_date,filename" > "$RAW_DIR/download_manifest.csv"

# Loop through each year and file type
for year in "${YEARS[@]}"; do
    for type in "${FILE_TYPES[@]}"; do

        prefix="StormEvents_${type}-ftp_v1.0_d${year}_c"

        # Find the latest version of the file
        filename=$(
            grep -oE "${prefix}[0-9]{8}\.csv\.gz" \
                "$RAW_DIR/noaa_directory.html" |
            sort -r |
            head -n 1
        )

        if [ -z "$filename" ]; then
            echo "No file found for $year $type"
            exit 1
        fi

        # Extract the creation date
        creation_date="${filename##*_c}"
        creation_date="${creation_date%.csv.gz}"

        echo "Downloading: $filename"

        # Download the file
        curl -fL --connect-timeout 20 --max-time 300 \
            --progress-bar "$BASE_URL$filename" \
            -o "$RAW_DIR/$filename"

        # Record the download in the manifest
        echo "$year,$type,$creation_date,$filename" \
            >> "$RAW_DIR/download_manifest.csv"

    done
done

echo "All downloads complete!"
