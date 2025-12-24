# Group members names: Basima Maham, Tahreem Fatima
# Roll Numbers: 261031499, 261042129
# Session: Fall 2025
# Section: C

from collections import deque
from typing import List, Dict

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.priority = priority
        self.remaining_time = burst_time
        
        # Metrics
        self.start_time = None
        self.end_time = None
        self.wait_time = 0
        self.turnaround_time = 0
        
    def reset(self):
        """Reset for re-running simulation"""
        self.remaining_time = self.burst_time
        self.start_time = None
        self.end_time = None
        self.wait_time = 0
        self.turnaround_time = 0

class Scheduler:
    def __init__(self, processes: List[Process]):
        self.original_processes = processes
        self.processes = [Process(p.pid, p.arrival_time, p.burst_time, p.priority) 
                         for p in processes]
        self.timeline = []  # [(process_id, start_time, end_time), ...]
        self.current_time = 0
        
    def fcfs(self) -> Dict:
        """First Come First Served"""
        self.reset_simulation()
        self.timeline = []
        ready_queue = deque()
        processes_by_arrival = sorted(self.processes, key=lambda p: p.arrival_time)
        
        idx = 0
        while idx < len(processes_by_arrival) or ready_queue:
            # Add arriving processes
            while idx < len(processes_by_arrival) and processes_by_arrival[idx].arrival_time <= self.current_time:
                ready_queue.append(processes_by_arrival[idx])
                idx += 1
            
            if not ready_queue:
                if idx < len(processes_by_arrival):
                    self.current_time = processes_by_arrival[idx].arrival_time
                continue
            
            # Execute process
            process = ready_queue.popleft()
            process.start_time = self.current_time
            self.current_time += process.burst_time
            process.end_time = self.current_time
            self.timeline.append((process.pid, process.start_time, process.end_time))
            
            process.turnaround_time = process.end_time - process.arrival_time
            process.wait_time = process.turnaround_time - process.burst_time
        
        return self.calculate_metrics()
    
    def sjf(self) -> Dict:
        """Shortest Job First (Non-preemptive)"""
        self.reset_simulation()
        self.timeline = []
        ready_queue = []
        processes_by_arrival = sorted(self.processes, key=lambda p: p.arrival_time)
        
        idx = 0
        while idx < len(processes_by_arrival) or ready_queue:
            # Add arriving processes
            while idx < len(processes_by_arrival) and processes_by_arrival[idx].arrival_time <= self.current_time:
                ready_queue.append(processes_by_arrival[idx])
                idx += 1
            
            if not ready_queue:
                if idx < len(processes_by_arrival):
                    self.current_time = processes_by_arrival[idx].arrival_time
                continue
            
            # Select shortest job
            ready_queue.sort(key=lambda p: p.burst_time)
            process = ready_queue.pop(0)
            process.start_time = self.current_time
            self.current_time += process.burst_time
            process.end_time = self.current_time
            self.timeline.append((process.pid, process.start_time, process.end_time))
            
            process.turnaround_time = process.end_time - process.arrival_time
            process.wait_time = process.turnaround_time - process.burst_time
        
        return self.calculate_metrics()
    
    def srtf(self) -> Dict:
        """Shortest Remaining Time First (Preemptive)"""
        self.reset_simulation()
        self.timeline = []
        ready_queue = []
        processes_by_arrival = sorted(self.processes, key=lambda p: p.arrival_time)
        
        idx = 0
        while idx < len(processes_by_arrival) or ready_queue:
            # Add arriving processes
            while idx < len(processes_by_arrival) and processes_by_arrival[idx].arrival_time <= self.current_time:
                ready_queue.append(processes_by_arrival[idx])
                idx += 1
            
            if not ready_queue:
                if idx < len(processes_by_arrival):
                    self.current_time = processes_by_arrival[idx].arrival_time
                continue
            
            # Select process with shortest remaining time
            ready_queue.sort(key=lambda p: p.remaining_time)
            process = ready_queue.pop(0)
            
            if process.start_time is None:
                process.start_time = self.current_time
            
            # Execute for 1 time unit (preemptive)
            exec_start = self.current_time
            process.remaining_time -= 1
            self.current_time += 1
            self.timeline.append((process.pid, exec_start, self.current_time))
            
            if process.remaining_time > 0:
                ready_queue.append(process)
            else:
                process.end_time = self.current_time
                process.turnaround_time = process.end_time - process.arrival_time
                process.wait_time = process.turnaround_time - process.burst_time
        
        return self.calculate_metrics()
    
    def priority_scheduling(self) -> Dict:
        """Priority Scheduling (Lower number = Higher priority)"""
        self.reset_simulation()
        self.timeline = []
        ready_queue = []
        processes_by_arrival = sorted(self.processes, key=lambda p: p.arrival_time)
        
        idx = 0
        while idx < len(processes_by_arrival) or ready_queue:
            # Add arriving processes
            while idx < len(processes_by_arrival) and processes_by_arrival[idx].arrival_time <= self.current_time:
                ready_queue.append(processes_by_arrival[idx])
                idx += 1
            
            if not ready_queue:
                if idx < len(processes_by_arrival):
                    self.current_time = processes_by_arrival[idx].arrival_time
                continue
            
            # Select highest priority (lowest number)
            ready_queue.sort(key=lambda p: p.priority)
            process = ready_queue.pop(0)
            process.start_time = self.current_time
            self.current_time += process.burst_time
            process.end_time = self.current_time
            self.timeline.append((process.pid, process.start_time, process.end_time))
            
            process.turnaround_time = process.end_time - process.arrival_time
            process.wait_time = process.turnaround_time - process.burst_time
        
        return self.calculate_metrics()
    
    def round_robin(self, time_quantum=2) -> Dict:
        """Round Robin with time quantum"""
        self.reset_simulation()
        self.timeline = []
        ready_queue = deque()
        processes_by_arrival = sorted(self.processes, key=lambda p: p.arrival_time)
        
        idx = 0
        while idx < len(processes_by_arrival) or ready_queue:
            # Add arriving processes
            while idx < len(processes_by_arrival) and processes_by_arrival[idx].arrival_time <= self.current_time:
                ready_queue.append(processes_by_arrival[idx])
                idx += 1
            
            if not ready_queue:
                if idx < len(processes_by_arrival):
                    self.current_time = processes_by_arrival[idx].arrival_time
                continue
            
            # Execute for time quantum
            process = ready_queue.popleft()
            if process.start_time is None:
                process.start_time = self.current_time
            
            exec_start = self.current_time
            exec_time = min(time_quantum, process.remaining_time)
            process.remaining_time -= exec_time
            self.current_time += exec_time
            self.timeline.append((process.pid, exec_start, self.current_time))
            
            if process.remaining_time > 0:
                ready_queue.append(process)
            else:
                process.end_time = self.current_time
                process.turnaround_time = process.end_time - process.arrival_time
                process.wait_time = process.turnaround_time - process.burst_time
        
        return self.calculate_metrics()
    
    def calculate_metrics(self) -> Dict:
        """Calculate scheduling metrics"""
        total_wait = sum(p.wait_time for p in self.processes)
        total_turnaround = sum(p.turnaround_time for p in self.processes)
        avg_wait = total_wait / len(self.processes)
        avg_turnaround = total_turnaround / len(self.processes)
        cpu_utilization = (sum(p.burst_time for p in self.processes) / self.current_time * 100) if self.current_time > 0 else 0
        
        return {
            'timeline': self.timeline,
            'avg_wait_time': round(avg_wait, 2),
            'avg_turnaround_time': round(avg_turnaround, 2),
            'cpu_utilization': round(cpu_utilization, 2),
            'total_time': self.current_time,
            'processes': self.processes
        }
    
    def reset_simulation(self):
        """Reset processes for new simulation"""
        self.current_time = 0
        for i, p in enumerate(self.processes):
            self.processes[i] = Process(p.pid, p.arrival_time, p.burst_time, p.priority)