# main.py
import tkinter as tk
from tkinter import messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import backend  

def run_optimization():
    # 1. Get User Input
    try:
        start = float(entry_start.get())
        end = float(entry_end.get())
        step = float(entry_step.get())
    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers.")
        return

    # 2. Setup (Clear Data & Create Folder)
    log_area.config(state='normal'); log_area.delete(1.0, tk.END); log_area.config(state='disabled')
    ax1.clear(); ax2.clear()
    
    # Create a folder for the files 
    output_folder = "Simulation_Input_Decks"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    x_vals = []; y_stress = []; y_weight = []
    current_val = start
    best_design = None
    min_weight = 99999

    log_message(f"--- BATCH PROCESSING STARTED ---")

    # 3. The Batch Loop
    while current_val <= end:
        # A. Run Math
        weight, stress = backend.run_simulation(current_val)
        is_safe = backend.check_is_safe(stress)
        
        # B. GENERATE THE FILE
        deck_content = backend.create_input_deck_text(current_val)
        filename = f"{output_folder}/run_{current_val:.2f}mm.inp"
        
        with open(filename, "w") as f:
            f.write(deck_content)
            
        # C. Store Data for Graph
        x_vals.append(current_val)
        y_stress.append(stress)
        y_weight.append(weight)
        
        # D. Log Status
        status = "SAFE" if is_safe else "UNSAFE"
        log_message(f"Generated: {filename} | Stress: {stress:.1f}MPa | {status}")

        # E. Optimization Check
        if is_safe and weight < min_weight:
            min_weight = weight
            best_design = (current_val, stress, weight)

        current_val += step

    # 4. Visualization (Matches CV: "usability")
    ax1.plot(x_vals, y_stress, 'r-o', label='Stress')
    ax1.set_xlabel('Thickness (mm)')
    ax1.set_ylabel('Stress (MPa)', color='red')
    ax1.tick_params(axis='y', labelcolor='red')

    ax2.plot(x_vals, y_weight, 'b--', label='Weight')
    ax2.set_ylabel('Weight (kg)', color='blue', labelpad=15)
    ax2.yaxis.set_label_position("right")
    ax2.tick_params(axis='y', labelcolor='blue')

    fig.tight_layout()
    canvas.draw()

    # 5. Final Report
    if best_design:
        log_message(f"\n*** OPTIMAL DESIGN: {best_design[0]:.2f}mm ***")
    else:
        log_message("\nFAIL: No safe design found.")

def log_message(msg):
    log_area.config(state='normal')
    log_area.insert(tk.END, msg + "\n")
    log_area.see(tk.END)
    log_area.config(state='disabled')

# --- GUI SETUP ---
root = tk.Tk()
root.title("Parameter Sweeper & Optimizer")
root.geometry("900x600")

# Left Panel
frame_left = tk.Frame(root, width=300)
frame_left.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

tk.Label(frame_left, text="SETTINGS", font=("Arial", 12, "bold")).pack(pady=10)
tk.Label(frame_left, text="Start (mm):").pack(); 
entry_start = tk.Entry(frame_left); entry_start.insert(0, "2.0"); entry_start.pack()

tk.Label(frame_left, text="End (mm):").pack(); 
entry_end = tk.Entry(frame_left); entry_end.insert(0, "5.0"); entry_end.pack()

tk.Label(frame_left, text="Step:").pack(); 
entry_step = tk.Entry(frame_left); entry_step.insert(0, "0.5"); entry_step.pack()

tk.Button(frame_left, text="GENERATE & OPTIMIZE", bg="#0078d7", fg="white", font=("bold"), command=run_optimization).pack(pady=20)

log_area = scrolledtext.ScrolledText(frame_left, height=15, width=35)
log_area.pack()

# Right Panel (Graph)
frame_right = tk.Frame(root)
frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

fig, ax1 = plt.subplots()
ax2 = ax1.twinx()
canvas = FigureCanvasTkAgg(fig, master=frame_right)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

root.mainloop()