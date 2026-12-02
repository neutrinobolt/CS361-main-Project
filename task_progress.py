"""Class data for task progress window."""

import tkinter as tk
from tkinter import ttk
import task_class as tc
import zmq

sub_list: list[dict] = []

PB_WIDTH = 200

def get_all_descendants(parent_task: dict,
                        u_tasks: list[dict],
                        fc_socket: zmq.SyncSocket,
                        gen: int = 0,) -> str:
    """Recursive function. collects all tasks descended from parent task,
    returns them in a string sorted by descendence"""

    # set this line of out_str
    if parent_task["completed"]:
        task_line = f"{"-" * gen}{parent_task["title"]}: DONE\n"
    else:
        task_line = f"{"-" * gen}{parent_task["title"]}\n"
    out_str = task_line

    #call find_children
    fc_request = {
        "u_tasks": u_tasks,
        "p_task": parent_task
    }
    fc_socket.send_json(fc_request)
    fc_response = fc_socket.recv_json()

    # recurse over unchecked subs
    if fc_response["success"]:
        p_subs:list[dict] = fc_response["sublist"]
        for subtask in p_subs:
            global sub_list
            if subtask not in sub_list: # Avoid loops
                sub_list.append(subtask)
                out_str +=  get_all_descendants(subtask,
                                               u_tasks,
                                               fc_socket,
                                               gen + 1)
        return out_str

    # Show Error msg if faulty data
    return f"{fc_response["errormsg"]}\n"

class ParentDisp:
    """ParentDisp object contains:
    - Root Frame
    - Parent task (input)
    - Label: Ptask title
    - Progress bar (percent input)
    - show/hide children button (default hide)
    - children label (input)
    """
    def __init__(self,
                 root: tk.Frame,
                 parent_task: dict,
                 completion: float,
                 children_str: str):

        self.show_kids = False

        self.disp_frame = tk.Frame(root)

        self.title = tk.Label(self.disp_frame, text=parent_task["title"])
        self.title.pack()

        self.progress = ttk.Progressbar(self.disp_frame,
                           length=PB_WIDTH,
                           mode='determinate',
                           value=completion)
        self.progress.pack()

        self.view_toggle = tk.Button(self.disp_frame,
                                     text="show subtasks",
                                     command=self.toggle_child_view)
        self.view_toggle.pack()

        self.kid_list = tk.Label(self.disp_frame, text=children_str)

    def toggle_child_view(self):
        """Toggle kid list btwn shown and hidden."""
        self.show_kids = not self.show_kids
        if self.show_kids:
            self.view_toggle.configure(text="Hide subtasks")
            self.kid_list.pack()
        else:
            self.view_toggle.configure(text="show subtasks")
            self.kid_list.pack_forget()


class TaskProgress:
    """TaskProgress object contains:
    - Root Frame (input)
    - List of Parent tasks
    - Parent disps for each parent task
    - refresh func"""
    def __init__(self,
                 root: tk.Frame,
                 u_tasks: list[dict],
                 fc_socket: zmq.SyncSocket,
                 pt_socket: zmq.SyncSocket):

        self.u_tasks = u_tasks
        self.p_tasks:list[dict] = [] # derived in refresh: all tasks with children and no parent
        self.fc_socket = fc_socket
        self.pt_socket = pt_socket

        #Frames
        self.prog_window = tk.Frame(root)

        self.header = tk.Frame(self.prog_window)
        self.p_list = tk.Frame(self.prog_window)

        self.header.pack()
        self.p_list.pack()
        self.empty_lbl = tk.Label(self.prog_window,
                                  text="No tasks to display.")

    def refresh(self):
        """Update p_list, then display"""

        # clear globals and frames
        self.p_tasks = []
        for pdisp_frame in self.p_list.winfo_children():
            pdisp_frame.destroy()

        #Find all head tasks (tasks with children and no parent)
        for task in self.u_tasks:
            if task["parent"] is None and len(task["subtasks"]) > 0 and not task["completed"]:
                self.p_tasks.append(task)

        for p_task in self.p_tasks:
            # Get descendent list
            kid_str = get_all_descendants(p_task,
                                          self.u_tasks,
                                          self.fc_socket
                                          )

            # Get Completion Percentage
            global sub_list
            request = {
                "check_data" : sub_list,
                "check_name": "completed",
                "check_value": True
            }
            self.pt_socket.send_json(request)
            response = self.pt_socket.recv_json()
            if response["valid"]:
                completion:float = response["percentage"]
            else:
                completion = 0.0
            sub_list = []

            # Package data in ParentDisp, pack to p_list
            new_disp = ParentDisp(self.p_list,
                                  p_task,
                                  completion,
                                  kid_str)
            new_disp.disp_frame.pack()

        # if empty, show empty disp
        if len(self.p_tasks) == 0:
            self.empty_lbl.pack()
