"""Microservice for adding collaboration invitations to users.
Microservice operates on port 5959.

Input format: {
"user_list": list[dict],
"in_task": dict,
"source_user": str,
"dest_user": str
}

successful output format: {
"success": True,
"out_list": list[dict],
"status_code": 200
"error_msg": None
}

failed output format: {
"success": False,
"out_list": list[dict], #same as input userlist
"status_code": int
"error_msg": str
}
"""

import zmq
from pprint import pprint #debug

# Setup socket on port 5959
context = zmq.Context()

ic_socket = context.socket(zmq.REP)
ic_socket.bind("tcp://*:5959")

# Wait for requests
stay_alive = True
while stay_alive:

    ic_res = {
        "success": bool,
        "out_list": list[dict],
        "status_code": int,
        "error_msg": None
    }

    ic_req = ic_socket.recv_json()
    print("Collaborator invite request received.")
    # Check if ending service
    if "end" in ic_req:
        stay_alive = False
        ic_res["success"] = True
        ic_res["out_list"] = []
        ic_res["status_code"] = 201

    # Input validation

    ## Missing input
    elif ("user_list" not in ic_req
    or "in_task" not in ic_req
    or "source_user" not in ic_req
    or "dest_user" not in ic_req):
        ic_res["success"] = False
        ic_res["out_list"] = []
        ic_res["status_code"] = 400
        ic_res["error_msg"] = "ERROR: Missing input."

    ## Invalid input types
    elif ( not isinstance(ic_req["user_list"], list)
          or not isinstance(ic_req["in_task"], dict)
          or not isinstance(ic_req["source_user"], str)
          or not isinstance(ic_req["dest_user"], str)):
        ic_res["success"] = False
        ic_res["out_list"] = [ic_req["user_list"]]
        ic_res["status_code"] = 401
        ic_res["error_msg"] = "ERROR: Invalid input."

    ## More input specification
    elif "id" not in ic_req["in_task"]: # in task need to have an id
        ic_res["success"] = False
        ic_res["out_list"] = [ic_req["user_list"]]
        ic_res["status_code"] = 402
        ic_res["error_msg"] = "ERROR: Invalid input task. Must have an id."
    else:
        ## Make sure source and dest users in user list
        missing_source = True
        missing_dest = True
        dest_user: dict = None
        for user in ic_req["user_list"]:
            if not isinstance(user, dict):
                ic_res["success"] = False
                ic_res["out_list"] = [ic_req["user_list"]]
                ic_res["status_code"] = 402
                ic_res["error_msg"] = "ERROR: Invalid user list. Must contain only dicts."
            elif "uname" not in user:
                ic_res["success"] = False
                ic_res["out_list"] = [ic_req["user_list"]]
                ic_res["status_code"] = 403
                ic_res["error_msg"] = "ERROR: " \
                    f"Invalid user at user_list[{ic_req["user_list"].index(user)}]. "\
                    "Must contain key 'uname'."
            elif user["uname"] == ic_req["source_user"]:
                missing_source = False
            elif user["uname"] == ic_req["dest_user"]:
                missing_dest = False
                dest_user = user
        if missing_dest or missing_source:
            ic_res["success"] = False
            ic_res["out_list"] = [ic_req["user_list"]]
            ic_res["status_code"] = 403
            ic_res["error_msg"] = "ERROR: Missing users. Source or dest user not in user list."
        else:

        # Add invitation to destination
            if "invitations" in dest_user:
                inv_list: list[dict] = dest_user["invitations"]
                print("appending to invitations") #debug
                already_invited = False
                for invite in dest_user["invitations"]:
                    if invite["source_user"] == ic_req["source_user"] and invite["source_id"] == ic_req["in_task"]["id"]:
                        already_invited = True
                if not already_invited:
                    inv_list.append({
                        "source_user": ic_req["source_user"],
                        "source_id": ic_req["in_task"]["id"]
                    })
            else:
                print("Creating new inv list")
                inv_list = [{
                    "source_user": ic_req["source_user"],
                    "source_id": ic_req["in_task"]["id"]
                }]
            dest_user["invitations"] = inv_list

            for user in ic_req["user_list"]:
                if user["uname"] == dest_user["uname"]:
                    user = dest_user
                    print("User:")
                    pprint(user) #debug

            
            ic_res["success"] = True
            ic_res["out_list"] = ic_req["user_list"]
            ic_res["status_code"] = 200

    # Send response
    ic_socket.send_json(ic_res)
