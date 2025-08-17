#!/usr/bin/env python3
'''task_manager.py: Provides my final project from MPCS 50101.'''

__author__ = 'Mitchell DeRidder'

import argparse
import pickle
import os
from datetime import datetime

class Task:
    '''Representation of a task:
        Attributes:
        - created - date
        - completed - date
        - name - string
        - unique id - number
        - priority - int value of 1, 2, or 3; 1 is default
        - due date - date, this is optional
        '''

    uid = 1

    def __init__(self, name, priority=1, due_date=None):
        self.name = name
        self.priority = int(priority)
        self.created = datetime.now()
        self.completed = None
        self.due_date = due_date
        self.uid = Task.uid
        Task.uid += 1

    def get_age(self):
        return (datetime.now() - self.created).days #https://stackoverflow.com/questions/3489183/how-can-i-get-a-human-readable-timezone-name-in-python

    def mark_done(self):
        self.completed = datetime.now()

    def is_complete(self):
        if self.completed: return True
        else: return False

    def match_query(self, words):
        for word in words:
            if word.lower() in self.name.lower():
                return True
        return False
    
class Tasks:
    '''A list of Task Objects'''

    def __init__(self):
        self.tasks = []
        self.pickle_load()

    def pickle_load(self):
        if os.path.exists(".todo.pickle"):  #if there is no todo.pickle, then skip loading.
            with open(".todo.pickle", "rb") as file:
                self.tasks = pickle.load(file)
                if self.tasks:
                    Task.uid = max(t.uid for t in self.tasks) + 1    #Sets the new 'uid' attribute based off the current Task list file read in.

    def pickle_save(self):
        with open(".todo.pickle", "wb") as file:
            pickle.dump(self.tasks, file)

    def add(self, name, priority=1, due_date=None):
        if not isinstance(name, str) or not name or name.isdigit():
            print("There was an error in creating your task. Run 'python task_manager.py -h' for usage instructions.")
            return
        due_date_formatted = self.parse_due_date(due_date)
        task = Task(name, priority, due_date_formatted)
        self.tasks.append(task)
        print(f'Created Task {task.uid}')

    def delete(self, uid):
        for task in self.tasks:
            if task.uid == uid:
                self.tasks.remove(task)
                print(f'Deleted Task {task.uid}')
                return
            
    def list(self):
        print(f"\n{'ID':<4}{'Age':<6}{'Due Date':<12}{'Priority':<10}{'Task'}")
        print("--  ---   --------    -------   ------")
        for task in sorted(self.tasks, key=lambda x: (x.due_date or datetime(9999, 12, 31), x.priority)): #Cannot compare None, so added a arbitrary date in the future for Tasks with no due date.
            if not task.is_complete():
                due_str = task.due_date.strftime('%m/%d/%Y') if task.due_date else 'N/A'
                print(f'{task.uid:<4}{str(task.get_age()) + 'd':<6}{due_str:<12}{task.priority:<10}{task.name}')

    def report(self):
        print(f"\n{'ID':<4}{'Age':<6}{'Due Date':<12}{'Priority':<10}{'Task':<18}{'Created':<32}{'Completed':<32}")
        print("--  ---   --------    -------   ---------         -------------------------       ---------------------")
        for task in sorted(self.tasks, key=lambda x: (x.due_date or datetime(9999, 12, 31), x.priority)):
            due_str = task.due_date.strftime('%m/%d/%Y') if task.due_date else 'N/A'
            if task.completed == None:
                print(f'{task.uid:<4}{str(task.get_age()) + 'd':<6}{due_str:<12}{task.priority:<10}{task.name:<18}{task.created.astimezone().strftime('%a %b %d %H:%M:%S')} {self.convert_timezone(task.created.astimezone().strftime('%Z'))} {task.created.astimezone().strftime('%Y'):<8}{task.completed}') #https://strftime.org/
            else: 
                print(f'{task.uid:<4}{str(task.get_age()) + 'd':<6}{due_str:<12}{task.priority:<10}{task.name:<18}{task.created.astimezone().strftime('%a %b %d %H:%M:%S')} {self.convert_timezone(task.created.astimezone().strftime('%Z'))} {task.created.astimezone().strftime('%Y'):<8}{task.completed.astimezone().strftime('%a %b %d %H:%M:%S')} {self.convert_timezone(task.completed.astimezone().strftime('%Z'))} {task.completed.astimezone().strftime('%Y')}')
    
    def query(self, words):
        print(f"\n{'ID':<4}{'Age':<6}{'Due Date':<12}{'Priority':<10}{'Task'}")
        print("--  ---   --------    -------   ------")
        for task in sorted(self.tasks, key=lambda x: (x.due_date or datetime(9999, 12, 31), x.priority)):
            due_str = task.due_date.strftime('%m/%d/%Y') if task.due_date else 'N/A'
            if not task.is_complete() and task.match_query(words):
                print(f'{task.uid:<4}{str(task.get_age()) + 'd':<6}{due_str:<12}{task.priority:<10}{task.name}')

    def done(self, uid):
        for task in self.tasks:
            if task.uid == uid:
                task.mark_done()
                print(f'Completed task {task.uid}')
                return
        print(f'Task {task.uid} not found.')

    def convert_timezone(self, s):
        '''Helper Function that returns the acronymn for a given timezone'''
        zone = ''
        for c in s:
            if c.isupper():
                zone += c
        return zone
    
    def parse_due_date(self, s):
        '''Helper Function that returns the given due date in a timestamp format'''
        try:
            return datetime.strptime(s, "%m/%d/%Y")
        except (ValueError, TypeError):
            print("Due date format should be mm/dd/yyyy. Example: 12/25/2025")
        return None

def main():

    parser = argparse.ArgumentParser(description='Update your ToDo list.')
    
    parser.add_argument('--add', type=str, required=False, nargs='+', help='a task string to add to your list')
    parser.add_argument('--due', type=str, required=False, help='due date in dd/mm/yyyy format')
    parser.add_argument('--priority', type=int, required=False, default=1, help='priority of a task; default value is 1')
    parser.add_argument('--query', type=str, required=False, nargs='+', help='search terms')
    parser.add_argument('--list', action='store_true', required=False, help='list all tasks that have not been completed')
    parser.add_argument('--done', type=int, required=False, help='mark a task as done')
    parser.add_argument('--delete', type=int, required=False, help='delete a task')
    parser.add_argument('--report', action='store_true', required=False, help='full report')

    args = parser.parse_args()

    manager = Tasks()
    manager.pickle_load()


    if args.add:
        manager.add(' '.join(args.add), args.priority, args.due)
    elif args.done:
        manager.done(args.done)
    elif args.delete:
        manager.delete(args.delete)
    elif args.list:
        manager.list()
    elif args.query:
        manager.query(args.query)
    elif args.report:
        manager.report()
    else:
        parser.print_help()

    manager.pickle_save()

if __name__ == "__main__":
    main()