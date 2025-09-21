import pyperclip
import tkinter as tk
from tkinter import ttk

# --- Settings ---
max_clips = 9
clips = [""] * max_clips 
clip_index = 0
last_clip = ""

# --- Clipboard polling ---
def poll_clipboard():
    global last_clip, clip_index
    text = pyperclip.paste()
    if text and text != last_clip and text not in clips:
        last_clip = text
        clips[clip_index] = text
        clip_index = (clip_index + 1) % max_clips
        update_buttons()
        status_label.config(text=f"Saved clip! Total: {sum(1 for c in clips if c)}")
    root.after(500, poll_clipboard)

# --- Update buttons in main window ---
def update_buttons():
    available_clips = [c for c in reversed(clips) if c]
    for i, btn in enumerate(buttons):
        if i < len(available_clips):
            btn.config(text=f"{i+1}. {available_clips[i][:50]}", state="normal")
        else:
            btn.config(text="", state="disabled")
    highlight_selection()

# --- Copy clip to clipboard ---
def copy_to_clipboard(idx):
    available_clips = [c for c in reversed(clips) if c]
    if 0 <= idx < len(available_clips):
        pyperclip.copy(available_clips[idx])
        status_label.config(text=f"Clip #{idx+1} copied! Press Ctrl+V to paste.")
        selection["index"] = idx
        highlight_selection()
        root.iconify()  # minimize the main window after choosing

# --- Highlight selection ---
def highlight_selection():
    for i, btn in enumerate(buttons):
        if i == selection["index"]:
            btn.config(bg="#3D85C6")
        else:
            btn.config(bg="#2D2F41")

# --- Key navigation ---
def key_event(e):
    available_clips = [c for c in reversed(clips) if c]
    if not available_clips:
        return
    if e.keysym == "Up":
        selection["index"] = (selection["index"] - 1) % len(available_clips)
    elif e.keysym == "Down":
        selection["index"] = (selection["index"] + 1) % len(available_clips)
    elif e.keysym == "Return":
        copy_to_clipboard(selection["index"])
    elif e.char.isdigit():
        idx = int(e.char) - 1
        if 0 <= idx < len(available_clips):
            copy_to_clipboard(idx)
    highlight_selection()

# --- Main GUI ---
root = tk.Tk()
root.title("CopyBuddy")
root.geometry("500x400+600+200")
root.configure(bg="#1E1E2F")
root.bind("<Key>", key_event)

# --- Set window icon ---
try:
    icon = tk.PhotoImage(file="NewIcon.png")
    root.iconphoto(False, icon)
except Exception as e:
    print("Icon load failed:", e)

tk.Label(root, text="CopyBuddy", bg="#1E1E2F", fg="#E0E0E0", font=("Arial", 14)).pack(pady=10)

frame = tk.Frame(root)
frame.pack(fill="both", expand=True)

canvas = tk.Canvas(frame, bg="#1E1E2F", highlightthickness=0)
scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, bg="#1E1E2F")

scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# --- Create 9 buttons for clips ---
buttons = []
selection = {"index": 0}
for i in range(max_clips):
    btn = tk.Button(scrollable_frame, text="", anchor="w", bg="#2D2F41", fg="#E0E0E0",
                    font=("Arial", 12), command=lambda idx=i: copy_to_clipboard(idx))
    btn.pack(fill="x", pady=2)
    buttons.append(btn)

status_label = tk.Label(root, text="Waiting for clipboard...", bg="#1E1E2F", fg="#A0FFA0")
status_label.pack(pady=10)

poll_clipboard()
root.mainloop()
