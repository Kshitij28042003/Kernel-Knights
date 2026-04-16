#!/usr/bin/env python3
"""
kernel_knights_v5.py

Kernel Knights v5 — The Ultimate OS Simulator

Features:
1. CPU SCHEDULER (Preserved from v3):
   - Benchmarking Leaderboard (Ranks algorithms by efficiency).
   - Detailed Gantt Visualizer with Timeline and Utilization graphs.
   - Run FCFS, SJF, SRTF, Priority, and RR simultaneously.

2. MEMORY MANAGER (Improved v4):
   - Visual Page Replacement (FIFO, LRU, Optimal).
   - Hit/Fault Heatmap Grid.
   - Step-by-Step Decision Log (Narrates the logic).
   - Belady's Anomaly Analyzer (Graph).

Run:
    python kernel_knights_v5.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from collections import deque
import csv
import math
import copy

# ==========================================
# PART 1: ALGORITHMS (CPU & MEMORY)
# ==========================================

# --- CPU Logic ---
def fcfs(processes):
    procs = sorted(processes, key=lambda p: (p['arrival']))
    time = 0; gantt = []
    for p in procs:
        start = max(time, p['arrival'])
        end = start + p['burst']
        gantt.append((p['pid'], start, end))
        time = end
    return gantt

def sjf_nonpreemptive(processes):
    procs = sorted(processes, key=lambda p: (p['arrival']))
    time = 0; completed = set(); n = len(procs); gantt = []
    while len(completed) < n:
        avail = [p for p in procs if p['arrival'] <= time and p['pid'] not in completed]
        if not avail:
            rem = [p['arrival'] for p in procs if p['pid'] not in completed]
            if not rem: break
            time = min(rem); continue
        chosen = min(avail, key=lambda p: (p['burst'], p['arrival']))
        start = time; end = time + chosen['burst']
        gantt.append((chosen['pid'], start, end))
        time = end; completed.add(chosen['pid'])
    return gantt

def srtf_preemptive(processes):
    procs = [{**p, 'remaining': p['burst']} for p in processes]
    n = len(processes); time = 0; gantt = []; completed = 0
    while completed < n:
        candidates = [p for p in procs if p['arrival'] <= time and p['remaining'] > 0]
        if not candidates:
            future = [p['arrival'] for p in procs if p['remaining'] > 0 and p['arrival'] > time]
            if not future: break
            time = min(future); continue
        chosen = min(candidates, key=lambda p: (p['remaining'], p['arrival']))
        start = time; time += 1; chosen['remaining'] -= 1; end = time
        if gantt and gantt[-1][0] == chosen['pid'] and gantt[-1][2] == start:
            prev = gantt[-1]; gantt[-1] = (prev[0], prev[1], end)
        else:
            gantt.append((chosen['pid'], start, end))
        if chosen['remaining'] == 0: completed += 1
    return gantt

def priority_nonpreemptive(processes):
    procs = sorted(processes, key=lambda p: (p['arrival']))
    time = 0; gantt = []; completed = set(); n = len(procs)
    while len(completed) < n:
        avail = [p for p in procs if p['arrival'] <= time and p['pid'] not in completed]
        if not avail:
            rem = [p['arrival'] for p in procs if p['pid'] not in completed]
            if not rem: break
            time = min(rem); continue
        chosen = min(avail, key=lambda p: (p['priority'] if p['priority'] is not None else 9999, p['arrival']))
        start = time; end = start + chosen['burst']
        gantt.append((chosen['pid'], start, end))
        time = end; completed.add(chosen['pid'])
    return gantt

def round_robin(processes, quantum):
    procs = {p['pid']: {'burst': p['burst'], 'arrival': p['arrival'], 'remaining': p['burst']} for p in processes}
    arrival_map = {p['pid']: p['arrival'] for p in processes}
    all_pids = [p['pid'] for p in processes] # Keep original order for tie-breaking stability if needed
    time = 0; gantt = []; ready = deque()
    
    # Sort initial arrivals
    initial = [p['pid'] for p in processes if p['arrival'] == 0]
    initial.sort(key=lambda x: all_pids.index(x))
    for pid in initial: ready.append(pid)
    
    if not ready:
        next_arr = min(arrival_map.values())
        time = next_arr
        first_batch = [p['pid'] for p in processes if p['arrival'] == time]
        first_batch.sort(key=lambda x: all_pids.index(x))
        for pid in first_batch: ready.append(pid)

    while True:
        if not ready:
            unfinished = [pid for pid in all_pids if procs[pid]['remaining'] > 0]
            if not unfinished: break
            next_arr = min([arrival_map[pid] for pid in unfinished if arrival_map[pid] > time])
            time = next_arr
            new_arr = [pid for pid in all_pids if arrival_map[pid] == time]
            new_arr.sort(key=lambda x: all_pids.index(x))
            for pid in new_arr: ready.append(pid)
            continue
            
        pid = ready.popleft()
        run = min(quantum, procs[pid]['remaining'])
        start = time; end = time + run
        time = end; procs[pid]['remaining'] -= run
        gantt.append((pid, start, end))

        # Check for new arrivals
        candidates = []
        for p_chk in processes:
             if p_chk['pid'] != pid and procs[p_chk['pid']]['remaining'] > 0:
                 arr = p_chk['arrival']
                 if start < arr <= time and p_chk['pid'] not in ready:
                        candidates.append(p_chk['pid'])
        candidates.sort(key=lambda x: arrival_map[x])
        for c in candidates: ready.append(c)
            
        if procs[pid]['remaining'] > 0: ready.append(pid)
        if not ready and all(procs[p]['remaining'] == 0 for p in all_pids): break

    # Merge
    merged = []
    if gantt:
        curr_pid, curr_start, curr_end = gantt[0]
        for i in range(1, len(gantt)):
            next_pid, next_start, next_end = gantt[i]
            if next_pid == curr_pid and next_start == curr_end: curr_end = next_end
            else:
                merged.append((curr_pid, curr_start, curr_end))
                curr_pid, curr_start, curr_end = next_pid, next_start, next_end
        merged.append((curr_pid, curr_start, curr_end))
    return merged

def compute_metrics(gantt, processes):
    completion = {}
    for pid, s, e in gantt: completion[pid] = max(completion.get(pid, 0), e)
    
    burst_map = {p['pid']: p['burst'] for p in processes}
    arr_map = {p['pid']: p['arrival'] for p in processes}
    
    tat = {}; wt = {}
    total_wt = 0; total_tat = 0
    for pid in burst_map:
        if pid in completion:
            t = completion[pid] - arr_map[pid]
            w = t - burst_map[pid]
            tat[pid] = t; wt[pid] = w
            total_wt += w; total_tat += t
            
    n = len(processes)
    return {'avg_waiting': total_wt/n, 'avg_turnaround': total_tat/n, 'waiting': wt, 'turnaround': tat}

def compute_cpu_busy_timeline(gantt, max_time):
    busy = [0] * (max_time + 1)
    for pid, s, e in gantt:
        for t in range(int(s), int(e)):
            if t <= max_time: busy[t] = 1
    return busy

# --- Memory Logic ---
def run_page_replacement(pages, capacity, algo):
    # Returns: history (list of snapshots), faults, hits, logs (list of strings)
    frames = [] # List of pages currently in frames
    history = [] # (frames_snapshot, status_bool, page_val)
    logs = []
    faults = 0; hits = 0
    
    # For LRU/Optimal tracking
    access_time = {} # For LRU: page -> last_seen_index
    
    for i, page in enumerate(pages):
        status = "Fault"
        snapshot = []
        action_log = ""
        
        if page in frames:
            hits += 1
            status = "Hit"
            action_log = f"Step {i+1}: Page {page} is already in memory."
            # LRU Update
            if algo == "LRU":
                frames.remove(page); frames.append(page) # Move to end
            # FIFO/OPT don't change order on hit usually, or handled differently
        else:
            faults += 1
            if len(frames) < capacity:
                frames.append(page)
                action_log = f"Step {i+1}: Page {page} loaded into empty frame."
            else:
                victim = -1
                if algo == "FIFO":
                    victim = frames.pop(0)
                    frames.append(page)
                    action_log = f"Step {i+1}: Page {page} replaces {victim} (Oldest/FIFO)."
                elif algo == "LRU":
                    # In our list implementation, index 0 is LRU because we move hits to end
                    victim = frames.pop(0) 
                    frames.append(page)
                    action_log = f"Step {i+1}: Page {page} replaces {victim} (Least Recently Used)."
                elif algo == "OPT":
                    # Look ahead
                    furthest = -1; victim_idx = -1
                    for idx, f_page in enumerate(frames):
                        try:
                            next_use = pages[i+1:].index(f_page)
                        except ValueError:
                            next_use = float('inf')
                        if next_use > furthest:
                            furthest = next_use; victim_idx = idx
                    victim = frames[victim_idx]
                    frames[victim_idx] = page
                    action_log = f"Step {i+1}: Page {page} replaces {victim} (Not used for longest time)."
        
        # Snapshot needs to be a copy
        history.append((list(frames), status == "Hit", page))
        logs.append(action_log)
        
    return history, faults, hits, logs

# ==========================================
# GUI APPLICATION
# ==========================================

class KernelKnightsGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kernel Knights v5 — OS Simulator")
        self.geometry("1350x850")
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Styles and Themes
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.dark_mode = False
        
        # --- Main Layout ---
        # Sidebar (Left) vs Content (Right)
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.sidebar = ttk.Frame(main_container, width=320, relief=tk.RIDGE)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.content_area = ttk.Frame(main_container)
        self.content_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # --- Sidebar Content ---
        self.create_sidebar_widgets()
        
        # --- Content Area (Modes) ---
        # We use a frame swapping mechanism or a Notebook. 
        # Since CPU has its own notebook, let's make the root content a frame that swaps.
        self.frame_cpu = ttk.Frame(self.content_area)
        self.frame_mem = ttk.Frame(self.content_area)
        
        # Initialize the two views
        self.setup_cpu_view()
        self.setup_memory_view()
        
        # Default View
        self.mode_var.set("CPU Scheduler")
        self.toggle_mode()

    def create_sidebar_widgets(self):
        # 1. Title / Logo area
        lbl_title = tk.Label(self.sidebar, text="KERNEL KNIGHTS", font=("Impact", 18), fg="#444")
        lbl_title.pack(pady=(15, 20))
        
        # 2. Mode Switcher
        lbl_mode = ttk.Label(self.sidebar, text="Select Simulator Mode:", font=("Arial", 10, "bold"))
        lbl_mode.pack(fill=tk.X, padx=10)
        
        self.mode_var = tk.StringVar(value="CPU Scheduler")
        modes = ["CPU Scheduler", "Memory Management"]
        self.cb_mode = ttk.Combobox(self.sidebar, textvariable=self.mode_var, values=modes, state="readonly", font=("Arial", 11))
        self.cb_mode.pack(fill=tk.X, padx=10, pady=5)
        self.cb_mode.bind("<<ComboboxSelected>>", self.toggle_mode)
        
        ttk.Separator(self.sidebar, orient='horizontal').pack(fill=tk.X, pady=15)
        
        # 3. Dynamic Inputs Container
        self.input_container = ttk.Frame(self.sidebar)
        self.input_container.pack(fill=tk.BOTH, expand=True, padx=5)
        
        # --- CPU Inputs Frame ---
        self.grp_cpu = ttk.LabelFrame(self.input_container, text="Process Configuration")
        
        ttk.Label(self.grp_cpu, text="PIDs (e.g. P1 P2):").pack(anchor='w', padx=5)
        self.e_pids = ttk.Entry(self.grp_cpu); self.e_pids.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_cpu, text="Burst Times:").pack(anchor='w', padx=5)
        self.e_bursts = ttk.Entry(self.grp_cpu); self.e_bursts.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_cpu, text="Arrival Times:").pack(anchor='w', padx=5)
        self.e_arrivals = ttk.Entry(self.grp_cpu); self.e_arrivals.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_cpu, text="Priorities:").pack(anchor='w', padx=5)
        self.e_pri = ttk.Entry(self.grp_cpu); self.e_pri.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_cpu, text="RR Quantum:").pack(anchor='w', padx=5)
        self.e_quant = ttk.Entry(self.grp_cpu); self.e_quant.insert(0, "2"); self.e_quant.pack(fill=tk.X, padx=5, pady=2)
        
        self.btn_cpu_run = tk.Button(self.grp_cpu, text="▶ RUN BENCHMARK", bg="#2ca02c", fg="white", font=("Arial", 10, "bold"), command=self.run_cpu_benchmark)
        self.btn_cpu_run.pack(fill=tk.X, padx=5, pady=15)
        
        self.btn_cpu_sample = ttk.Button(self.grp_cpu, text="Load Sample Data", command=self.load_cpu_sample)
        self.btn_cpu_sample.pack(fill=tk.X, padx=5, pady=2)

        # --- Memory Inputs Frame ---
        self.grp_mem = ttk.LabelFrame(self.input_container, text="Page Config")
        
        ttk.Label(self.grp_mem, text="Reference String:").pack(anchor='w', padx=5)
        self.e_pages = ttk.Entry(self.grp_mem); self.e_pages.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_mem, text="Frame Capacity:").pack(anchor='w', padx=5)
        self.e_frames = ttk.Entry(self.grp_mem); self.e_frames.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.grp_mem, text="Algorithm:").pack(anchor='w', padx=5, pady=(10,0))
        self.mem_algo_var = tk.StringVar(value="LRU")
        ttk.Radiobutton(self.grp_mem, text="FIFO", variable=self.mem_algo_var, value="FIFO").pack(anchor='w', padx=15)
        ttk.Radiobutton(self.grp_mem, text="LRU", variable=self.mem_algo_var, value="LRU").pack(anchor='w', padx=15)
        ttk.Radiobutton(self.grp_mem, text="Optimal", variable=self.mem_algo_var, value="OPT").pack(anchor='w', padx=15)
        
        self.btn_mem_run = tk.Button(self.grp_mem, text="▶ SIMULATE MEMORY", bg="#1f77b4", fg="white", font=("Arial", 10, "bold"), command=self.run_mem_sim)
        self.btn_mem_run.pack(fill=tk.X, padx=5, pady=15)
        
        self.btn_mem_belady = ttk.Button(self.grp_mem, text="📈 Analyze (Belady's Graph)", command=self.show_belady_graph)
        self.btn_mem_belady.pack(fill=tk.X, padx=5, pady=5)
        
        self.btn_mem_sample = ttk.Button(self.grp_mem, text="Load Sample Data", command=self.load_mem_sample)
        self.btn_mem_sample.pack(fill=tk.X, padx=5, pady=2)

        # Bottom Sidebar
        self.dark_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.sidebar, text="Dark Mode", variable=self.dark_var, command=self.toggle_dark_mode).pack(side=tk.BOTTOM, anchor='w', padx=10, pady=10)

    def toggle_mode(self, event=None):
        mode = self.mode_var.get()
        if mode == "CPU Scheduler":
            self.grp_mem.pack_forget()
            self.grp_cpu.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.frame_mem.pack_forget()
            self.frame_cpu.pack(fill=tk.BOTH, expand=True)
            if not self.e_pids.get(): self.load_cpu_sample()
        else:
            self.grp_cpu.pack_forget()
            self.grp_mem.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.frame_cpu.pack_forget()
            self.frame_mem.pack(fill=tk.BOTH, expand=True)
            if not self.e_pages.get(): self.load_mem_sample()

    # ==========================
    # CPU VIEW SETUP (From v3)
    # ==========================
    def setup_cpu_view(self):
        self.nb_cpu = ttk.Notebook(self.frame_cpu)
        self.nb_cpu.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Leaderboard
        self.tab_cpu_lead = ttk.Frame(self.nb_cpu)
        self.nb_cpu.add(self.tab_cpu_lead, text="📊 Benchmark Leaderboard")
        
        split = ttk.Frame(self.tab_cpu_lead)
        split.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left: Tree
        self.tree_cpu = ttk.Treeview(split, columns=("Rank", "Algo", "Wait", "Turn"), show='headings', height=10)
        self.tree_cpu.heading("Rank", text="#"); self.tree_cpu.column("Rank", width=30)
        self.tree_cpu.heading("Algo", text="Algorithm")
        self.tree_cpu.heading("Wait", text="Avg Wait")
        self.tree_cpu.heading("Turn", text="Avg Turnaround")
        self.tree_cpu.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Right: Chart
        self.fig_cpu_comp, self.ax_cpu_comp = plt.subplots(figsize=(4, 4))
        self.can_cpu_comp = FigureCanvasTkAgg(self.fig_cpu_comp, split)
        self.can_cpu_comp.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Tab 2: Visualizer
        self.tab_cpu_vis = ttk.Frame(self.nb_cpu)
        self.nb_cpu.add(self.tab_cpu_vis, text="📈 Detailed Visualizer")
        
        top = ttk.Frame(self.tab_cpu_vis)
        top.pack(fill=tk.X, pady=5)
        ttk.Label(top, text="Algorithm: ").pack(side=tk.LEFT)
        self.cb_cpu_algo = ttk.Combobox(top, state="readonly", width=30)
        self.cb_cpu_algo.pack(side=tk.LEFT, padx=5)
        self.cb_cpu_algo.bind("<<ComboboxSelected>>", self.on_cpu_algo_change)
        
        self.fig_gantt, (self.ax_gantt, self.ax_util) = plt.subplots(2, 1, figsize=(8, 5), height_ratios=[3,1])
        self.can_gantt = FigureCanvasTkAgg(self.fig_gantt, self.tab_cpu_vis)
        self.can_gantt.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.cpu_results = {} # Cache results

    # ==========================
    # MEMORY VIEW SETUP (Improved v4)
    # ==========================
    def setup_memory_view(self):
        # Top: Log/Stats, Bottom: Grid
        # Actually better: Top Grid, Bottom Log
        
        paned = ttk.PanedWindow(self.frame_mem, orient=tk.VERTICAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top: Visualization
        self.frame_mem_viz = ttk.Frame(paned)
        paned.add(self.frame_mem_viz, weight=3)
        
        self.fig_mem, (self.ax_mem_grid, self.ax_mem_pie) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={'width_ratios':[3,1]})
        self.can_mem = FigureCanvasTkAgg(self.fig_mem, self.frame_mem_viz)
        self.can_mem.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Bottom: Log
        self.frame_mem_log = ttk.LabelFrame(paned, text="Step-by-Step Decision Log")
        paned.add(self.frame_mem_log, weight=1)
        
        self.txt_mem_log = tk.Text(self.frame_mem_log, height=8, font=("Consolas", 9))
        self.txt_mem_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scr = ttk.Scrollbar(self.frame_mem_log, command=self.txt_mem_log.yview)
        scr.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_mem_log['yscrollcommand'] = scr.set

    # ==========================
    # LOGIC: CPU
    # ==========================
    def load_cpu_sample(self):
        self.e_pids.delete(0, tk.END); self.e_pids.insert(0, "P1 P2 P3 P4")
        self.e_bursts.delete(0, tk.END); self.e_bursts.insert(0, "5 3 8 6")
        self.e_arrivals.delete(0, tk.END); self.e_arrivals.insert(0, "0 1 2 3")
        self.e_pri.delete(0, tk.END); self.e_pri.insert(0, "2 1 3 2")

    def run_cpu_benchmark(self):
        try:
            pids = self.e_pids.get().split()
            bursts = list(map(int, self.e_bursts.get().split()))
            if len(pids) != len(bursts): raise ValueError("PID and Burst count mismatch")
            arrs = self.e_arrivals.get().split()
            arrs = list(map(int, arrs)) if arrs else [0]*len(pids)
            pris = self.e_pri.get().split()
            pris = list(map(int, pris)) if pris else [0]*len(pids)
            procs = [{'pid':p, 'burst':b, 'arrival':a, 'priority':pr} for p,b,a,pr in zip(pids, bursts, arrs, pris)]
            q = int(self.e_quant.get())
        except Exception as e:
            messagebox.showerror("Input Error", str(e)); return

        algos = {
            'FCFS': fcfs, 'SJF': sjf_nonpreemptive, 'SRTF': srtf_preemptive,
            'Priority': priority_nonpreemptive, f'RR (Q={q})': lambda p: round_robin(p, q)
        }
        
        self.cpu_results = {}
        best_wt = float('inf'); best_algo = ""
        
        # 1. Compute All
        for name, func in algos.items():
            g = func(copy.deepcopy(procs))
            m = compute_metrics(g, procs)
            self.cpu_results[name] = {'gantt': g, 'metrics': m}
            if m['avg_waiting'] < best_wt:
                best_wt = m['avg_waiting']; best_algo = name
        
        # 2. Update Leaderboard
        self.tree_cpu.delete(*self.tree_cpu.get_children())
        sorted_res = sorted(self.cpu_results.items(), key=lambda x: x[1]['metrics']['avg_waiting'])
        
        names = []; wts = []; tats = []
        for i, (name, data) in enumerate(sorted_res, 1):
            m = data['metrics']
            tag = 'winner' if name == best_algo else ''
            self.tree_cpu.insert('', 'end', values=(i, name, f"{m['avg_waiting']:.2f}", f"{m['avg_turnaround']:.2f}"), tags=(tag,))
            names.append(name.split()[0])
            wts.append(m['avg_waiting'])
            tats.append(m['avg_turnaround'])
            
        self.tree_cpu.tag_configure('winner', background='#dff0d8')
        
        # 3. Chart
        self.ax_cpu_comp.clear()
        x = range(len(names)); width = 0.35
        self.ax_cpu_comp.bar([i-width/2 for i in x], wts, width, label='Wait')
        self.ax_cpu_comp.bar([i+width/2 for i in x], tats, width, label='Turnaround')
        self.ax_cpu_comp.legend()
        self.ax_cpu_comp.set_xticks(x); self.ax_cpu_comp.set_xticklabels(names)
        self.can_cpu_comp.draw()
        
        # 4. Setup Visualizer
        self.cb_cpu_algo['values'] = list(self.cpu_results.keys())
        self.cb_cpu_algo.set(best_algo)
        self.draw_cpu_gantt(best_algo)
        self.nb_cpu.select(0) # Show leaderboard first

    def on_cpu_algo_change(self, event):
        self.draw_cpu_gantt(self.cb_cpu_algo.get())

    def draw_cpu_gantt(self, algo_name):
        if algo_name not in self.cpu_results: return
        data = self.cpu_results[algo_name]
        gantt = data['gantt']
        
        self.ax_gantt.clear(); self.ax_util.clear()
        
        unique = list(dict.fromkeys(pid for pid,_,_ in gantt))
        pid_y = {pid: i for i, pid in enumerate(unique)}
        cmap = plt.cm.get_cmap('tab10')
        
        max_t = 0
        for pid, s, e in gantt:
            max_t = max(max_t, e)
            self.ax_gantt.barh(pid_y[pid], e-s, left=s, height=0.6, color=cmap(pid_y[pid]%10), edgecolor='k')
            self.ax_gantt.text(s+(e-s)/2, pid_y[pid], pid, ha='center', va='center', color='white', fontsize=9, fontweight='bold')
            
        self.ax_gantt.set_yticks(list(pid_y.values()))
        self.ax_gantt.set_yticklabels(list(pid_y.keys()))
        self.ax_gantt.set_title(f"Gantt Chart: {algo_name}")
        self.ax_gantt.grid(axis='x', linestyle='--', alpha=0.3)
        
        # Utilization
        busy = compute_cpu_busy_timeline(gantt, int(max_t))
        self.ax_util.fill_between(range(len(busy)), busy, step='post', alpha=0.4, color='green')
        self.ax_util.set_ylim(0, 1.1); self.ax_util.set_yticks([])
        self.ax_util.set_ylabel("Busy")
        
        self.fig_gantt.tight_layout()
        self.can_gantt.draw()

    # ==========================
    # LOGIC: MEMORY
    # ==========================
    def load_mem_sample(self):
        self.e_pages.delete(0, tk.END); self.e_pages.insert(0, "7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1")
        self.e_frames.delete(0, tk.END); self.e_frames.insert(0, "3")

    def run_mem_sim(self):
        try:
            pages = list(map(int, self.e_pages.get().split()))
            cap = int(self.e_frames.get())
            algo = self.mem_algo_var.get()
        except: messagebox.showerror("Error", "Invalid Memory Inputs"); return
        
        history, faults, hits, logs = run_page_replacement(pages, cap, algo)
        
        # Update Log
        self.txt_mem_log.delete('1.0', tk.END)
        self.txt_mem_log.insert(tk.END, f"Algorithm: {algo} | Frames: {cap}\n" + "-"*40 + "\n")
        self.txt_mem_log.insert(tk.END, "\n".join(logs))
        self.txt_mem_log.insert(tk.END, f"\n\nTotal Faults: {faults} | Total Hits: {hits}\nHit Ratio: {hits/len(pages):.2%}")
        
        # Draw Grid
        self.ax_mem_grid.clear()
        steps = len(pages)
        self.ax_mem_grid.set_xlim(0, steps)
        self.ax_mem_grid.set_ylim(0, cap+1)
        
        # Custom Colors
        c_hit = "#a8f0a8" # Greenish
        c_fault = "#ffcccb" # Reddish
        
        for i, (frames, is_hit, page) in enumerate(history):
            # Column BG
            col = c_hit if is_hit else c_fault
            self.ax_mem_grid.add_patch(mpatches.Rectangle((i, 0), 1, cap, color=col, alpha=0.5))
            
            # Input Page Header
            self.ax_mem_grid.text(i+0.5, cap+0.5, str(page), ha='center', va='center', fontweight='bold')
            self.ax_mem_grid.add_patch(mpatches.Rectangle((i, cap), 1, 1, fill=False, edgecolor='#666'))
            
            # Frame Content
            for f_idx, val in enumerate(frames):
                self.ax_mem_grid.text(i+0.5, f_idx+0.5, str(val), ha='center', va='center')
                self.ax_mem_grid.add_patch(mpatches.Rectangle((i, f_idx), 1, 1, fill=False, edgecolor='#999'))
                
        self.ax_mem_grid.set_yticks([i+0.5 for i in range(cap)] + [cap+0.5])
        self.ax_mem_grid.set_yticklabels([f"Frame {i}" for i in range(cap)] + ["Input"])
        self.ax_mem_grid.set_xticks([i+0.5 for i in range(steps)])
        self.ax_mem_grid.set_xticklabels(range(1, steps+1), fontsize=7)
        self.ax_mem_grid.set_title(f"Memory State Map ({algo})")
        
        # Draw Pie
        self.ax_mem_pie.clear()
        self.ax_mem_pie.pie([hits, faults], labels=['Hits', 'Faults'], colors=['#2ca02c', '#d62728'], autopct='%1.1f%%', startangle=90)
        self.ax_mem_pie.set_title("Performance")
        
        self.can_mem.draw()

    def show_belady_graph(self):
        try:
            pages = list(map(int, self.e_pages.get().split()))
        except: return
        
        top = tk.Toplevel(self)
        top.title("Belady's Anomaly / Frame Sensitivity")
        top.geometry("600x400")
        
        fig, ax = plt.subplots()
        can = FigureCanvasTkAgg(fig, top)
        can.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        x = range(1, 8) # Test 1 to 7 frames
        y_fifo = []; y_lru = []; y_opt = []
        
        for f in x:
            _, fa_fifo, _, _ = run_page_replacement(pages, f, "FIFO")
            _, fa_lru, _, _ = run_page_replacement(pages, f, "LRU")
            _, fa_opt, _, _ = run_page_replacement(pages, f, "OPT")
            y_fifo.append(fa_fifo); y_lru.append(fa_lru); y_opt.append(fa_opt)
            
        ax.plot(x, y_fifo, marker='o', label='FIFO', linestyle='--')
        ax.plot(x, y_lru, marker='s', label='LRU')
        ax.plot(x, y_opt, marker='^', label='OPT')
        ax.set_xlabel("Number of Frames"); ax.set_ylabel("Page Faults")
        ax.legend(); ax.grid(True)
        can.draw()

    def toggle_dark_mode(self):
        self.dark_mode = self.dark_var.get()
        # Simple theme switch
        bg = "#222" if self.dark_mode else "#f0f0f0"
        fg = "white" if self.dark_mode else "black"
        self.configure(bg=bg)
        # Re-draw charts if needed for full dark theme integration (omitted for brevity)

    def on_close(self):
        self.quit()
        self.destroy()

if __name__ == "__main__":
    app = KernelKnightsGUI()
    app.mainloop()