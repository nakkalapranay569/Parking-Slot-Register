# Parking Slot Register - ParkEase

## Files
- `parking_gui.py`: Tkinter graphical user interface and application logic.
- `parking_records.json`: Local data file. The application updates it automatically.

## Requirements
- Python 3.10+
- Tkinter (included with most standard Python installations)

## Run
Open a terminal in this folder and run:

    python parking_gui.py

The application manages 30 parking slots. To change the capacity, edit
`TOTAL_SLOTS = 30` near the top of `parking_gui.py`.

## Features
- Register vehicles and assign available slots
- Validate required fields and vehicle numbers
- Prevent duplicate active vehicle entries
- Search parking records
- Release selected parking slots
- Show total, occupied, and available slot counts
- Save records automatically in JSON
- Export records to CSV
