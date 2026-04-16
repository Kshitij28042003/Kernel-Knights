Kernel Knights v5 — The Ultimate OS Simulator

Kernel Knights v5 is a comprehensive Operating System simulator designed to visualize and benchmark core system algorithms. It provides an interactive laboratory environment to explore CPU scheduling efficiency and memory page replacement strategies through real-time graphical feedback.

🚀 Key Features

1. CPU Scheduler

Benchmarking Leaderboard: Simultaneously runs FCFS, SJF, SRTF, Priority, and Round Robin (RR), ranking them by Average Waiting and Turnaround times.

Dynamic Gantt Visualizer: High-resolution Gantt charts with process-specific color coding and a secondary CPU utilization timeline.

Preemptive & Non-Preemptive Support: Robust logic for complex algorithms like Shortest Remaining Time First (SRTF) and Round Robin with adjustable time quanta.

2. Memory Management Unit (MMU)

Page Replacement Simulation: Visual comparison of FIFO, LRU, and Optimal strategies.

State Mapping (Heatmap): A grid-based visualization of memory frame history, highlighting page hits and faults over time.

Belady's Anomaly Analyzer: A built-in diagnostic tool that graphs page faults against increasing frame capacity to demonstrate theoretical OS anomalies.

Logic Narrator: A step-by-step decision log explaining the internal logic behind every page swap or hit.

🛠️ Tech Stack

Core: Python 3.11+

GUI Framework: Tkinter (using 'clam' theme)

Data Visualization: Matplotlib (TkAgg Backend)

Algorithms: Custom algorithmic implementations for process states and memory frame tracking.

⚙️ Installation & Setup

Kernel Knights is cross-platform and runs on Linux, Windows, and macOS.

1. Prerequisites

Ensure you have Python installed. Install the required visualization library using pip:

pip install matplotlib


2. Clone the Repository

git clone [https://github.com/Kshitij28042003/Kernel-Knights.git](https://github.com/Kshitij28042003/Kernel-Knights.git)
cd Kernel-Knights


3. Run the Application

python3 src/kernel_knights_v5.py


📊 Usage Guide

CPU Benchmarking

Enter PIDs, Burst Times, and Arrival Times in the sidebar.

Define a Time Quantum for Round Robin.

Click RUN BENCHMARK to generate the leaderboard and view the Gantt charts.

Memory Simulation

Input a page reference string (e.g., 7 0 1 2 0 3 0 4).

Set the physical frame capacity.

Select an algorithm and click SIMULATE MEMORY to view the heatmap and hit ratio.

Click Analyze (Belady's Graph) to see how performance scales with memory size.

🛡️ License

This project was developed for academic and research purposes in Operating System design.

Developed by Kshitij - OS & Systems Research Portfolio
