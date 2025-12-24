# Group members names: Basima Maham, Tahreem Fatima
# Roll Numbers: 261031499, 261042129
# Session: Fall 2025
# Section: C

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont
from scheduler import Process, Scheduler

class SchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OS CPU Scheduler Simulator")
        self.root.geometry("1400x750")
        self.root.configure(bg="#ffc0cb")
        
        self.scheduler = None
        self.current_results = None
        self.time_quantum = 2
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main UI layout"""
        # Title
        title_font = tkFont.Font(family="Arial", size=14, weight="bold")
        title = tk.Label(self.root, text="CPU Scheduling Simulator", 
                        font=title_font, bg="#ffc0cb", fg="#7a5980")
        title.pack(pady=8)
        
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Input (narrower)
        left_frame = ttk.LabelFrame(main_frame, text="Input Processes", padding=8)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=5, pady=5)
        left_frame.pack_propagate(False)
        left_frame.configure(width=250)
        
        self.setup_input_panel(left_frame)
        
        # Right panel - Results (wider)
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.setup_results_panel(right_frame)
    
    def setup_input_panel(self, parent):
        """Setup input panel"""
        # Process input fields
        input_frame = ttk.Frame(parent)
        input_frame.pack(fill=tk.X, pady=3)
        
        ttk.Label(input_frame, text="Process ID:", font=("Arial", 9)).pack(anchor=tk.W)
        self.pid_entry = ttk.Entry(input_frame, width=20)
        self.pid_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(input_frame, text="Arrival Time:", font=("Arial", 9)).pack(anchor=tk.W, pady=(5, 0))
        self.arrival_entry = ttk.Entry(input_frame, width=20)
        self.arrival_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(input_frame, text="Burst Time:", font=("Arial", 9)).pack(anchor=tk.W, pady=(5, 0))
        self.burst_entry = ttk.Entry(input_frame, width=20)
        self.burst_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(input_frame, text="Priority:", font=("Arial", 9)).pack(anchor=tk.W, pady=(5, 0))
        self.priority_entry = ttk.Entry(input_frame, width=20)
        self.priority_entry.insert(0, "0")
        self.priority_entry.pack(fill=tk.X, pady=2)
        
        # Add button
        ttk.Button(input_frame, text="+ Add Process", command=self.add_process).pack(fill=tk.X, pady=8)
        
        # Process list
        ttk.Label(parent, text="Added Processes:", font=("Arial", 9, "bold")).pack(pady=(5, 3))
        
        self.process_listbox = tk.Listbox(parent, height=6, font=("Arial", 8))
        self.process_listbox.pack(fill=tk.BOTH, expand=True, pady=3)
        
        # Clear button
        ttk.Button(parent, text="Clear All", command=self.clear_processes).pack(fill=tk.X, pady=3)
        
        # Algorithm selection
        ttk.Label(parent, text="Algorithm:", font=("Arial", 9, "bold")).pack(pady=(8, 3))
        
        self.algorithm_var = tk.StringVar(value="FCFS")
        algorithms = ["FCFS", "SJF", "SRTF", "Priority", "Round Robin"]
        self.algo_menu = ttk.Combobox(parent, textvariable=self.algorithm_var, 
                                      values=algorithms, state="readonly", width=22, font=("Arial", 9))
        self.algo_menu.pack(fill=tk.X, pady=3)
        
        # Time quantum for RR
        ttk.Label(parent, text="Time Quantum (RR):", font=("Arial", 9)).pack(anchor=tk.W, pady=(5, 0))
        self.quantum_entry = ttk.Entry(parent, width=20)
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(fill=tk.X, pady=3)
        
        # Run button - PROMINENT
        run_btn = tk.Button(parent, text="▶ RUN SIMULATION", command=self.run_simulation,
                           bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
                           padx=10, pady=10, cursor="hand2")
        run_btn.pack(fill=tk.X, pady=10)
    
    def setup_results_panel(self, parent):
        """Setup results display panel"""
        # Top section - Metrics
        top_frame = ttk.Frame(parent)
        top_frame.pack(fill=tk.X, pady=5)
        
        metrics_frame = ttk.LabelFrame(top_frame, text="Performance Metrics", padding=8)
        metrics_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.metrics_text = tk.Text(metrics_frame, height=5, width=40, font=("Courier", 10))
        self.metrics_text.pack(fill=tk.BOTH, expand=True)
        self.metrics_text.config(state=tk.DISABLED)
        
        # Gantt chart with scrollbar
        gantt_frame = ttk.LabelFrame(parent, text="Gantt Chart", padding=8)
        gantt_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        gantt_inner = ttk.Frame(gantt_frame)
        gantt_inner.pack(fill=tk.BOTH, expand=True)
        
        self.gantt_canvas = tk.Canvas(gantt_inner, bg="white", highlightthickness=1, height=100)
        gantt_h_scrollbar = ttk.Scrollbar(gantt_inner, orient=tk.HORIZONTAL, command=self.gantt_canvas.xview)
        self.gantt_canvas.config(xscrollcommand=gantt_h_scrollbar.set)
        
        self.gantt_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        gantt_h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind mouse wheel to canvas
        self.gantt_canvas.bind("<MouseWheel>", self._on_mousewheel_h)
        self.gantt_canvas.bind("<Button-4>", self._on_mousewheel_h)
        self.gantt_canvas.bind("<Button-5>", self._on_mousewheel_h)
        
        # Process details
        details_frame = ttk.LabelFrame(parent, text="Process Details", padding=8)
        details_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Treeview for process details
        columns = ("PID", "Arrival", "Burst", "Start", "End", "Wait", "Turnaround")
        self.details_tree = ttk.Treeview(details_frame, columns=columns, height=4, show="headings")
        
        for col in columns:
            self.details_tree.heading(col, text=col)
            self.details_tree.column(col, width=60)
        
        scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_tree.yview)
        self.details_tree.config(yscroll=scrollbar.set)
        
        self.details_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _on_mousewheel_h(self, event):
        """Handle mousewheel scrolling on Gantt chart (horizontal)"""
        if event.num == 5 or event.delta < 0:
            self.gantt_canvas.xview_scroll(3, "units")
        elif event.num == 4 or event.delta > 0:
            self.gantt_canvas.xview_scroll(-3, "units")
    
    def add_process(self):
        """Add a process to the list"""
        try:
            pid = self.pid_entry.get().strip()
            arrival = int(self.arrival_entry.get())
            burst = int(self.burst_entry.get())
            priority = int(self.priority_entry.get())
            
            if not pid:
                messagebox.showerror("Error", "Process ID cannot be empty")
                return
            
            if arrival < 0 or burst <= 0 or priority < 0:
                messagebox.showerror("Error", "Invalid values. Arrival/Priority >= 0, Burst > 0")
                return
            
            self.process_listbox.insert(tk.END, f"P{pid}|A:{arrival}|B:{burst}|Pr:{priority}")
            
            # Clear entries
            self.pid_entry.delete(0, tk.END)
            self.arrival_entry.delete(0, tk.END)
            self.burst_entry.delete(0, tk.END)
            self.priority_entry.delete(0, tk.END)
            self.priority_entry.insert(0, "0")
            self.pid_entry.focus()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers")
    
    def clear_processes(self):
        """Clear all processes"""
        self.process_listbox.delete(0, tk.END)
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete(1.0, tk.END)
        self.metrics_text.config(state=tk.DISABLED)
        self.gantt_canvas.delete("all")
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)
    
    def run_simulation(self):
        """Run the selected scheduling algorithm"""
        if self.process_listbox.size() == 0:
            messagebox.showerror("Error", "Please add at least one process")
            return
        
        # Parse processes
        processes = []
        try:
            for item in self.process_listbox.get(0, tk.END):
                # Example: "P1|A:0|B:8|Pr:1"
                parts = item.split("|")
                pid = parts[0].replace("P", "").strip()
                arrival = int(parts[1].split(":")[1].strip())
                burst = int(parts[2].split(":")[1].strip())
                priority = int(parts[3].split(":")[1].strip())
                
                processes.append(Process(pid, arrival, burst, priority))
        except (IndexError, ValueError) as e:
            messagebox.showerror("Error", f"Failed to parse processes. Check format.\nDetails: {str(e)}")
            return
        
        # Create scheduler and run
        try:
            self.scheduler = Scheduler(processes)
            algorithm = self.algorithm_var.get()
            
            if algorithm == "FCFS":
                self.current_results = self.scheduler.fcfs()
            elif algorithm == "SJF":
                self.current_results = self.scheduler.sjf()
            elif algorithm == "SRTF":
                self.current_results = self.scheduler.srtf()
            elif algorithm == "Priority":
                self.current_results = self.scheduler.priority_scheduling()
            elif algorithm == "Round Robin":
                try:
                    tq = int(self.quantum_entry.get())
                    if tq <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror("Error", "Time Quantum must be a positive integer")
                    return
                self.current_results = self.scheduler.round_robin(tq)
            
            self.display_results()
            messagebox.showinfo("Success", f"{algorithm} simulation completed!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Simulation failed: {str(e)}\n\nDebug info: {type(e).__name__}")
    
    def display_results(self):
        """Display simulation results"""
        if not self.current_results:
            return
        
        # Calculate schedule length
        timeline = self.current_results['timeline']
        if timeline:
            first_start = min(t[1] for t in timeline)
            last_end = max(t[2] for t in timeline)
            schedule_length = last_end - first_start
        else:
            schedule_length = 0
        
        # Update metrics
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete(1.0, tk.END)
        
        metrics = (
            f"Algorithm: {self.algorithm_var.get()}\n"
            f"Schedule Length (Last End - First Start): {schedule_length} units\n"
            f"Avg Wait Time (ΣWT / n): {self.current_results['avg_wait_time']} units\n"
            f"Avg Turnaround (ΣTT / n): {self.current_results['avg_turnaround_time']} units\n"
            f"CPU Utilization (Total Burst / Total Time): {self.current_results['cpu_utilization']}%\n"
            f"Total Time: {self.current_results['total_time']} units"
        )
        self.metrics_text.insert(1.0, metrics)
        self.metrics_text.config(state=tk.DISABLED)
        
        # Draw Gantt chart
        self.draw_gantt_chart()
        
        # Update process details
        self.update_process_details()
    
    def draw_gantt_chart(self):
        """Draw Gantt chart on canvas - all processes on one row"""
        self.gantt_canvas.delete("all")
        
        timeline = self.current_results['timeline']
        total_time = self.current_results['total_time']
        
        if not timeline or total_time == 0:
            return
        
        # Calculate required canvas width based on total time
        margin = 60
        px_per_unit = 30  # pixels per time unit
        chart_width = total_time * px_per_unit
        canvas_width = margin * 2 + chart_width
        canvas_height = 120
        
        self.gantt_canvas.config(scrollregion=(0, 0, canvas_width, canvas_height))
        
        bar_height = 30
        bar_y1 = 60
        bar_y2 = bar_y1 + bar_height
        
        # Draw timeline
        self.gantt_canvas.create_line(margin, bar_y1 - 20, margin + chart_width, bar_y1 - 20, 
                                      fill="black", width=2)
        
        # Draw time labels and grid
        for i in range(0, total_time + 1):
            x = margin + i * px_per_unit
            self.gantt_canvas.create_line(x, bar_y1 - 25, x, bar_y1 - 15, fill="black")
            self.gantt_canvas.create_text(x, bar_y1 - 35, text=str(i), font=("Arial", 8))
        
        # Colors for processes
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8", 
                 "#F7DC6F", "#BB8FCE", "#85C1E2"]
        color_map = {}
        
        # Draw all process execution segments on one row
        for pid, start, end in timeline:
            if pid not in color_map:
                color_map[pid] = colors[len(color_map) % len(colors)]
            
            x1 = margin + start * px_per_unit
            x2 = margin + end * px_per_unit
            
            self.gantt_canvas.create_rectangle(x1, bar_y1, x2, bar_y2, fill=color_map[pid], 
                                              outline="black", width=2)
            
            # Label with process ID
            if (x2 - x1) > 20:  # Only show label if box is wide enough
                self.gantt_canvas.create_text((x1 + x2) / 2, (bar_y1 + bar_y2) / 2, 
                                             text=f"P{pid}", font=("Arial", 9, "bold"), fill="white")
    
    def update_process_details(self):
        """Update process details table"""
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)
        
        for proc in self.current_results['processes']:
            self.details_tree.insert("", "end", values=(
                proc.pid,
                proc.arrival_time,
                proc.burst_time,
                proc.start_time if proc.start_time is not None else "-",
                proc.end_time if proc.end_time is not None else "-",
                proc.wait_time,
                proc.turnaround_time
            ))

def main():
    root = tk.Tk()
    app = SchedulerGUI(root)
    root.mainloop()

main()