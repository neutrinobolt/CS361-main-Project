"""Defines task Data Structure."""

from datetime import date as dt

class Task:
    """ Task object for storing and tracking task data. contains:
    - Task id (int)
    - Task Title (str)
    - Task Due Date (dt.Date)
    - Parent Task (Task or Null)
    - Subtasks (List of Tasks)
    - Priority lvl (int 0-10)
    """
    def __init__(self,
                 t_id:int,
                 title:str,
                 due:dt,
                 tsubs: list[int],
                 priority:int,
                 completed:bool,
                 collaborators: list[str],
                 tparent: int = None
                 ):
        self.t_id = t_id
        self.title = title
        self.due = due
        self.t_parent = tparent
        self.t_subs = tsubs
        self.priority = priority
        self.completed = completed
        self.collaborators = collaborators

        self.source_user: str = None
        self.source_id: int = None

def get_overdue(task_list: list[Task],
                today: dt) ->list[Task]:
    """Return a list of all tasks in input task list
    that are incomplete and overdue."""
    out_list = []
    for task in task_list:
        if not task.completed and task.due < today:
            out_list.append(task)
    return out_list

def get_today(task_list: list[Task],
                today: dt) -> list[Task]:
    """Return a list of all tasks in input task list
    that are incomplete and due today."""
    out_list = []
    for task in task_list:
        if not task.completed and task.due == today:
            out_list.append(task)
    return out_list

def get_task_by_id (task_list: list[Task], task_id: int) -> Task:
    """Given a list of tasks, search list for task with matching id, return task"""
    for l_task in task_list:
        if l_task.t_id == task_id:
            return l_task
    return None

def taskify(in_list: list[dict])->list[Task]:
    """Take an input list of task dictionaries and output
    a list of task objects"""
    out_list = []
    for in_task in in_list:
        out_task = Task(in_task["id"],
                        in_task["title"],
                        dt(in_task["dyear"],
                           in_task["dmonth"],
                           in_task["dday"]),
                        in_task["subtasks"],
                        in_task["priority"],
                        in_task["completed"],
                        in_task["parent"])
        out_task.collaborators = in_task["collaborators"]
        if "source_user" and "source_id" in in_task:
            out_task.source_user = in_task["source_user"]
            out_task.source_id = in_task["source_id"]
        out_list.append(out_task)
    return out_list

def dictify(in_list: list[Task])->list[dict]:
    """Take input list of tasks and transfer to list of dicts"""
    out_list: list[dict] = []
    for task in in_list:
        new_dict = {
            "id": task.t_id,
            "title": task.title,
            "dday": task.due.day,
            "dmonth": task.due.month,
            "dyear": task.due.year,
            "parent": task.t_parent,
            "subtasks": task.t_subs,
            "priority": task.priority,
            "completed": task.completed,
            "collaborators": task.collaborators,
            "source_user": task.source_user,
            "source_id": task.source_id
        }
        out_list.append(new_dict)
    return out_list
