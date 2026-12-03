"""Base object classes for use in tdl_day and tdl_week."""

import tkinter as tk
import task_class as tc
import task_progress as tp

edit_task: tc.Task = None

class TaskDisp:
    """TaskDisp contains info regardig:
    - parent display frame (input)
    - input task id (input)
    - user task list (input)
    - editor object (input)
    - Mark Done Button
    - Task Title label
    - Task Edit Button
    - Functions:
        - Mark Done
        - Edit task
    """
    def __init__(self,
                 parent_frame: tk.Frame,
                 task_id: int,
                 u_tasks: list[tc.Task]):
        """Create frame within parent frame, fill with three items in a row"""
        self.disp_frame = tk.Frame(parent_frame)
        self.task = tc.get_task_by_id(u_tasks, task_id)
        self.mark_done_btn = tk.Button(self.disp_frame,
                                       text="Mark Done",
                                       command=lambda:self.mark_done(u_tasks))
        self.mark_done_btn.grid(row=0, column=0)
        self.title = tk.Label(self.disp_frame,
                              text=self.task.title)
        self.title.grid(row=0, column=1)

    def mark_done(self, u_tasks:list[tc.Task]):
        """Set task complete to true, remove task from list"""
        self.task.completed = True
        #replace original task
        for task in u_tasks:
            if task.t_id == self.task.t_id:
                task = self.task
        #Remove task display from parent
        self.disp_frame.destroy()

class EtaskDisp:
    """EtaskDisp contains info regarding:
    - Parent Frame (input)
    - Display Task (input)
    - Dispframe
    - Select buttton"""

    def __init__(self,
                 root: tk.Frame,
                 disp_task: tc.Task):
        self.root = root
        self.disp_frame = tk.Frame(root)
        self.disp_task = disp_task
        self.select_btn = tk.Button(self.disp_frame,
                                    text=disp_task.title,
                                    command=self.task_sel)
        self.select_btn.pack()

    def task_sel(self):
        """Set edittask to disptask, close root frame"""
        global edit_task
        edit_task = self.disp_task
        self.root.pack_forget()
