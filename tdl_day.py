"""Contains object class for the daily to-do list and subclass for task displays."""

import json
from datetime import date as dt
import tkinter as tk
import task_class as tc
from task_editor import *
from task_progress import *
import zmq
from pprint import pprint #debug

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
        self.disp_frame = tk.Frame(root)
        self.disp_task = disp_task
        self.select_btn = tk.Button(self.disp_frame,
                                    text=disp_task.title,
                                    command=lambda: self.task_sel(root))
        self.select_btn.pack()

    def task_sel(self, root: tk.Frame):
        """Set edittask to disptask, close root frame"""
        global edit_task
        edit_task = self.disp_task
        root.pack_forget()

class InviteDisp:
    """Contains:
    - task name and source
    - accept btn
    - reject btn"""

    def __init__(self,
                 root: tk.Frame,
                 source_user: str,
                 dest_user: str,
                 task_name: str,
                 task_id: int,
                 task_data: dict):

        self.disp_frame = tk.Frame(root)
        self.source_user = source_user
        self.dest_user = dest_user
        self.task_name = task_name
        self.task_id = task_id

        self.task_lbl = tk.Label(self.disp_frame,
                            text=f"{task_name} from {source_user}")
        self.task_lbl.grid(row=0, column=0)

        self.accept_btn = tk.Button(self.disp_frame,
                                    text="Accept",
                                    command=lambda: self.accept(task_data))
        self.accept_btn.grid(row=0, column=1)

        self.reject_btn = tk.Button(self.disp_frame,
                                    text="Reject",
                                    command=lambda: self.reject(task_data))
        self.reject_btn.grid(row=0, column=2)

    def accept(self, task_data: dict):
        """Add invitation to task list"""
        # Get task from source user
        source_tasks = []
        for user in task_data["users"]:
            if user["uname"] == self.source_user:
                source_tasks = user["tasks"]
        source_tasks = tc.taskify(source_tasks)
        new_task = tc.get_task_by_id(source_tasks, self.task_id)

        # Set source task data in new task
        new_task.source_user = self.source_user
        new_task.source_id = new_task.t_id

        # Add to current user task list
        dest_user = {}
        for user in task_data["users"]:
            if user["uname"] == self.dest_user:
                dest_user = user

        dest_user["task_count"] += 1
        new_task.t_id = dest_user["task_count"]
        out_dict = tc.dictify([new_task])[0]
        dest_user["tasks"].append(out_dict)

        # remove invitation
        invitations: list[dict] = dest_user["invitations"]
        for invite in invitations:
            if invite["source_id"] == self.task_id:
                invitations.remove(invite)
        

        # Destroy frame
        self.disp_frame.destroy()

    def reject(self, task_data: dict):
        """Remove from invitations and source's collaborators list"""
        dest_user = {}
        for user in task_data["users"]:
            if user["uname"] == self.dest_user:
                dest_user = user

        # Remove dest invitation
        invitations: list[dict] = dest_user["invitations"]
        for invite in invitations:
            if invite["source_id"] == self.task_id:
                invitations.remove(invite)

        # Remove from source collaborators
        source_user = {}
        for user in task_data["users"]:
            if user["uname"] == self.source_user:
                source_user = user
        source_tasks = tc.taskify(source_user["tasks"])
        source_task = tc.get_task_by_id(source_tasks, self.task_id)

        source_task.collaborators.remove(self.dest_user)

        # Destroy frame
        self.disp_frame.destroy()

class Daylist:
    """Daylist contains info regarding:
            - Parent Frame
            - All frames within Parent, including:
                - Header
                - Overdue Task List
                - Today's Task List
                - Close Window Button
            - Associated editor object
            - Current date
            - Current User dict
            - Full task list
            - Functions:
                - Update daylist frame
                - Get overdue tasks
                - hide/show overdue list
                - Get today's tasks
                - Display task list in a frame
                - mark task done
                - create new task
                - edit existing task"""

    def __init__(self,
                 window: tk.Tk,
                 root: tk.Frame,
                 user_check: str,
                 today: dt,
                 te_frame: tk.Frame,
                 tp_frame: tk.Frame,
                 fc_socket: zmq.SyncSocket,
                 pt_socket: zmq.SyncSocket,
                 df_socket: zmq.SyncSocket,
                 ic_socket: zmq.SyncSocket
                 ):
        """Using input arguments, create remaining data"""
        #Set input values
        self.window = window
        self.disp_frame = tk.Frame(root)
        self.u_dict = {}
        self.t_editor = None
        self.today = today
        self.task_data = {}
        self.d_tasks: list[dict] = []
        self.tasks: list[tc.Task] = []
        self.user_check = user_check

        #Other Frames
        self.te_frame = te_frame
        self.tp_frame = tp_frame

        #Sockets
        self.fc_socket = fc_socket
        self.pt_socket = pt_socket
        self.df_socket = df_socket
        self.ic_socket = ic_socket

        #get json string
        try:
            with open("./tasks.json", mode="r", encoding="utf-8") as tfile:
                tdata_json = tfile.read()
                self.task_data = json.loads(tdata_json)
        except FileNotFoundError:
            self.task_data = {
                "users": [
                                {
                                    "uname": user_check, #change later
                                    "task_count": 0,
                                    "show_overdue": True,
                                    "tasks": []
                                }
                            ]
            }

        #Get user task data
        self.new_user = True
        for check_user in self.task_data["users"]:
            if check_user["uname"] == user_check:
                self.new_user = False
                self.u_dict = check_user
                self.d_tasks = check_user["tasks"]
                print("dtasks on init:")
                pprint(self.d_tasks) #debug
                self.tasks = tc.taskify(self.d_tasks)
        if self.new_user:
            self.u_dict = {
                "uname": user_check,
                "task_count": 0,
                "show_overdue": True,
                "tasks": []
            }

        # Initialize progress display
        self.prog_disp = TaskProgress(self.tp_frame,
                                      self.d_tasks,
                                      self.fc_socket,
                                      self.pt_socket)
        self.prog_disp.refresh()
        self.show_prog = False

        #derive remaining values
        #Header
        self.header = tk.Frame(self.disp_frame)
        self.h_title = tk.Label(self.header, text="To-Do Today")
        self.h_title.pack()

        self.date_lbl = tk.Label(self.header)
        ##Get Date Line for today
        self.date_str = self.today.strftime("%m/%d/%Y")
        self.df_socket.send_json({
            "date": self.date_str,
            "input_format": "%m/%d/%Y",
            "output_format": "%A, %b %d, %Y"
        })
        self.date_str_response = self.df_socket.recv_json()
        if self.date_str_response["success"]:
            self.date_lbl.configure(text=self.date_str_response["output_date"])
        else:
            self.date_lbl.configure(text=self.date_str_response["error_msg"])
        self.date_lbl.pack()

        self.invites_btn = tk.Button(self.header,
                                     text="New invitations!",
                                     command=self.show_invites)

        if "invitations" in self.u_dict:
            if len(self.u_dict["invitations"]) > 0:
                self.invites_btn.pack()
        else:
            self.u_dict["invitations"] = []

        self.prog_togg = tk.Button(self.header,
                                   text="Show Progress",
                                   command=self.toggle_prog_disp)
        self.prog_togg.pack()
        self.task_creator = tk.Button(self.header,
                                      text="Create New Task",
                                      command= self.task_create)
        self.task_creator.pack()

        self.header.pack()

        #Overdue Tasks
        self.od_tasks: list[tc.Task] = []
        self.od_frame = tk.Frame(self.disp_frame)
        self.od_head = tk.Frame(self.od_frame)
        self.od_title = tk.Label(self.od_head)
        self.od_title.grid(row=0, column=0)
        self.od_toggle = tk.Button(self.od_head,
                                   text="hide",
                                   command=self.hide_overdue)
        if not self.u_dict["show_overdue"]:
            self.od_toggle.configure(text="show",
                                     command=self.show_overdue)
        self.od_toggle.grid(row=0, column=1)
        self.od_head.pack()

        self.od_list = tk.Frame(self.od_frame)
        self.od_disps: list[TaskDisp] = []

        self.od_frame.pack()


        #Today Tasks
        self.td_tasks: list[tc.Task] = []
        self.td_frame = tk.Frame(self.disp_frame)

        self.td_head = tk.Frame(self.td_frame)
        self.td_title = tk.Label(self.td_head)
        self.td_title.pack()
        self.td_head.pack()
        self.td_list = tk.Frame(self.td_frame)
        self.td_disps: list[TaskDisp] = []

        self.td_frame.pack()

        #Save Button
        self.save_btn = tk.Button(self.disp_frame,
                                  text="Save task",
                                  command= self.save_task)

        #Delete Button
        self.task_delete_btn = tk.Button(self.disp_frame,
                                            text="Exit Without Saving (Delete Task)",
                                            command=self.task_deleter)

        #Edit Tasks button
        self.edit_tasks: list[EtaskDisp] = []
        self.edit_btn = tk.Button(self.disp_frame,
                                  text="Edit a task",
                                  command=self.show_etasks)
        self.edit_btn.pack()

        #Edit List Frame
        self.edit_frame = tk.Frame(self.disp_frame)
        self.edit_title = tk.Label(self.edit_frame, text="Select a task to edit, then click enter.\n If no task selected, return to main screen.")
        self.edit_title.pack()

        #Close Button
        self.quit_btn = tk.Button(self.disp_frame,
                                  text="Close Dewitt",
                                  command= self.end_prgm)
        self.quit_btn.pack()

        #Refresh Button
        self.refresh_btn = tk.Button(self.disp_frame,
                                     text="refresh",
                                     command=self.update)
        self.refresh_btn.pack()

        # Invites Display
        self.inv_disp_frame = tk.Frame(self.disp_frame)

        self.inv_lbl = tk.Label(self.inv_disp_frame,
                                text="You've been invited to collaborate on these tasks:")
        self.inv_lbl.pack()

        self.inv_list_frame = tk.Frame(self.inv_disp_frame)
        self.inv_list_frame.pack()

    def show_invites(self):
        """Show list of tasks in invitations list"""
        #Hide main frames
        for frame in self.header.winfo_children():
            frame.pack_forget()
        self.od_frame.pack_forget()
        self.td_frame.pack_forget()
        self.edit_btn.pack_forget()
        self.refresh_btn.pack_forget()

        # Clear invites frame
        for inv in self.inv_list_frame.winfo_children():
            inv.destroy()

        self.inv_disp_frame.pack()
        self.invites_btn.pack()

        # Fill invites frame
        for invite in self.u_dict["invitations"]:
            #Get task name
            source_user = {}
            for user in self.task_data["users"]:
                if user["uname"] == invite["source_user"]:
                    source_user = user

            task_name:str = None
            for task in source_user["tasks"]:
                if task["id"] == invite["source_id"]:
                    task_name = task["title"]

            new_inv_disp = InviteDisp(self.inv_list_frame,
                                      invite["source_user"],
                                      self.user_check,
                                      task_name,
                                      invite["source_id"],
                                      self.task_data
                                      )
            new_inv_disp.disp_frame.pack()

        # Configure invites btn
        self.invites_btn.configure(text="Confirm",
                                   command=self.close_invites)

    def close_invites(self):
        """Reopen main display, update with new tasks"""
        # Close invite display
        self.inv_disp_frame.pack_forget()

        # Update task data
        for check_user in self.task_data["users"]:
            if check_user["uname"] == self.user_check:
                print("checkuser:")
                pprint(check_user)
                self.u_dict = check_user
                self.d_tasks = check_user["tasks"]
                print("dtasks:")
                pprint(self.d_tasks)
                self.tasks = tc.taskify(self.d_tasks)

        # Configure invites btn
        self.invites_btn.configure(text="New Invites!",
                                   command=self.show_invites)

        # Display 
        self.quit_btn.pack_forget()
        for frame in self.header.winfo_children():
            frame.pack()
        self.invites_btn.pack_forget()
        self.inv_disp_frame.pack_forget()
        if len(self.u_dict["invitations"]) == 0:
            self.invites_btn.pack_forget()
        self.update()
        self.quit_btn.pack()


    def toggle_prog_disp(self):
        """Toggle Progress Display between visible and hidden."""
        self.show_prog = not self.show_prog
        if not self.show_prog:
            self.prog_disp.prog_window.pack_forget()
            self.prog_togg.configure(text="Show Progress")
        else:
            self.prog_disp.prog_window.pack()
            self.prog_togg.configure(text="Hide Progress")


    def task_edit(self):
        """Set main window to editor display, input newtask info to editor"""
        self.edit_btn.configure(command=self.show_etasks)
        self.edit_frame.pack_forget()
        self.edit_btn.pack_forget()
        self.quit_btn.pack_forget()
        self.refresh_btn.pack_forget()
        if edit_task is None:
            #Close edit list, reopen main frames

            self.header.pack()
            self.od_frame.pack()
            self.td_frame.pack()
            self.edit_btn.pack()
            self.quit_btn.pack()
            self.refresh_btn.pack()
        else:
            #Set main window to edit display
            self.save_btn.pack()
            self.task_delete_btn.pack()
            self.quit_btn.pack()

            #Create new teditor
            self.t_editor = TaskEdit(self.te_frame,
                                     0,
                                     self.tasks,
                                     self.task_data["users"],
                                     self.user_check,
                                     edit_task.collaborators)

            #Send edittask data to taskeditor
            print(f"edit_task parent: {edit_task.t_parent}.")
            self.t_editor.title_var.set(edit_task.title)
            self.t_editor.day_var.set(edit_task.due.day)
            self.t_editor.month_var.set(edit_task.due.month)
            self.t_editor.year_var.set(edit_task.due.year)
            self.t_editor.priority_var.set(edit_task.priority)
            self.t_editor.task_id = edit_task.t_id
            self.t_editor.t_parent = edit_task.t_parent
            self.t_editor.subs = edit_task.t_subs
            global new_parent, new_subs, new_collaborator
            new_subs = []
            new_parent = None
            new_collaborator = None
            for sub_id in edit_task.t_subs:
                in_sub = tc.get_task_by_id(self.tasks, sub_id)
                if in_sub is None:
                    edit_task.t_subs.remove(in_sub)

            self.t_editor.update_psc(self.tasks)

            #Pack editor frame
            self.t_editor.e_frame.grid(row=0, column=self.t_editor.grid_to_col)


    def show_etasks(self):
        """Close all other frames on main display. Open a list of editordisps with buttons that
        send you to editor with that task's info."""

        #Hide main frames
        self.header.pack_forget()
        self.od_frame.pack_forget()
        self.td_frame.pack_forget()
        self.edit_btn.pack_forget()
        self.refresh_btn.pack_forget()

        #Destroy old task list
        for old_task in self.edit_tasks:
            old_task.disp_frame.destroy()

        #Show editable tasks
        global edit_task
        edit_task = None
        for disp_task in self.od_tasks + self.td_tasks:
            ed = EtaskDisp(self.edit_frame, disp_task)
            self.edit_tasks.append(ed)
            ed.disp_frame.pack()
        self.edit_frame.pack()
        self.edit_btn.pack()

        #Change edit button
        self.edit_btn.configure(command=self.task_edit)


    def input_validate(self,
                        check_day: str,
                        check_month: str,
                        check_year: str,
                        check_priority: str) -> tuple[bool, str]:
        """Check if input entry values are valid.
        Valid conditions are only met if:
        - day, month, year and priority fields all hold strings that can be converted to ints
        - day, month, and year fields can be combined to create a valid date
        - priority entry is between 0 and 10 (inclusive)
        Function returns a tuple containing valid status (true if valid) and error message
        (empty string if valid)"""


        if not check_day.isdigit():
            return (False, "ERROR: day must be a number.")

        if not check_month.isdigit():
            return (False, "ERROR: month must be a number.")

        if not check_year.isdigit():
            return (False, "ERROR: year must be a number.")

        if not check_priority.isdigit():
            return (False, "ERROR: priority must be a number.")

        try:
            dt(int(check_year), int(check_month), int(check_day))
        except ValueError:
            return (False, "ERROR: Must input a valid date.")

        if int(check_priority) not in range(0, 11):
            return (False, "ERROR: Priority must be between 0 and 10.")

        return (True, "")

    def get_highest_id(self) -> int:
        """Set task count to highest id"""
        highest = 0
        for task in self.tasks:
            if task.t_id > highest:
                highest = task.t_id
        return highest


    def save(self, ptask_edit: TaskEdit):
        """- Validate input
        - Recursively save all subtasks in task, then save task"""
        self.u_dict["task_count"] = self.get_highest_id()
        if self.t_editor is not None:
            #Get entry values
            in_month = self.t_editor.month_var.get()
            in_day = self.t_editor.day_var.get()
            in_year = self.t_editor.year_var.get()
            in_priority = self.t_editor.priority_var.get()

            input_valid = self.input_validate(in_day, in_month, in_year, in_priority)
            if input_valid[0]:
                
                for sub_te in ptask_edit.sub_editors:
                    self.save(sub_te)
                ptask_edit.errors.pack_forget()

                #Create new task from input
                if ptask_edit.task_id is None:
                    self.u_dict["task_count"] += 1
                    ptask_edit.task_id = self.u_dict["task_count"]

                new_task = tc.Task(ptask_edit.task_id,
                                    ptask_edit.title_var.get(),
                                    dt(int(in_year), int(in_month), int(in_day)),
                                    ptask_edit.subs,
                                    int(in_priority),
                                    False,
                                    ptask_edit.t_parent
                                    )

                new_task.collaborators = ptask_edit.collaborators
                #Destroy editor frame if all sub editors are also hidden
                all_subs_valid = True
                for sub_te in ptask_edit.sub_editors:
                    if sub_te.e_frame.winfo_exists():
                        all_subs_valid = False
                    else:
                        new_task.t_subs.append(sub_te.task_id)
                        ptask_edit.sub_editors.remove(sub_te)
                if all_subs_valid:
                    ptask_edit.e_frame.destroy()

                #Add newtask if not already existing, replace if existing
                is_in_tasks = False
                for check_task in self.tasks:
                    if check_task.t_id == new_task.t_id:
                        self.tasks[self.tasks.index(check_task)] = new_task
                        is_in_tasks = True
                        print(f"Updated existing task {check_task.title}")
                if not is_in_tasks:
                    self.tasks.append(new_task)
                    self.d_tasks = tc.dictify(self.tasks)
                    self.u_dict["tasks"] = self.d_tasks
                    for user in self.task_data["users"]:
                        if user["uname"] == self.user_check:
                            user = self.u_dict

                # Send collab invites
                for collaborator in new_task.collaborators:
                    d_collab = None
                    for d_user in self.task_data["users"]:
                        if d_user["uname"] == collaborator:
                            d_collab = d_user

                    ic_req = {
                        "user_list": self.task_data["users"],
                        "in_task": tc.dictify([new_task])[0],
                        "source_user": self.user_check,
                        "dest_user": d_collab["uname"]
                    }
                    self.ic_socket.send_json(ic_req)
                    ic_res = self.ic_socket.recv_json()
                    print("ic response received") #debug
                    if not ic_res["success"]:
                        print(ic_res["error_msg"])

                    self.task_data["users"] = ic_res["out_list"]
                    for user in self.task_data["users"]:
                        if user["uname"] == self.user_check:
                            self.u_dict = user

                    self.d_tasks = self.u_dict["tasks"]
                    self.tasks = tc.taskify(self.d_tasks)
                    if not ic_res["success"]:
                        print(ic_res["error_msg"])
                print("tasks:") #debug
                for task in self.tasks:
                    print(task.title)

                for sub_id in new_task.t_subs:
                    tc.get_task_by_id(self.tasks, sub_id).t_parent = new_task.t_id
                self.u_dict["task_count"] = self.get_highest_id()
                if new_task.t_parent is not None:
                    tc.get_task_by_id(self.tasks, new_task.t_parent).t_subs.append(new_task.t_id)
                    print(f"Parent's parent: {tc.get_task_by_id(self.tasks, new_task.t_parent).t_parent}.")

            else:
                ptask_edit.errors.configure(text=input_valid[1])
                ptask_edit.errors.pack()


    def save_task(self):
        """After validating input, either return an error message or:
        - create a new task from input fields and current set id
        - add new task to main window task list
        - update main window
        - hide editor window"""
        global edit_task
        edit_task = None
        if self.t_editor is not None:
            #Get entry values
            self.save(self.t_editor)

            #Destroy editor frame, return to main
            if self.t_editor.e_frame.winfo_exists():
                self.t_editor.e_frame.destroy()
            self.t_editor = None
        #Reset Main window

        self.save_btn.pack_forget()
        self.task_delete_btn.pack_forget()
        self.quit_btn.pack_forget()

        self.update()
        self.header.pack()
        self.od_frame.pack()
        self.td_frame.pack()
        self.edit_btn.pack()
        self.quit_btn.pack()
        self.refresh_btn.pack()

    def task_create(self):
        """Open Task Creator menu with date input reflecting current date,
        all other fields empty."""

        self.t_editor = TaskEdit(self.te_frame,
                                 0,
                                 self.tasks,
                                 self.task_data,
                                 self.user_check,
                                 [])

        if self.t_editor is not None:
            #set fields
            global edit_task
            self.t_editor.title_var.set("")
            self.t_editor.month_var.set(self.today.month)
            self.t_editor.day_var.set(self.today.day)
            self.t_editor.year_var.set(self.today.year)
            self.t_editor.priority_var.set(0)
            self.t_editor.parent_label.configure(text="No Parent task selected.")

            self.t_editor.show_window()
            self.t_editor.e_frame.grid(row=0, column=self.t_editor.grid_to_col)

            self.header.pack_forget()
            self.od_frame.pack_forget()
            self.td_frame.pack_forget()
            self.edit_btn.pack_forget()
            self.quit_btn.pack_forget()
            self.refresh_btn.pack_forget()

            self.save_btn.pack()
            self.task_delete_btn.pack()
            self.quit_btn.pack()

    def task_delete(self, dest_edit: TaskEdit):
        """Remove task with id taskid (in taskeditor) from tasks
        close editor frames, open main frames"""
        #Operate recursively over subtask editor frames
        for eframe in dest_edit.sub_editors:
            self.task_delete(eframe)

        #Remove task if it already exists
        rem_task = tc.get_task_by_id(self.tasks, dest_edit.task_id)
        if rem_task is not None:
            #Set parent and sub connections to none
            if rem_task.t_id in tc.get_task_by_id(self.tasks, rem_task.t_parent).t_subs:
                tc.get_task_by_id(self.tasks, rem_task.t_parent).t_subs.remove(rem_task.t_id)
            for sub_id in rem_task.t_subs:
                tc.get_task_by_id(self.tasks, sub_id).t_parent = None

            self.tasks.remove(rem_task)

        #Close e frames
        dest_edit.e_frame.destroy()

    def task_deleter(self):
        """Run recursive taskdelete, return to main display"""
        self.task_delete(self.t_editor)

        #open updated m frames
        self.update()
        self.save_btn.pack_forget()
        self.quit_btn.pack_forget()
        self.task_delete_btn.pack_forget()
        self.header.pack()
        self.od_frame.pack()
        self.td_frame.pack()
        self.edit_btn.pack()
        self.quit_btn.pack()
        self.refresh_btn.pack()
        self.refresh_btn.pack()

    def hide_overdue(self):
        """Unpack overdue list, set user show_overdue to false, change button"""
        self.od_list.pack_forget()
        self.u_dict["show_overdue"] = False
        self.od_toggle.configure(text="show",
                                 command=self.show_overdue)

    def show_overdue(self):
        """Pack overdue list, set user show_overdue to true, change button"""
        self.od_list.pack()
        self.u_dict["show_overdue"] = True
        self.od_toggle.configure(text="hide",
                                 command=self.hide_overdue)

    def display_tasks(self,
                      task_frame: tk.Frame,
                      list_to_disp: list[tc.Task],
                      u_tasks: list[tc.Task]) ->list[TaskDisp]:
        """Create a list of taskdisps with input parent frame from input list of tasks,
        put them all in a list"""
        out_list = []
        for task in list_to_disp:
            out_list.append(TaskDisp(task_frame,
                                     task.t_id,
                                     u_tasks,))
        return out_list

    def sort_by_priority(self,
                         unsorted: list[tc.Task]) -> list[tc.Task]:
        """Run input unsorted list through an insertion sort based on their priority."""
        sorted_list: list[tc.Task] = []
        for in_task in unsorted:
            for check_task in sorted_list:
                if in_task.priority < check_task.priority:
                    sorted_list.insert(sorted_list.index(check_task), in_task)
                    break
            if in_task not in sorted_list:
                sorted_list.append(in_task)
        return sorted_list

    def update(self):
        """Update and pack all frames in daily to-do, using input tasklist.
        - destroy all frames in overdue and today
        - rebuild all frames in overdue and today from new tasklist"""

        #Destroy taskdisp frames in overdue
        for od_disp in self.od_disps:
            od_disp.disp_frame.destroy()
        #Rebuild taskdisp frames in overdue
        self.od_tasks = tc.get_overdue(self.tasks, self.today)
        self.od_tasks = self.sort_by_priority(self.od_tasks)
        self.od_disps = self.display_tasks(self.od_list,
                                           self.od_tasks,
                                           self.tasks)
        for od_disp in self.od_disps:
            od_disp.disp_frame.pack()
        if self.u_dict["show_overdue"]:
            self.od_list.pack()
        #udpate count
        self.od_title.configure(text=f"{len(self.od_tasks)} unfinished tasks overdue.")

        #Destroy taskdisp frames in today
        for td_disp in self.td_disps:
            td_disp.disp_frame.destroy()

        #Rebuild taskdisp frames in today
        self.td_tasks = tc.get_today(self.tasks, self.today)
        self.td_tasks = self.sort_by_priority(self.td_tasks)
        self.td_disps = self.display_tasks(self.td_list,
                                           self.td_tasks,
                                           self.tasks)
        for td_disp in self.td_disps:
            td_disp.disp_frame.pack()
        self.td_list.pack()

        #update count
        self.td_title.configure(text=f"{len(self.td_tasks)} tasks due today.")

        #Update Progress Display
        self.d_tasks = tc.dictify(self.tasks)
        self.prog_disp.u_tasks = self.d_tasks
        self.prog_disp.refresh()

        self.od_frame.pack()
        self.td_frame.pack()

    def end_prgm(self):
        """Save changes to tasklist to json file, close all frames and windows."""

        # Make tasklist json compatible
        self.d_tasks = tc.dictify(self.tasks)

        #find highest task id
        highest_id = 0
        for task in self.tasks:
            if task.t_id > highest_id:
                highest_id = task.t_id

        # Stick tasklist in user dict
        self.u_dict["task_count"] = highest_id
        self.u_dict["tasks"] = self.d_tasks

        #Stick user dict in task data
        new_user = True
        for user in self.task_data["users"]:
            if user["uname"] == self.u_dict["uname"]:
                new_user = False
                user = self.u_dict
        if new_user:
            self.task_data["users"].append(self.u_dict)

        # Write task data to file
        json_tasks = json.dumps(self.task_data, indent=4)
        with open("./tasks.json", mode="w", encoding="utf-8") as outfile:
            outfile.write(json_tasks)

        # Kill window
        self.window.destroy()
