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
import tdl_week as tw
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

    ## date_fetch
    df_socket = context.socket(zmq.REQ)
    df_socket.connect("tcp://localhost:5561")

    df = sp.Popen([sys.executable, "./Date-Fetch-Microservice/date_fetch.py"])

    ## week_fetch
    wf_socket = context.socket(zmq.REQ)
    wf_socket.connect("tcp://localhost:5757")

    wf = sp.Popen([sys.executable, "./week-fetch/week_fetch.py"])

    # setup main window
    window = tk.Tk()
    window.title("Dewitt")

    t_progress = tk.Frame(window)
    p_main = tk.Frame(window)
    t_editor = tk.Frame(window)

    main_head = tk.Frame(p_main)
    main_head.pack()

    day_obj = td.Daylist(window,
                         p_main,
                         USER_CHECK,
                         current_date,
                         t_editor,
                         t_progress,
                         fc_socket,
                         pt_socket,
                         df_socket)
    week_obj = tw.WeekList(window,
                           p_main,
                           USER_CHECK,
                           current_date,
                           t_editor,
                           t_progress,
                           wf_socket,
                           df_socket,
                           pt_socket,
                           fc_socket
                           )

    def show_week():
        day_obj.disp_frame.pack_forget()
        week_obj.disp_frame.pack()
        week_obj.tasks = day_obj.tasks
        week_obj.update()

    def show_day():
        week_obj.disp_frame.pack_forget()
        day_obj.disp_frame.pack()
        day_obj.tasks = week_obj.tasks
        day_obj.update()

    show_week_btn = tk.Button(main_head,
                              text="Show Week",
                              command=show_week)
    show_week_btn.grid(row=0, column=0)

    show_day_btn = tk.Button(main_head,
                             text="Show Day",
                             command=show_day)
    show_day_btn.grid(row=0, column=1)


    day_obj.update()
    day_obj.disp_frame.pack()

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

    ## date_fetch
    df_socket.send_json(request)
    df_socket.close()
    df.wait()

    ## week_fetch
    wf_socket.send_json(request)
    wf.wait()

if __name__ == "__main__":
    main()
