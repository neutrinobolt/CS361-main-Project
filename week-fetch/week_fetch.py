"""Weekfetch is a microservice of Dewitt. It takes as input a date in the form
of a 'mm/dd/yyyy' string and outputs all other dates in the same week as a list
of seven strings in the same format.
input format: {"weekday": "mm/dd/yyyy"}

Valid output: {
"success": True,
"date_list": [
"mm/dd/yyyy",
"mm/dd/yyyy",
"mm/dd/yyyy",
"mm/dd/yyyy",
"mm/dd/yyyy",
"mm/dd/yyyy",
"mm/dd/yyyy"
],
"errorcode": None,
"errormsg": None
}

Invalid output: {
"success": False,
"date_list": None,
"errorcode": int,
"errormsg": str
}
"""

from datetime import datetime as dt, timedelta as td
import subprocess as sp
import sys
import zmq

def find_monday(weekday: dt) -> dt:
    """Find and return the first day in the week of the 
    input date."""
    check_day = weekday
    while check_day.weekday() != 0:
        check_day = check_day - td(days=1)
    return check_day

# Setup weekfetch server on port 5757
context = zmq.Context()

wf_socket = context.socket(zmq.REP)
wf_socket.bind("tcp://*:5757")

# Connect to datefetch server as client (Port 5561)
df_socket = context.socket(zmq.REQ)
df_socket.connect("tcp://localhost:5561")

# Start Date Fetcher as a subprocess
df = sp.Popen([sys.executable, "./Date-Fetch-Microservice/date_fetch.py"])

# Collect Request
stay_alive = True
while stay_alive:
    wf_req = wf_socket.recv_json()
    wf_response = {
        "success": bool,
        "date_list": None,
        "errorcode": None,
        "errormsg": None
    }

    if "end" in wf_req:
        stay_alive = False
        wf_response["success"] = None

    # Input Validation
    ## Make sure key "weekday" in wf_req
    if "weekday" not in wf_req:
        wf_response["success"] = False
        wf_response["errorcode"] = 400
        wf_response["errormsg"] = "ERROR: Missing data. Weekday key not included."
    else:
        weekday_str = wf_req["weekday"]

        ## Make sure input is string
        if not isinstance(weekday_str, str):
            wf_response["success"] = False
            wf_response["errorcode"] = 401
            wf_response["errormsg"] = "ERROR: Invalid data. Weekday must be string."
        else:
            ## Make sure input is properly formatted by passing it through datefetch
            df_req = {
                "date": weekday_str,
                "input_format": "%m/%d/%Y",
                "output_format": "%m/%d/%Y"
            }
            df_socket.send_json(df_req)
            df_res = df_socket.recv_json()
            if not df_res["success"]:
                wf_response["success"] = False
                wf_response["errorcode"] = 401
                wf_response["errormsg"] = "ERROR: Invalid data. Weekday must be in 'mm/dd/yyyy/ format."
            else:
                weekday_obj = dt.strptime(weekday_str, "%m/%d/%Y")

                # Find all days in same week
                monday_obj = find_monday(weekday_obj)
                week_list = []
                for i in range (0, 7):
                    out_day_obj = monday_obj + td(days=i)
                    out_day_str = out_day_obj.strftime("%m/%d/%Y")
                    week_list.append(out_day_str)
                # Output week list
                wf_response["success"] = True
                wf_response["date_list"] = week_list
                wf_socket.send_json(wf_response)

df.wait()
df_socket.close()
