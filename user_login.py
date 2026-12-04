"""Class data for LoginDisplay."""

import tkinter as tk
from datetime import date as dt
import zmq
import tdl_day as td
import tdl_week as tw

class LoginDisplay:
    """LoginDisplay contains two display frames:
    - Login
        - Header
        - New profile button
        - Username Entry
        - Password Entry
        - Login button
        - Quit Button
    - Signup
        - Header
        - back to login button
        - Username Entry
        - Password Entry
        - Confirm Password Entry
        - Signup Button
        - Quit Button"""

    def __init__(self,
                 window: tk.Tk,
                 today: dt,
                 li_socket: zmq.SyncSocket,
                 wf_socket: zmq.SyncSocket,
                 df_socket: zmq.SyncSocket,
                 pt_socket: zmq.SyncSocket,
                 fc_socket: zmq.SyncSocket,
                 ic_socket: zmq.SyncSocket):
        # Initial Variables
        self.window = window
        self.disp_frame = tk.Frame(window)

        self.today = today

        self.li_socket = li_socket
        self.wf_socket = wf_socket
        self.df_socket = df_socket
        self.pt_socket = pt_socket
        self.fc_socket = fc_socket
        self.ic_socket = ic_socket

        self.show_login = True

        # Entry vars (reused for both disps)
        self.un_var = tk.StringVar()
        self.pw_var = tk.StringVar()
        self.pwc_var = tk.StringVar()

        # Login Display
        self.login_disp = tk.Frame(self.disp_frame)
        self.login_disp.pack()

        ## Header
        self.login_head = tk.Frame(self.login_disp)
        self.login_head.pack()

        self.login_title = tk.Label(self.login_head,
                                    text="Welcome to Dewitt! Please Log in.\n" \
                                    "If you are new, Click Create New profile.")
        self.login_title.pack()

        self.li_err_msg = tk.Label(self.login_head)

        ## Goto signup
        self.goto_su = tk.Button(self.login_disp,
                                 text="Create New profile",
                                 command=self.swap_disp)
        self.goto_su.pack()

        ## Uname entry
        self.li_un_frame = tk.Frame(self.login_disp)
        self.li_un_frame.pack()

        self.li_un_lbl = tk.Label(self.li_un_frame,
                                  text="Username: ",
                                  font=('calibre', 10, 'bold'))
        self.li_un_lbl.grid(row=0, column=0)

        self.li_un_ent = tk.Entry(self.li_un_frame,
                                  textvariable=self.un_var)
        self.li_un_ent.grid(row=0, column=1)

        ## Password entry
        self.li_pw_frame = tk.Frame(self.login_disp)
        self.li_pw_frame.pack()

        self.li_pw_lbl = tk.Label(self.li_pw_frame,
                                  text="Password: ",
                                  font=('calibre', 10, 'bold'))
        self.li_pw_lbl.grid(row=0, column=0)

        self.li_pw_ent = tk.Entry(self.li_pw_frame,
                                  textvariable=self.pw_var,
                                  show = "*")
        self.li_pw_ent.grid(row=0, column=1)

        ## Login button
        self.login_btn = tk.Button(self.login_disp,
                                   text="Enter",
                                   command=self.login)
        self.login_btn.pack()

        ## quit button
        self.li_quit_btn = tk.Button(self.login_disp,
                                     text="Close Dewitt",
                                     command=self.quit)
        self.li_quit_btn.pack()

        # Signup Display
        self.signup_disp = tk.Frame(self.disp_frame)

        ## Header
        self.signup_head = tk.Frame(self.signup_disp)
        self.signup_head.pack()

        self.signup_title = tk.Label(self.signup_head,
                                     text="Enter a unique username and password.\n" \
                                     "Passwords must have at least 12 characters.")
        self.signup_title.pack()

        self.su_err_msg = tk.Label(self.signup_head)

        ## Goto login
        self.return_btn = tk.Button(self.signup_disp,
                                    text="Return to signup screen",
                                    command=self.swap_disp)
        self.return_btn.pack()

        ## Uname entry
        self.su_un_frame = tk.Frame(self.signup_disp)
        self.su_un_frame.pack()

        self.su_un_lbl = tk.Label(self.su_un_frame,
                                  text="Username: ",
                                  font=('calibre', 10, 'bold'))
        self.su_un_lbl.grid(row=0, column=0)

        self.su_un_ent = tk.Entry(self.su_un_frame,
                                  textvariable=self.un_var)
        self.su_un_ent.grid(row=0, column=1)

        ## Password entry
        self.su_pw_frame = tk.Frame(self.signup_disp)
        self.su_pw_frame.pack()

        self.su_pw_lbl = tk.Label(self.su_pw_frame,
                                  text="Password: ",
                                  font=('calibre', 10, 'bold'))
        self.su_pw_lbl.grid(row=0, column=0)

        self.su_pw_ent = tk.Entry(self.su_pw_frame,
                                  textvariable=self.pw_var,
                                  show="*")
        self.su_pw_ent.grid(row=0, column=1)

        ## Confirm Password entry
        self.su_pwc_frame = tk.Frame(self.signup_disp)
        self.su_pwc_frame.pack()

        self.su_pwc_lbl = tk.Label(self.su_pwc_frame,
                                   text="Confirm Password: ",
                                   font=('calibre', 10, 'bold'))
        self.su_pwc_lbl.grid(row=0, column=0)

        self.su_pwc_ent = tk.Entry(self.su_pwc_frame,
                                   textvariable=self.pwc_var,
                                   show="*")
        self.su_pwc_ent.grid(row=0, column=1)

        ## signup button
        self.signup_btn = tk.Button(self.signup_disp,
                                    text="Create profile",
                                    command=self.signup)
        self.signup_btn.pack()

        ## quit button
        self.su_quit_btn = tk.Button(self.signup_disp,
                                     text="Close Dewitt",
                                     command=self.quit)
        self.su_quit_btn.pack()

        # The Rest of the App
        self.day_obj: td.Daylist = None
        self.week_obj: tw.WeekList = None

        self.t_progress = tk.Frame(self.window)
        self.p_main = tk.Frame(self.window)
        self.t_editor = tk.Frame(self.window)

        self.main_head = tk.Frame(self.p_main)

        self.show_week_btn = tk.Button(self.main_head)
        self.show_day_btn = tk.Button(self.main_head)

    def show_week(self, day_obj: td.Daylist, week_obj: tw.WeekList):
        """Swap day display for week display"""
        print("Running show_week") #debug
        day_obj.disp_frame.pack_forget()
        week_obj.disp_frame.pack()
        week_obj.tasks = day_obj.tasks
        week_obj.update()

    def show_day(self, day_obj: td.Daylist, week_obj: tw.WeekList):
        """Swap week display for day display"""
        print("Running show_day") #debug
        week_obj.disp_frame.pack_forget()
        day_obj.disp_frame.pack()
        day_obj.tasks = week_obj.tasks
        day_obj.update()

    def swap_disp(self):
        """Change which display is visible."""
        self.show_login = not self.show_login
        self.un_var.set("")
        self.pw_var.set("")
        self.pwc_var.set("")

        if self.show_login:
            self.su_err_msg.configure(text="")
            self.su_err_msg.pack_forget()
            self.signup_disp.pack_forget()
            self.login_disp.pack()
        else:
            self.li_err_msg.configure(text="")
            self.li_err_msg.pack_forget()
            self.login_disp.pack_forget()
            self.signup_disp.pack()

    def login(self):
        """Send Input login info to login ms. If valid, open tasks for username.
        else, clear entries and write error message."""

        # Retrieve entries
        uname_in = self.un_var.get()
        pword_in = self.pw_var.get()

        # Make sure both entries are not empty
        if uname_in == "" or pword_in == "":
            self.un_var.set("")
            self.pw_var.set("")

            self.li_err_msg.configure(text="ERROR: Must enter a username and password.")
            self.li_err_msg.pack()
        else:

            # Send req to login ms
            li_req = {
                "action":"login",
                "username": uname_in,
                "password": pword_in
                    }
            self.li_socket.send_json(li_req)
            li_res = self.li_socket.recv_json()

            if not li_res["success"]:
                print("Displaying error")
                self.un_var.set("")
                self.pw_var.set("")

                self.li_err_msg.configure(text=li_res["error"])
                self.li_err_msg.pack()
            else:
                # Create Main Display
                self.login_disp.pack_forget()

                
                self.main_head.pack()

                #Create day and week objects with username
                self.day_obj = td.Daylist(self.window,
                                        self.p_main,
                                        uname_in,
                                        self.today,
                                        self.t_editor,
                                        self.t_progress,
                                        self.fc_socket,
                                        self.pt_socket,
                                        self.df_socket,
                                        self.ic_socket)
                self.week_obj = tw.WeekList(self.window,
                                        self.p_main,
                                        uname_in,
                                        self.today,
                                        self.t_editor,
                                        self.t_progress,
                                        self.wf_socket,
                                        self.df_socket,
                                        self.pt_socket,
                                        self.fc_socket
                                        )

                # Finish packing Main Disp
                self.show_week_btn.configure(text="Show Week",
                                          command=lambda: self.show_week(self.day_obj, self.week_obj)
                                          )
                self.show_week_btn.grid(row=0, column=0)

                self.show_day_btn.configure(text="Show Day",
                                         command=lambda: self.show_day(self.day_obj, self.week_obj))
                self.show_day_btn.grid(row=0, column=1)

                self.day_obj.update()
                self.day_obj.disp_frame.pack()

                self.t_progress.grid(row=0, column=0)
                self.p_main.grid(row=0, column=1)
                self.t_editor.grid(row=0, column=2)

    def signup(self):
        """Collect entry data. attempt to register new user.
        if successful, return to login screen"""

        # Get entry data
        uname_in = self.un_var.get()
        pword_in = self.pw_var.get()
        pword_confirm = self.pwc_var.get()

        self.un_var.set("")
        self.pw_var.set("")
        self.pwc_var.set("")

        # Make sure password and confirmation match
        if pword_in != pword_confirm:
            self.su_err_msg.configure(text="ERROR: Passwords must match.")
            self.su_err_msg.pack()

        # Make sure there are no empty fields
        elif uname_in == "" or pword_in == "" or pword_confirm == "":
            self.li_err_msg.configure(text="ERROR: Must enter a username and password.")
            self.li_err_msg.pack()

        else:
            # Send register request
            su_req = {
                "action":"register",
                "username":uname_in,
                "password":pword_in
            }
            print("Sending signup request") #debug
            try:
                self.li_socket.send_json(su_req)
                su_res = self.li_socket.recv_json()
            except zmq.Again:
                print("Authentication service timed out")
            print(f"signup response {su_res} received") #debug

            if not su_res["success"]:
                # Display error

                self.su_err_msg.configure(text=su_res["error"])
                self.su_err_msg.pack()

            else:
                # Return to login page  
                self.signup_disp.pack_forget()
                self.login_title.configure(text="Signup Successful! You may now log in " \
                "to your new profile.")
                self.login_disp.pack()


    def quit(self):
        """Destroy window."""
        self.window.destroy()
