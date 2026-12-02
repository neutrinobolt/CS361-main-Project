"""Main running file for Dewitt: branching to-do list in Python Tkinter.
This file is to be run to use the full app. 
It contains code for running the main page of the app which contains:
- Title "To-Do Today
- Button "Create New Task"
- Overdue Task List containing:
    - Title stating how many overdue tasks there are
    - list of overdue tasks, each showing:
    - Button to mark task done
    - task name
    - Button to edit task
- Task list Due Today containing similar items to Overdue list
- Close Button
"""

import subprocess as sp
import sys
import tkinter as tk
from datetime import date as dt
import tdl_day as td
import zmq

USER_CHECK = "test" #replace with login function when created

def main():
    """Main function. Set up window and frames, display day frame"""

    current_date = dt.today()

    # Setup sockets to microservices
    context = zmq.Context()

    ## find_children
    fc_socket = context.socket(zmq.REQ)
    fc_socket.connect("tcp://localhost:5656")

    fc = sp.Popen([sys.executable, "./find_children_ms/find_children.py"])

    ## progress_tracker
    pt_socket = context.socket(zmq.REQ)
    pt_socket.connect("tcp://localhost:5353")

    pt = sp.Popen([sys.executable, "./Progress-Tracker/progress_tracker.py"])

    # setup main window
    window = tk.Tk()
    window.title("Dewitt")

    t_progress = tk.Frame(window)
    p_main = tk.Frame(window)
    t_editor = tk.Frame(window)

    day_obj = td.Daylist(window,
                         p_main,
                         USER_CHECK,
                         current_date,
                         t_editor,
                         t_progress,
                         fc_socket,
                         pt_socket)

    day_obj.update()

    t_progress.grid(row=0, column=0)
    p_main.grid(row=0, column=1)
    t_editor.grid(row=0, column=2)

    window.mainloop()

    # Close microservices
    request = {"end": True}

    ## find_children
    fc_socket.send_json(request)
    fc.wait()

    ## progress_tracker
    pt_socket.send_json(request)
    pt.wait()

if __name__ == "__main__":
    main()
