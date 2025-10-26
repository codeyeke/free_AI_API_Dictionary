import tkinter as tk
from tkinter import scrolledtext, Menu, ttk, filedialog
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential
from langdetect import detect  # pip install langdetect

# ---------------------------
# GPT client setup
# ---------------------------
token = "YOUR_GITHUB_TOKEN_HERE"
if not token:
    raise EnvironmentError("Please set GITHUB_TOKEN environment variable")

endpoint = "https://models.github.ai/inference"
model = "openai/gpt-4.1"

client = ChatCompletionsClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(token),
)

# ---------------------------
# Root window
# ---------------------------
root = tk.Tk()
root.title("Free AI APP")
root.geometry("900x700")
root.configure(bg="#f0f2f5")
root.minsize(800, 600)

# ---------------------------
# Styles
# ---------------------------
style = ttk.Style()
style.theme_use('clam')

def create_button_style(name, bg, fg, hover):
    style.configure(name,
                    foreground=fg,
                    background=bg,
                    font=("Segoe UI", 11, "bold"),
                    borderwidth=0,
                    padding=10)
    style.map(name, background=[('active', hover)])

# ---------------------------
# Main frame
# ---------------------------
main_frame = tk.Frame(root, bg="#f0f2f5")
main_frame.pack(fill="both", expand=True, padx=20, pady=20)
main_frame.grid_rowconfigure(0, weight=1)
main_frame.grid_columnconfigure(0, weight=1)

# ---------------------------
# Chat display frame
# ---------------------------
chat_canvas = tk.Canvas(main_frame, bg="#f0f2f5", highlightthickness=0)
chat_canvas.grid(row=0, column=0, columnspan=4, sticky="nsew")

scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=chat_canvas.yview)
scrollbar.grid(row=0, column=4, sticky="ns")
chat_canvas.configure(yscrollcommand=scrollbar.set)

chat_frame = tk.Frame(chat_canvas, bg="#f0f2f5")
chat_canvas.create_window((0,0), window=chat_frame, anchor='nw')

def on_frame_configure(event):
    chat_canvas.configure(scrollregion=chat_canvas.bbox("all"))

chat_frame.bind("<Configure>", on_frame_configure)

# ---------------------------
# Input area + Send button
# ---------------------------
input_frame = tk.Frame(main_frame, bg="#f0f2f5")
input_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=10)
input_frame.grid_columnconfigure(0, weight=4)
input_frame.grid_columnconfigure(1, weight=1)

entry_field = tk.Text(input_frame, height=5, font=("Segoe UI", 11), wrap=tk.WORD, bd=0,
                      bg="#b4dee6", fg="#333333", relief="flat", padx=10, pady=10)
entry_field.grid(row=0, column=0, sticky="nsew", padx=(0,5))

create_button_style("Send.TButton", "#4e54c8", "white", "#3b3fc1")
send_button = ttk.Button(input_frame, text="Send", style="Send.TButton")
send_button.grid(row=0, column=1, sticky="nsew", padx=(5,0))

def resize_send_button(event):
    send_button.configure(height=entry_field.winfo_height())

entry_field.bind("<Configure>", resize_send_button)

# ---------------------------
# Message cards with dynamic text direction
# ---------------------------
def add_message_card(sender, message):
    # Sprache erkennen
    try:
        lang = detect(message)
    except:
        lang = "en"
    justify_dir = "right" if lang in ["fa", "ar", "he"] else "left"

    bg_color = "#ffffff" if sender=="AI" else "#d1e7dd"
    anchor_dir = "e" if sender=="AI" else "w"

    card = tk.Frame(chat_frame, bg=bg_color, bd=0, relief="flat")
    card.pack(fill="x", padx=10, pady=6, anchor=anchor_dir)

    tk.Label(card, text=sender, font=("Segoe UI", 9, "bold"), fg="#555555", bg=bg_color)\
        .pack(anchor=anchor_dir, padx=5, pady=(5,0))
    tk.Label(card, text=message, font=("Segoe UI", 11), wraplength=700, justify=justify_dir, bg=bg_color)\
        .pack(anchor=anchor_dir, padx=5, pady=(0,5))

    sep = tk.Frame(chat_frame, height=1, bg="#e0e0e0")
    sep.pack(fill="x", padx=20, pady=3)

    chat_canvas.update_idletasks()
    chat_canvas.yview_moveto(1)

# ---------------------------
# Send function
# ---------------------------
def send_message(custom_prompt=None):
    user_msg = entry_field.get("1.0", tk.END).strip()
    if not user_msg:
        return
    if custom_prompt:
        user_msg = f"{custom_prompt}: {user_msg}"

    add_message_card("You", user_msg)
    entry_field.delete("1.0", tk.END)

    try:
        response = client.complete(
            model=model,
            messages=[
                SystemMessage("You are a helpful assistant."),
                UserMessage(user_msg)
            ],
            temperature=1.0,
            top_p=1.0,
            max_tokens=1000,
        )
        answer = response.choices[0].message.content
    except Exception as e:
        answer = f"[Error] {e}"

    add_message_card("AI", answer)

send_button.configure(command=send_message)
entry_field.bind("<Shift-Return>", lambda e: send_message())

# ---------------------------
# Bottom action buttons
# ---------------------------
button_frame = tk.Frame(main_frame, bg="#f0f2f5")
button_frame.grid(row=2, column=0, columnspan=4, pady=10, sticky="ew")

def new_chat():
    for widget in chat_frame.winfo_children():
        widget.destroy()

def save_result():
    chat_text = ""
    for card in chat_frame.winfo_children():
        for lbl in card.winfo_children():
            if isinstance(lbl, tk.Label):
                chat_text += lbl.cget("text") + "\n"
    if chat_text.strip():
        file = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text files","*.txt")])
        if file:
            with open(file, "w", encoding="utf-8") as f:
                f.write(chat_text)

buttons = [
    ("New Chat", new_chat, "#6c63ff", "#5a54d1"),
    ("Save Result", save_result, "#ff6b6b", "#e55a5a"),
    ("Synonym Creator", lambda: send_message(custom_prompt="Create synonyms for"), "#00b894", "#009973"),
    ("Learn Grammar", lambda: send_message(custom_prompt="Check grammar and explain"), "#fdcb6e", "#e6b25a")
]

for i, (text, cmd, bg, hover) in enumerate(buttons):
    style_name = f"Btn{i}.TButton"
    create_button_style(style_name, bg, "white", hover)
    ttk.Button(button_frame, text=text, command=cmd, style=style_name).grid(row=0, column=i, padx=5, sticky="ew")
    button_frame.grid_columnconfigure(i, weight=1)

root.mainloop()
