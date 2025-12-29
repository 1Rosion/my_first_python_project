import tkinter as tk
from tkinter import ttk
from tkinter.filedialog import askopenfilename as filedialog, asksaveasfilename as save_file
import pandas as pd
import json
import traceback

PARENT_PATH = ""
TO_SAVE = []

def message_box(root, message: str):
    message_box_wdow = tk.Toplevel(root)

    message_box_wdow.grid_rowconfigure(0, weight=1)
    message_box_wdow.grid_rowconfigure(1, weight=1)
    message_box_wdow.grid_rowconfigure(2, weight=1)

    tk.Label(message_box_wdow, text=message).grid(row=0, column=1)

def help(root):
    popup = tk.Toplevel(root)
    popup.title("Sintaxă și Exemple")
    popup.geometry("900x700")

    # Frame cu scroll
    frame = tk.Frame(popup)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # Text widget
    text = tk.Text(frame, wrap=tk.WORD, font=("Consolas", 10), padx=15, pady=15)
    text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # Scrollbar
    scrollbar = tk.Scrollbar(frame, command=text.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    text.config(yscrollcommand=scrollbar.set)

    # Configurare tags pentru formatare
    text.tag_config("title", font=("Arial", 14, "bold"), foreground="#2C3E50", spacing3=10)
    text.tag_config("syntax", font=("Consolas", 11, "bold"), foreground="#E74C3C", background="#FCF3CF")
    text.tag_config("description", font=("Arial", 10), foreground="#34495E", lmargin1=20, lmargin2=20)
    text.tag_config("separator", foreground="#7F8C8D")

    # Date pentru afișare
    entries = [
        ("$N", "N este numărul de ordine al coloanei, începând cu 0"),
        ("$0.astype(str | int | float)", "transformă întreaga coloană în tipul indicat"),
        ("$0.map(lambda x: x**2)", "pentru fiecare element din coloană ia x (elementul din coloană) și returnează x la puterea a 2-a"),
        ("$0.map(lambda x: str(x))", "transformă toate elementele în str"),
        ("$0.map(lambda x: int(str(x)[2::]))", "transformă toate elementele în str și sare primele două caractere după care transformă înapoi în int"),
        ("$0 + $1", "în cazul în care ambele coloane sunt numere primești o nouă coloană cu suma lor, dacă ambele sunt str atunci le concatenează, iar dacă sunt număr și str atunci ai eroare"),
        ("$0 * 2", "dacă coloana e de tip număr atunci primești produsul la 2, iar dacă este str atunci dublează șirul (Ex: 'sd' * 2 = 'sdsd')"),
    ]

    # Adaugă titlu
    text.insert(tk.END, "Ghid de Sintaxă\n\n", "title")


    # Adaugă fiecare entry
    for syntax, description in entries:
        text.insert(tk.END, syntax, "syntax")
        text.insert(tk.END, " — ", "separator")
        text.insert(tk.END, description + "\n\n", "description")

    # Blochează editarea
    text.config(state=tk.DISABLED)

    # Buton închidere
    tk.Button(popup, text="Închide", command=popup.destroy, 
            font=("Arial", 10), padx=20, pady=5).pack(pady=10)

def select_n_read_file(file_path = None):
    """Userul selecteaza din file dialog un file de tip csv,\n
    functia citeste si returneaza datele in forma tabelara(pandas)"""
    try:
        file_name = file_path or filedialog(filetypes=[("CSV", "*.csv")])
        data = pd.read_csv(file_name)

        return data, file_name

    except Exception:
        tb = traceback.format_exc()
        last_line = tb.strip().splitlines()[-1]

        message_box(root, last_line)

def swap_var_and_eval(inpt, data_tabel):
    """Schimba linkurile cu denumirile la variabile"""

    try: 
        inpt = inpt.get()
        
        index = -1
        while (index := inpt.find('$', index + 1)) != -1:
            digit_count = next((i + 1 for i in range(len(inpt[index::1])) 
                                    if not (inpt[i + index + 1].isdigit() if inpt[i + index + 1::1] else 0)))
            column_index = int(inpt[index + 1: index + digit_count])
            inpt = inpt[:index:] + f"data_tabel['{data_tabel.columns[column_index]}']" + inpt[index + digit_count::]

        return eval(inpt)

    except Exception:
        tb = traceback.format_exc()
        last_line = tb.strip().splitlines()[-1]

        message_box(root, last_line)

def crt_key_column_n_merge(file, parent_data):
    """Datele de intrare sunt în formatul (file_name, file_data, key_str, parent_key_str)
    Returnează DataFrame-ul merge-uit între parent și file"""
    
    file_name, file_data, key_str, parent_key_str = file
    
    # Creează copii pentru a nu modifica originalele
    file_data = file_data.copy()
    parent_data = parent_data.copy()
    
    # Creează key_column pentru ambele DataFrame-uri
    file_data['key_column'] = swap_var_and_eval(key_str, file_data)
    parent_data['key_column'] = swap_var_and_eval(parent_key_str, parent_data)
    
    # Identifică coloane comune (除 key_column)
    common_cols = set(parent_data.columns) & set(file_data.columns)
    common_cols.discard('key_column')
    
    # Redenumește coloanele comune din file_data cu prefix
    if common_cols:
        rename_dict = {col: f"{file_name}_{col}" for col in common_cols}
        file_data = file_data.rename(columns=rename_dict)
        print(f"⚠️  Coloane duplicate găsite și redenumite: {list(common_cols)}")
    
    # Redenumește TOATE coloanele din file_data (除 key_column) pentru claritate
    cols_to_rename = [col for col in file_data.columns 
                     if col != 'key_column' and not col.startswith(f"{file_name}_")]
    if cols_to_rename:
        rename_dict = {col: f"{file_name}_{col}" for col in cols_to_rename}
        file_data = file_data.rename(columns=rename_dict)
    
    # Merge
    merge_result = pd.merge(parent_data, file_data, on='key_column', how='left')
    
    return merge_result

# ====================================== UI ======================================
root = tk.Tk()

root.geometry("800x600")

root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=2)
root.grid_columnconfigure(1, weight=1)
# __________________________________________________________
# |                                      |                  |
# | File name  _lbl_ __Entry__   _btn_   |    Open File     |
# |            _lbl_ __Entry__           |  Create output   |
# |______________________________________|                  |
# |                                      |                  |
# |                                      |                  |
# |                                      |__________________|
# |                                                         |
# |                                                         |
# |              Ca sa vizualizez rezultatul                |
# |                                                         |
# |                                                         |
# |                                                         |
# |                                                         |
# |_________________________________________________________|


left_container = tk.Frame(root)
left_container.grid(row=0, column=0, sticky='news', padx=10, pady=10)

canvas = tk.Canvas(left_container, bg="#B7BAC5")
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scrollbar = tk.Scrollbar(left_container, orient=tk.VERTICAL, command=canvas.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

file_frame = tk.Frame(canvas, bg="#ffffff")

window_id = canvas.create_window((0, 0), window=file_frame, anchor=tk.NW)
canvas.configure(yscrollcommand=scrollbar.set)


canvas.bind('<Configure>', lambda e: canvas.itemconfig(window_id, width=e.width))
file_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

fl_frame = tk.Frame(file_frame)
fl_frame.grid_columnconfigure(0, weight=1)
fl_frame.grid_columnconfigure(1, weight=2)
fl_frame.pack(pady=5, padx=10, fill=tk.X, expand=True)

parent_name_lbl = tk.Label(fl_frame, text="")
parent_name_lbl.grid(row=0, column=0, padx=10, pady=5)

parent = None

def add_or_change_file_btn_click_handler(parent_path = None):
    global parent
    
    parent, parent_name = select_n_read_file(parent_path)
    parent_name_lbl['text'] = parent_name.split('/')[-1]
    add_or_change_file_btn['text'] = "Schimba Parintele"
    
    global PARENT_PATH
    PARENT_PATH = parent_name

add_or_change_file_btn = tk.Button(fl_frame, text="Adauga Parinte", command=add_or_change_file_btn_click_handler)
add_or_change_file_btn.grid(row=0, column=1)

def add_file(file_name = None, file_data = None, file_n_keys = None, file_key = None, parent_key = None):
    """Adauga elementele UI pentru gestionare fisier"""
    fl_frame = tk.Frame(file_frame)
    fl_frame.grid_columnconfigure(0, weight=1)
    fl_frame.grid_columnconfigure(1, weight=2)
    fl_frame.grid_columnconfigure(2, weight=1)
    fl_frame.pack(pady=5, padx=10, fill=tk.X, expand=True)

    tk.Label(fl_frame, text=file_name.split('/')[-1]).grid(row=0, column=0, padx=10, pady=5)

    entry_frm = tk.Frame(fl_frame)
    entry_frm.grid_columnconfigure(0, weight=3)
    entry_frm.grid_columnconfigure(1, weight=6)
    entry_frm.grid_columnconfigure(1, weight=1)
    entry_frm.grid_rowconfigure(0, weight=1)
    entry_frm.grid_rowconfigure(1, weight=1)
    entry_frm.grid(row=0, column=1, sticky="we")

    # Textul pentru indicarea a denumirilor, "key" si "parent key"
    tk.Label(entry_frm, text="key").grid(row=0, column=0)
    tk.Label(entry_frm, text="parent key").grid(row=1, column=0)

    key_str = tk.StringVar(value=(file_key or "$0"))
    key_entry = tk.Entry(entry_frm, textvariable=key_str)
    key_entry.grid(row=0, column=1, sticky="nesw")

    parent_key_str = tk.StringVar(value=(parent_key or "$0"))
    parent_key_entry = tk.Entry(entry_frm, textvariable=parent_key_str)
    parent_key_entry.grid(row=1, column=1, sticky="nesw")

    help_btn = tk.Button(entry_frm, text='?', command=lambda: help(root))
    help_btn.grid(row=0, column=2, sticky="nswe")

    file_n_keys.append((file_name.split('/')[-1], file_data, key_str, parent_key_str))

    global TO_SAVE
    TO_SAVE.append((file_name, key_str, parent_key_str))

    close_button = tk.Button(fl_frame, text="x", padx=4, command=lambda: fl_frame.destroy())
    close_button.grid(row=0, column=2)

# ==================== Right side ==================== 
btn_frame = tk.Frame(root, bg="#ffffff")
btn_frame.grid(row=0, column=1, padx=10, pady=10, sticky='news')

btn_frame.grid_columnconfigure(0, weight=1)
file_n_keys = []
def open_file_click_handler():
    file_data, file_name = select_n_read_file()
    add_file(file_name, file_data, file_n_keys)

columns_n_names = []
def crt_output_window(root = root, file_list: list[tuple] = [], columns_load = []):
    # ============= Combin datele dupa key =============
    global parent, columns_n_names
    
    [parent := crt_key_column_n_merge(file, parent) for file in file_list]
    
    new_window = tk.Toplevel(root)

    new_window.geometry("800x600")
    new_window.grid_columnconfigure(0, weight=2)
    new_window.grid_columnconfigure(1, weight=2)
    new_window.grid_columnconfigure(2, weight=2)
    new_window.grid_columnconfigure(3, weight=1)
    new_window.grid_rowconfigure(0, weight=1)
    new_window.grid_rowconfigure(1, weight=5)

    left_container = tk.Frame(new_window)
    left_container.grid(row=1, column=0, sticky='news', padx=10, pady=10)

    canvas = tk.Canvas(left_container, bg="#B7BAC5")
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    scrollbar = tk.Scrollbar(left_container, orient=tk.VERTICAL, command=canvas.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    file_frame = tk.Frame(canvas, bg="#ffffff")

    window_id = canvas.create_window((0, 0), window=file_frame, anchor=tk.NW)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.bind('<Configure>', lambda e: canvas.itemconfig(window_id, width=e.width))
    file_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    def add_column(file_name = None, column_name = None, new_column_name = None):
        global parent, columns_n_names
        
        fl_frame = tk.Frame(file_frame)
        fl_frame.grid_columnconfigure(0, weight=1)
        fl_frame.grid_columnconfigure(1, weight=2)
        fl_frame.grid_columnconfigure(2, weight=1)
        fl_frame.pack(pady=5, padx=10, fill=tk.X, expand=True)

        def on_cb_selection_changed(er = None):
            index = file_cb.current()
            columns_cb['values'] = [x for x in file_list[index][1]]

        file_cb = ttk.Combobox(fl_frame, values=[file[0] for file in file_list])
        file_cb.bind("<<ComboboxSelected>>", on_cb_selection_changed)
        file_cb.current(0) if not file_name else file_cb.set(file_name)
        file_cb.grid(row=0, column=0)

        columns_cb = ttk.Combobox(fl_frame, values=[x for x in file_list[0][1].columns if not x == "key_column"])
        columns_cb.current(0) if not column_name else columns_cb.set(column_name)
        columns_cb.grid(row=0, column=1)

        new_name = tk.StringVar(value=new_column_name or "ID")
        name_entry = tk.Entry(fl_frame, textvariable=new_name)
        name_entry.grid(row=0, column=2, sticky="nesw")

        columns_n_names.append((file_cb, columns_cb, new_name))

        close_button = tk.Button(fl_frame, text="x", padx=4, command=lambda: fl_frame.destroy())
        close_button.grid(row=0, column=3)

    btn_frame = tk.Frame(new_window)
    btn_frame.grid_columnconfigure(0, weight=2)
    btn_frame.grid_rowconfigure(0, weight=1)
    btn_frame.grid_rowconfigure(1, weight=1)
    btn_frame.grid_rowconfigure(2, weight=1)
    btn_frame.grid(row=1, column=1, sticky="new")

    def download_click_handler():
        data_dict = {new_column_name.get(): parent[str(file.get()) + "_" + str(column.get())] for file, column, new_column_name in columns_n_names}
        new_pd_table = pd.DataFrame(data_dict)

        file_path = save_file(
            defaultextension=".csv",
            filetypes=[("Text files", "*.csv"), ("All files", "*.*")]
        )

        new_pd_table.to_csv(file_path, index=False)

    tk.Button(btn_frame, text="Add column", command=add_column).grid(row=0, column=1, sticky="new")
    tk.Button(btn_frame, text="Download result", command=download_click_handler).grid(row=1, column=1, sticky="new")
    tk.Button(btn_frame, text="Save pattern", command=save_patern).grid(row=2, column=1, sticky="new")

    # ====================================== load columns ======================================
    [add_column(file_name, column_name, new_column_name) for file_name, column_name, new_column_name in columns_load]

def crt_output_click_handler():
    crt_output_window(root, file_n_keys)
    
def load_patern():
    try:
        global file_n_keys, columns_n_names
        file_n_keys, columns_n_names = [], []

        file_path = filedialog(filetypes=[("Json", "*.json")])
        
        with open(file_path, "r", encoding="utf-8") as f:
            load_dict = json.load(f)

        add_or_change_file_btn_click_handler(load_dict["parent_path"])

        for (file_path, file_key, parent_key) in iter(load_dict["file_path_n_key"]):
            add_file(file_path, (select_n_read_file(file_path))[0], file_n_keys=file_n_keys, file_key=file_key, parent_key=parent_key)

        crt_output_window(root, file_n_keys, load_dict["file_n_column"])

    except Exception:
        tb = traceback.format_exc()
        last_line = tb.strip().splitlines()[-1]

        message_box(root, last_line)


tk.Button(btn_frame, text="Open File", command=open_file_click_handler).grid(row=0, column=0, padx=10, pady=10, sticky='news')
tk.Button(btn_frame, text="Create output", command=crt_output_click_handler).grid(row=1, column=0, padx=10, pady=10, sticky='news')
tk.Button(btn_frame, text="Load patern", command=load_patern).grid(row=2, column=0, padx=10, pady=10, sticky='news')


# ======================================================= Save and load =======================================================

def save_patern():
    global PARENT_PATH, columns_n_names, TO_SAVE

    to_save_dict = {
        "parent_path": PARENT_PATH,
        "file_path_n_key": [
            (file_path, file_key.get(), parent_key.get()) for file_path, file_key, parent_key in TO_SAVE
        ],
        "file_n_column": [
            (file_name.get(), column_name.get(), new_column_name.get()) for file_name, column_name, new_column_name in columns_n_names
        ]
    }

    file_path = save_file(
        defaultextension=".json",
        filetypes=[("Json File", "*.json")]
    )

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(to_save_dict, f, ensure_ascii=False, indent=4)

root.mainloop()