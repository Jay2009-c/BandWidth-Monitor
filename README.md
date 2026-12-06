# BandWidth-Monitor
It is a real-time network monitor implemented using python

## What it shows? 
- Speed per interface, refreshed every second, with a TOTAL row.
- A bar graph and the peak speed seen so far for download and upload. 
- A session summary of total bytes and peak speeds when you press Ctrl+C.
  
# Required python packages:-
_psutil_
- Install `psutil` using :
```bash
pip install psutil
```

# Usage 
For running it, from terminal run:
```bash
python bandwidth_monitor.py
```
OR

```bash
python3 bandwidth_monitor.py
```

# Options 
- `-i` changes the refresh interval.
  - ```bash
       python bandwidth_monitor.py -i 0.5
    ```

- `-n Wi-Fi` monitors one interface only.
  - ```bash
    python bandwidth_monitor.py -n Wi-Fi
    ```
    
- `--list` shows your interface names.
  - ```bash
    python bandwidth_monitor.py --list
    ```
- `--log usage.csv` also saves each reading to a CSV file (timestamp, interface, download and upload in bytes/ s), which you could chart later.
  - ```bash
     python bandwidth_monitor.py --log usage.csv
    ```

- `--count N` stops after N samples.
  - ```bash
    python bandwidth_monitor.py --count 30
    ```

# Platforms Supported:
Linux 🐧
Windows 🪟
MacOS 🍎
