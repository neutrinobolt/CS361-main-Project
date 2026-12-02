"""Microservice acts as a server. Input all tasks for a user, then a parent task.
File will return a list of all tasks that are listed in the subtasks list of input 
task."""

import zmq

# Set up server at socket 5656
context = zmq.Context()

socket = context.socket(zmq.REP)
socket.bind("tcp://*:5656")


stay_alive = True
while stay_alive:
    out_list = []
    request = socket.recv_json()

    #Check if ending prgm
    if "end" in request:
        stay_alive = False
        response = {
            "success": True,
            "sublist": None
        }
    # Input validation
    if "u_tasks" not in request or "p_task" not in request:
        response = {
            "success": False,
            "errorcode": 400,
            "errormsg": "ERROR: missing input."
        }
    else:
        u_tasks = request["u_tasks"]
        p_task = request["p_task"]
        if not isinstance(u_tasks, list) or not isinstance(p_task, dict):
            response = {
                "success": False,
                "errorcode": 401,
                "errormsg": "ERROR: invalid input formats."
            }
        elif "subtasks" not in p_task:
            response = {
                "success": False,
                "errorcode": 401,
                "errormsg": "ERROR: invalid input formats."
            }
        else:
            #Find subs
            p_subs = p_task["subtasks"]
            for task in u_tasks:
                bad_tasks = 0
                if "id" not in task:
                    bad_tasks += 1
                elif task["id"] in p_subs:
                    out_list.append(task)
            response = {
                "success": True,
                "sublist": out_list,
                "bad_tasks": bad_tasks
            }
    socket.send_json(response)
