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
import user_login as ul
import zmq

USER_CHECK = "test" #replace with login function when created

def main():
    """Main function. Set up window and frames, display day frame"""

    current_date = dt.today()

    # Setup sockets to microservices
    context = zmq.Context()

    ## find_children: Big Pool
    fc_socket = context.socket(zmq.REQ)
    fc_socket.connect("tcp://localhost:5656")

    fc = sp.Popen([sys.executable, "./find_children_ms/find_children.py"])

    ## progress_tracker: Small Pool
    pt_socket = context.socket(zmq.REQ)
    pt_socket.connect("tcp://localhost:5353")

    pt = sp.Popen([sys.executable, "./Progress-Tracker/progress_tracker.py"])

    ## date_fetch: Small Pool
    df_socket = context.socket(zmq.REQ)
    df_socket.connect("tcp://localhost:5561")

    df = sp.Popen([sys.executable, "./Date-Fetch-Microservice/date_fetch.py"])

    ## week_fetch: Big Pool
    wf_socket = context.socket(zmq.REQ)
    wf_socket.connect("tcp://localhost:5757")

    wf = sp.Popen([sys.executable, "./week-fetch/week_fetch.py"])

    ## login: Small Pool
    li_socket = context.socket(zmq.REQ)
    li_socket.setsockopt(zmq.RCVTIMEO, 5000)  # 5 seconds
    li_socket.setsockopt(zmq.SNDTIMEO, 5000)  # 5 seconds
    li_socket.setsockopt(zmq.LINGER, 0)
    li_socket.connect("tcp://127.0.0.1:5555")

    li = sp.Popen([sys.executable, "./Log-in-Microservice/auth_zmq_service.py"])

    ## Invite Collaborators: Big Pool
    ic_socket = context.socket(zmq.REQ)
    ic_socket.connect("tcp://localhost:5959")

    ic = sp.Popen([sys.executable, "./invite-collaborator/invite_collaborator.py"])

    # setup main window
    window = tk.Tk()
    window.title("Dewitt")

    # Setup login window
    li_obj = ul.LoginDisplay(window,
                             current_date,
                             li_socket,
                             wf_socket,
                             df_socket,
                             pt_socket,
                             fc_socket,
                             ic_socket)
    li_obj.disp_frame.grid(row=0, column=0)

    # Run Display
    window.mainloop()

    # Close microservices
    request = {"end": True}

    ## find_children
    fc_socket.send_json(request)
    fc.wait()

    ## progress_tracker
    pt_socket.send_json(request)
    pt.wait()

    ## date_fetch
    df_socket.send_json(request)
    df_socket.close()
    df.wait()

    ## week_fetch
    wf_socket.send_json(request)
    wf.wait()

    ## Login
    li.kill()

    ## Invite Collaborator
    ic_socket.send_json(request)
    ic_socket.close()
    ic.wait()

if __name__ == "__main__":
    main()
