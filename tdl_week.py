"""Class object for displaying weekly tasks."""

from datetime import date as dt
import tkinter as tk
import json
import zmq
import task_editor as te
import task_class as tc
import task_progress as tp
import tdl_base as tb

class DayDisp:
    """Object contains display data for a single day
    in the week.
    Display:
    - Weekday, mm/dd
    - Unfinished Task Count
    - List of taskdisps
    """

    def __init__(self,
                 root: tk.Frame,
                 task_list: list[tc.Task],
                 u_tasks: list[tc.Task],
                 title_str: str):
        # Set Input Values
        self.disp_frame = tk.Frame(root)
        self.task_list = task_list
        self.u_tasks = u_tasks
        self.title_str = title_str

        # Initialize Display
        self.title = tk.Label(self.disp_frame,
                              text=self.title_str)
        self.title.pack()

        self.list_frame = tk.Frame(self.disp_frame)
        for task in self.task_list:
            new_tdisp = tb.TaskDisp(self.list_frame,
                                    task.t_id,
                                    self.u_tasks)
            new_tdisp.disp_frame.pack()
        self.list_frame.pack()


class WeekList:
    """Weeklist object contains:
    Main Display
    - Title Head
        - title
            - "To Do This Week"
            - "[firstday] - [lastday]"
            - Show Progress Button
            - New Task button
            - Edit Task Button
    - Week Display
        - Frame for every week
            - Date
            - "To do: [count]
            - list of taskdisp frames
    - Quit button

    Edit Display
    - Save Button
    - Delete Button
    - Quit Button
    """
    def __init__(self,
                 window: tk.Tk,
                 root: tk.Frame,
                 user_check: str,
                 today: dt,
                 te_frame: tk.Frame,
                 tp_frame: tk.Frame,
                 wf_socket: zmq.SyncSocket,
                 df_socket: zmq.SyncSocket,
                 pt_socket: zmq.SyncSocket,
                 fc_socket: zmq.SyncSocket,
                 ):

        # Set Input Values

        ## tk frames
        self.window = window
        self.disp_frame = tk.Frame(root)
        self.te_frame = te_frame
        self.tp_frame = tp_frame

        ## associated objects
        self.t_editor: te.TaskEdit = None

        ## sockets
        self.wf_socket = wf_socket
        self.df_socket = df_socket
        self.pt_socket = pt_socket
        self.fc_socket = fc_socket

        # other
        self.user_check = user_check
        self.today = today

        # Get User and task data

        ## Read json
        try:
            with open("./tasks.json", mode="r", encoding="utf-8") as tfile:
                tdata_json = tfile.read()
                self.task_data = json.loads(tdata_json)
        except FileNotFoundError:
            self.task_data = {
                "users": [
                            {
                                "uname": self.user_check,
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
                self.tasks = tc.taskify(self.d_tasks)
        if self.new_user:
            self.u_dict = {
                "uname": user_check,
                "task_count": 0,
                "show_overdue": True,
                "tasks": []
            }
            self.d_tasks = []
            self.tasks = []

        # Get Week list

        self.today_str = self.today.strftime("%m/%d/%Y")
        self.wf_socket.send_json({"weekday": self.today_str})
        self.wf_res = self.wf_socket.recv_json()
        if self.wf_res["success"]:
            self.day_list:list[str] = self.wf_res["date_list"]
        else:
            self.day_list:list[str] = []

        # Initialize progress display
        self.t_progress = tp.TaskProgress(self.tp_frame,
                                        self.d_tasks,
                                        self.fc_socket,
                                        self.pt_socket)

        # Create Main Display objects
        self.main_display = tk.Frame(self.disp_frame)



        ## Head
        self.head = tk.Frame(self.main_display)
        self.head.pack()

        ### Title
        self.title = tk.Label(self.head, text="To-Do This Week")
        self.title.pack()

        ### Date Range
        self.d_range_str = f"{self.day_list[0]} - {self.day_list[6]}"
        self.d_range_lbl = tk.Label(self.head, text=self.d_range_str)
        self.d_range_lbl.pack()

        ### Progress Toggle
        self.show_progress = False
        self.prog_tog = tk.Button(self.head,
                                  text="Show Progress",
                                  command=self.toggle_progress)
        self.prog_tog.pack()

        ### Create New
        self.create_task_btn = tk.Button(self.head,
                                         text="Create New Task",
                                         command=self.new_task)
        self.create_task_btn.pack()

        ### Edit Existing
        self.edit_task_btn = tk.Button(self.head,
                                       text="Edit a task",
                                       command= self.show_etasks)
        self.edit_task_btn.pack()

        ## Body

        ### Week list (contains 7 daydisps)
        self.weeklist_frame = tk.Frame(self.main_display)
        self.weeklist_frame.pack()
        self.weeklist: list[tc.Task] = []
        self.error_lbl = tk.Label(self.weeklist_frame,
                                  text="ERROR: Couldn't get week data.")

        ## Foot
        self.foot = tk.Frame(self.main_display)
        self.foot.pack()

        ### Quit
        self.quit_btn_main = tk.Button(self.foot,
                                  text="Close Dewitt",
                                  command=self.quit)
        self.quit_btn_main.pack()

        ### Refresh
        self.refresh_btn = tk.Button(self.foot,
                                     text="refresh",
                                     command=self.update)
        self.refresh_btn.pack()

        # Create Edit Display objects
        self.edit_frame = tk.Frame(self.disp_frame)

        ## Save
        self.save_btn = tk.Button(self.edit_frame,
                                  text="Save",
                                  command=self.save_task)
        self.save_btn.pack()

        ## Delete
        self.delete_btn = tk.Button(self.edit_frame,
                                    text="Delete Task",
                                    command=self.delete_task)
        self.delete_btn.pack()

        ## Quit
        self.quit_btn_edit = tk.Button(self.edit_frame,
                                       text="Close Dewitt",
                                       command=self.quit)
        self.quit_btn_edit.pack()

        # Create task Picker Display
        self.picker_frame = tk.Frame(self.disp_frame)
        self.picker_frame.pack()

        self.picker_title = tk.Label(self.picker_frame,
                                     text="Select a task to edit, then click enter.\n" \
                                     "If no task selected, return to main screen.") 
        self.picker_title.pack()

        self.picker_list:list[tb.EtaskDisp] = []

    def update(self):
        """Update display to most current task data."""
        # Clear whole display
        self.edit_frame.pack_forget()
        self.main_display.pack_forget()

        # Clear old display
        for day_disp in self.weeklist_frame.winfo_children():
            day_disp.destroy()
        self.weeklist = []

        # Fill new display
        self.main_display.pack()

        ## Fill out weeklist
        if len(self.day_list) == 0:
            self.error_lbl.pack()
        else:
            for day_str in self.day_list:
                # Create day title, date object
                df_req = {
                    "date": day_str,
                    "input_format": "%m/%d/%Y",
                    "output_format": "%A (%m/%d)"
                }
                self.df_socket.send_json(df_req)
                df_res = self.df_socket.recv_json()
                if df_res["success"]:
                    day_title:str = df_res["output_date"]
                else:
                    day_title:str = df_res["error"]

                day_obj = dt.strptime(day_str,"%m/%d/%Y")

                # Get tasks
                day_tasks:list[tc.Task] = []
                for task in self.tasks:
                    if task.due == day_obj and not task.completed:
                        day_tasks.append(task)

                # Make new daydisp, append to weeklist and grid
                new_ddisp = DayDisp(self.weeklist_frame,
                                    day_tasks,
                                    self.tasks,
                                    day_title)
                self.weeklist += day_tasks
                new_ddisp.disp_frame.grid(row=0, column=day_obj.weekday())

        # Refresh Progress
        self.d_tasks = tc.dictify(self.tasks)
        self.t_progress.u_tasks = self.d_tasks
        self.t_progress.refresh()

    def show_etasks(self):
        """Show list of editable tasks."""
        # Clear Main Display (except edit btn)
        self.title.pack_forget()
        self.d_range_lbl.pack_forget()
        self.prog_tog.pack_forget()
        self.create_task_btn.pack_forget()
        self.edit_task_btn.pack_forget()
        self.weeklist_frame.pack_forget()
        self.foot.pack_forget()

        tb.edit_task = None

        # Collect, display unfinished tasks
        for edisp in self.picker_list:
            edisp.disp_frame.destroy()
        for task in self.tasks:
            if not task.completed:
                new_edisp = tb.EtaskDisp(self.picker_frame,
                                         task)
                self.picker_list.append(new_edisp)
                new_edisp.disp_frame.pack()
        self.picker_frame.pack()

        # Reconfigure edit button function
        self.edit_task_btn.configure(text="Enter",
                                     command=self.edit_task)
        self.edit_task_btn.pack()

    def edit_task(self):
        """Send edit_task to editor, set to editor display"""
        # Close Picker display
        self.picker_frame.pack_forget()
        self.edit_task_btn.pack_forget()

        # Reset edit button
        self.edit_task_btn.configure(text="Edit a Task",
                                     command=self.show_etasks)

        if tb.edit_task is None:
            #return to main disp
            self.title.pack()
            self.d_range_lbl.pack()
            self.prog_tog.pack()
            self.create_task_btn.pack()
            self.edit_task_btn.pack()
            self.weeklist_frame.pack()
            self.foot.pack()

            #Clear Picker Frame
            for frame in self.picker_frame.winfo_children():
                if frame is not self.picker_title:
                    frame.destroy()

            self.edit_task_btn.configure(text="Edit a task",
                                         command=self.show_etasks)
        else:

            self.t_editor = te.TaskEdit(self.te_frame,
                                        0,
                                        self.tasks,
                                        self.task_data["users"],
                                        self.user_check,
                                        tb.edit_task.collaborators)

            # Set editor data to match edittask
            self.t_editor.title_var.set(tb.edit_task.title)
            self.t_editor.day_var.set(tb.edit_task.due.day)
            self.t_editor.month_var.set(tb.edit_task.due.month)
            self.t_editor.year_var.set(tb.edit_task.due.year)
            self.t_editor.priority_var.set(tb.edit_task.priority)
            self.t_editor.task_id = tb.edit_task.t_id
            te.new_parent = tb.edit_task.t_parent
            self.t_editor.subs = tb.edit_task.t_subs

            # Fill out newsubs
            for sub_id in self.t_editor.subs:
                te.new_subs.append(sub_id)

            print(f"teditor parent: {self.t_editor.t_parent}.")
            print(f"teditor subs: {self.t_editor.subs}.")

            # Open editor display and editor frame
            self.edit_frame.pack()

            for sub_id in tb.edit_task.t_subs:
                in_sub = tc.get_task_by_id(self.tasks, sub_id)
                if in_sub is None:
                    tb.edit_task.t_subs.remove(in_sub)

            

            self.t_editor.update_psc(self.tasks)

            #Pack editor frame
            self.t_editor.e_frame.grid(row=0, column=self.t_editor.grid_to_col)


    def new_task(self):
        """Open Editor display with a new task"""

        # Set teditor data
        self.t_editor = te.TaskEdit(self.te_frame,
                                    0,
                                    self.tasks,
                                    self.task_data["users"],
                                    self.user_check,
                                    [])

        self.t_editor.title_var.set("")
        self.t_editor.month_var.set(self.today.month)
        self.t_editor.day_var.set(self.today.day)
        self.t_editor.year_var.set(self.today.year)
        self.t_editor.priority_var.set(0)
        self.t_editor.parent_label.configure(text="No Parent task selected.")

        self.t_editor.show_window()
        self.t_editor.e_frame.grid(row=0, column=self.t_editor.grid_to_col)

        # Hide main disp, show edit disp
        self.main_display.pack_forget()
        self.edit_frame.pack()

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

    def save(self, ptask_edit: te.TaskEdit):
        """Recursive function that input-validates and saves input taskedit
        and all its children."""
        # Set task id if none
        if ptask_edit.task_id is None:
            self.u_dict["task_count"] += 1
            ptask_edit.task_id = self.u_dict["task_count"]

        # Collect taskedit data, input valiation
        in_month = ptask_edit.month_var.get()
        in_day = ptask_edit.day_var.get()
        in_year = ptask_edit.year_var.get()
        in_priority = ptask_edit.priority_var.get()

        input_valid = self.input_validate(in_day, in_month, in_year, in_priority)

        if input_valid[0]:
            ptask_edit.errors.pack_forget()

            # Run save on all children
            for sub_te in ptask_edit.sub_editors:
                self.save(sub_te)

            # Create new task from ptaskedit data
            new_task = tc.Task(ptask_edit.task_id,
                               ptask_edit.title_var.get(),
                               dt(int(in_year), int(in_month), int(in_day)),
                               ptask_edit.subs,
                               int(in_priority),
                               False,
                               ptask_edit.t_parent
                               )

            # destroy editor frame if all children are also destroyed
            all_subs_valid = True
            for sub_te in ptask_edit.sub_editors:
                if sub_te.e_frame.winfo_exists():
                    all_subs_valid = False
                else:
                    ptask_edit.sub_editors.remove(sub_te)
            if all_subs_valid:
                ptask_edit.e_frame.destroy()

            # Connect to parent
            if new_task.t_parent is not None:
                if tc.get_task_by_id(self.tasks, new_task.t_parent) is not None and new_task.t_id not in tc.get_task_by_id(self.tasks, new_task.t_parent).t_subs:
                    tc.get_task_by_id(self.tasks, new_task.t_parent).t_subs.append(new_task.t_id)

            # Connect to children
            print(f"newtask subs: {new_task.t_subs}")
            for sub_id in new_task.t_subs:
                # If child already had a parent, remove child from parent sublist
                sub_task = tc.get_task_by_id(self.tasks, sub_id)
                if sub_task.t_parent is not None:
                    tc.get_task_by_id(self.tasks, sub_task.t_parent).t_subs.remove(sub_task.t_id)

                # Set child parent to newtask
                tc.get_task_by_id(self.tasks, sub_id).t_parent = new_task.t_id

            # Add newtask if not preexisting, replace if existing
            is_in_tasks = False
            for check_task in self.tasks:
                if check_task.t_id == new_task.t_id:
                    self.tasks[self.tasks.index(check_task)] = new_task
                    is_in_tasks = True
            if not is_in_tasks:
                self.tasks.append(new_task)
                print("added newly created task")


        else:
            ptask_edit.errors.configure(text=input_valid[1])
            ptask_edit.errors.pack()


    def save_task(self):
        """Run recursive save function on all editor frames, return to main display."""
        tb.edit_task = None
        if self.t_editor is not None:
            #Recursive Save
            self.save(self.t_editor)

            #Return to Main Display
            self.edit_frame.pack_forget()
            self.update()

            self.title.pack()
            self.d_range_lbl.pack()
            self.prog_tog.pack()
            self.create_task_btn.pack()
            self.edit_task_btn.pack()
            self.weeklist_frame.pack()
            self.foot.pack()
            self.main_display.pack()

    def delete_recursive(self, dest_edit: te.TaskEdit):
        """Recursively delete all taskedits."""
        for sub_frame in dest_edit.sub_editors:
            self.delete_recursive(sub_frame)

        # Remove task if already existing
        rem_task = tc.get_task_by_id(self.tasks, dest_edit.task_id)

        if rem_task is not None:
            #Set parent and sub connections to none
            if tc.get_task_by_id(self.tasks, rem_task.t_parent) is not None:
                tc.get_task_by_id(self.tasks, rem_task.t_parent).t_subs.remove(rem_task.t_id)

            for sub_id in rem_task.t_subs:
                tc.get_task_by_id(self.tasks, sub_id).t_parent = None

            self.tasks.remove(rem_task)

        #Close e frame
        dest_edit.e_frame.destroy()

    def delete_task(self):
        """Run delete_recursive, return to main disp"""
        self.delete_recursive(self.t_editor)

        # Open Main Disp
        self.edit_frame.pack_forget()

        self.update()
        
        self.title.pack()
        self.d_range_lbl.pack()
        self.prog_tog.pack()
        self.create_task_btn.pack()
        self.edit_task_btn.pack()
        self.weeklist_frame.pack()
        self.foot.pack()
        self.main_display.pack()

    def quit(self):
        """Write new tasklist to json file, close window"""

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

    def toggle_progress(self):
        """Toggle Progress window between visible and hidden."""
        self.show_progress = not self.show_progress
        if self.show_progress:
            self.prog_tog.configure(text="Hide Progress")
            self.t_progress.prog_window.pack()
        else:
            self.prog_tog.configure(text="Show Progress")
            self.t_progress.prog_window.pack_forget()
