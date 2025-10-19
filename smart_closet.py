import tkinter as tk
from tkinter import ttk, messagebox
import os, random


# styling and design constants
BG = "#bbd0ff"            # main dark background
CARD_BG = "#f9fafc"       # card background
ACCENT = "#7697b6"        # accent blue
TEXT = "#1b1e22"          # light text
MUTED = "#0d1016"         # muted text
NOTE_BG = "#ffcb6b"       # banner color (warm)
FONT_TITLE = ("Helvetica", 18, "bold")
FONT_SUB = ("Segoe UI", 12)
FONT_NORMAL = ("Segoe UI", 11)




class SmartClosetApp(tk.Tk):
   # defining the app
   def __init__(self):
       super().__init__()
       self.title("Smart Closet")
       self.geometry("760x760")
       self.configure(bg=BG)




       # data
       self.clothing_items = []  # items: dict with keys name, category, type
       self.weather = tk.StringVar(value="Sunny")




       # container for pages
       container = tk.Frame(self, bg=BG)
       container.pack(fill="both", expand=True, padx=12, pady=12)




       self.frames = {}
       for F in (HomePage, ClosetPage, SuggestionsPage):
           page_name = F.__name__
           frame = F(parent=container, controller=self)
           self.frames[page_name] = frame
           frame.grid(row=0, column=0, sticky="nsew")




       self.show_frame("HomePage")




   def show_frame(self, page_name):
       frame = self.frames[page_name]
       if page_name == "ClosetPage":
           frame.refresh_list()
       if page_name == "SuggestionsPage":
           frame.update_suggestions()
       frame.tkraise()




# Home Page
class HomePage(tk.Frame):
   def __init__(self, parent, controller: SmartClosetApp):
       super().__init__(parent, bg=BG)
       self.controller = controller


       # Header Text
       tk.Label(self, text="Smart Closet", font=("Segoe UI", 28, "bold"), bg=BG, fg=TEXT).pack(pady=(20,0))
       tk.Label(self, text="Pick current weather to influence suggestions", font=FONT_NORMAL, bg=BG, fg=MUTED).pack(pady=(0,20))




       box = tk.Frame(self, bg=BG)
       box.pack(pady=16)


       # Weather dropdown box
       tk.Label(box, text="Current weather:", font=FONT_SUB, bg=BG, fg=TEXT).grid(row=0, column=0, sticky="w", padx=6)
       weather_combo = ttk.Combobox(box, textvariable=controller.weather,
                                    values=["Sunny", "Rainy", "Cold"], state="readonly", width=18)
       weather_combo.grid(row=0, column=1, padx=6)
       weather_combo.set(controller.weather.get())


       # Creating buttons to go to other pages
       btns = tk.Frame(self, bg=BG)
       btns.pack(pady=12)
       ttk.Button(btns, text="Open Closet", style="Accent.TButton",
                  command=lambda: controller.show_frame("ClosetPage")).grid(row=0, column=0, padx=8)
       ttk.Button(btns, text="Suggestions",
                  command=lambda: controller.show_frame("SuggestionsPage")).grid(row=0, column=1, padx=8)


       # Tips Box
       hint = tk.Frame(self, bg=CARD_BG)
       hint.pack(fill="x", padx=20, pady=(14,0))
       tk.Label(hint, text="Tips", font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=BG).pack(anchor="w", padx=10, pady=(8,0))
       tk.Label(hint, text="- Add items with Type = Top/Bottom/Shoes/Outerwear.\n- Suggestions produce Top+Bottom+Shoes; outerwear added for Rainy/Cold.",
                bg=CARD_BG, fg=MUTED, font=("Segoe UI", 10), justify="left", wraplength=640).pack(anchor="w", padx=10, pady=(6,12))


# Closet Page
class ClosetPage(tk.Frame):
   def __init__(self, parent, controller: SmartClosetApp):
       super().__init__(parent, bg=BG)
       self.controller = controller




       header = tk.Frame(self, bg=BG)
       header.pack(fill="x", pady=8, padx=8)
       tk.Label(header, text="Your Closet", font=FONT_TITLE, bg=BG, fg=TEXT).pack(side="left")
       ttk.Button(header, text="Home", command=lambda: controller.show_frame("HomePage")).pack(side="right")




       # Box that contains our inputs
       form_card = tk.Frame(self, bg=CARD_BG)
       form_card.pack(fill="x", padx=12, pady=(8,10))
       form_card.grid_columnconfigure(1, weight=1)


       # Clothing name input
       tk.Label(form_card, text="Name:", bg=CARD_BG, fg=TEXT, font=FONT_NORMAL).grid(row=0, column=0, sticky="w", padx=10, pady=8)
       self.name_entry = ttk.Entry(form_card, width=40)
       self.name_entry.grid(row=0, column=1, padx=10, pady=8, sticky="we")


       # Category input
       tk.Label(form_card, text="Category:", bg=CARD_BG, fg=TEXT, font=FONT_NORMAL).grid(row=1, column=0, sticky="w", padx=10, pady=8)
       self.category_entry = ttk.Entry(form_card, width=40)
       self.category_entry.grid(row=1, column=1, padx=10, pady=8, sticky="we")


       # Dropdown box for clothing type
       tk.Label(form_card, text="Type:", bg=CARD_BG, fg=TEXT, font=FONT_NORMAL).grid(row=2, column=0, sticky="w", padx=10, pady=8)
       self.type_var = tk.StringVar(value="Top")
       type_combo = ttk.Combobox(form_card, textvariable=self.type_var,
                                 values=["Top", "Bottom", "Outerwear", "Shoes", "Other"], state="readonly", width=36)
       type_combo.grid(row=2, column=1, padx=10, pady=8, sticky="we")




       # action buttons
       btn_row = tk.Frame(self, bg=BG)
       btn_row.pack(pady=(6,10))
       ttk.Button(btn_row, text="Add Item", style="Accent.TButton", command=self.add_item).grid(row=0, column=0, padx=8)
       ttk.Button(btn_row, text="Refresh", command=self.refresh_list).grid(row=0, column=1, padx=8)




       # Scrollable box for all items in closet
       self.list_frame = tk.Frame(self, bg=BG)
       self.list_frame.pack(fill="both", expand=True, padx=12, pady=6)




       self.canvas = tk.Canvas(self.list_frame, bg=BG, highlightthickness=0)
       self.vscroll = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.canvas.yview)
       self.inner = tk.Frame(self.canvas, bg=BG)




       self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
       self.canvas.create_window((0,0), window=self.inner, anchor="nw")
       self.canvas.configure(yscrollcommand=self.vscroll.set)




       self.canvas.pack(side="left", fill="both", expand=True)
       self.vscroll.pack(side="right", fill="y")




   # function to add items to the closet
   def add_item(self):
       name = self.name_entry.get().strip()
       category = self.category_entry.get().strip()
       type_ = self.type_var.get()


       # Checks that all inputs have been filled in
       if not name or not category:
           messagebox.showwarning("Input required", "Please enter all fields.")
           return


       # Create clothing item and append it to a list
       item = {'name': name, 'category': category, 'type': type_}
       self.controller.clothing_items.append(item)


       # Clear out inputs
       self.name_entry.delete(0, 'end')
       self.category_entry.delete(0, 'end')
       self.refresh_list()


   # function to clear out all items
   def refresh_list(self):
       for w in self.inner.winfo_children():
           w.destroy()




       if not self.controller.clothing_items:
           tk.Label(self.inner, text="Your closet is empty. Add items above.", bg=BG, fg=MUTED, font=FONT_NORMAL).pack(pady=18)
           return




       for idx, item in enumerate(self.controller.clothing_items):
           card = tk.Frame(self.inner, bg=CARD_BG)
           card.pack(fill="x", padx=6, pady=8)
           card.grid_columnconfigure(1, weight=1)




           title = f"{item['type']}: {item['name']}"
           subtitle = f"Category: {item['category']}"
           tk.Label(card, text=title, font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=TEXT).grid(row=0, column=0, sticky="w", padx=10, pady=(12,4))
           tk.Label(card, text=subtitle, font=("Segoe UI", 10), bg=CARD_BG, fg=MUTED).grid(row=1, column=0, sticky="w", padx=10, pady=(0,12))




           def make_delete(i):
               return lambda: (self.controller.clothing_items.pop(i), self.refresh_list())
           ttk.Button(card, text="Delete", command=make_delete(idx)).grid(row=0, column=1, rowspan=2, padx=12, pady=8)


# Suggestions Page
class SuggestionsPage(tk.Frame):
   def __init__(self, parent, controller: SmartClosetApp):
       super().__init__(parent, bg=BG)
       self.controller = controller




       header = tk.Frame(self, bg=BG)
       header.pack(fill="x", pady=6, padx=6)
       tk.Label(header, text="Suggested Outfits", font=FONT_TITLE, bg=BG, fg=TEXT).pack(side="left")
       ttk.Button(header, text="Home", command=lambda: controller.show_frame("HomePage")).pack(side="right")




       self.banner_frame = tk.Frame(self, bg=BG)
       self.banner_frame.pack(fill="x", padx=12, pady=(6,0))




       self.outfit_frame = tk.Frame(self, bg=BG)
       self.outfit_frame.pack(fill="both", expand=True, padx=12, pady=12)


   # Function to update suggestions
   def update_suggestions(self):
       for w in self.banner_frame.winfo_children():
           w.destroy()
       for w in self.outfit_frame.winfo_children():
           w.destroy()


       # Get the weather variable
       weather = self.controller.weather.get()




       # Specific notes depending on weather conditions
       notes = []
       if weather == "Rainy":
           notes.append("Outerwear recommended")
       if weather == "Cold":
           notes.append("Pants recommended")
       for note in notes:
           b = tk.Frame(self.banner_frame, bg=NOTE_BG, bd=0)
           b.pack(fill="x", pady=6)
           tk.Label(b, text=note, bg=NOTE_BG, fg="#2b1c00", font=("Segoe UI", 11, "bold")).pack(padx=12, pady=8)


       # Add each clothing item to its own list
       tops = [i for i in self.controller.clothing_items if i['type'] == 'Top']
       bottoms = [i for i in self.controller.clothing_items if i['type'] == 'Bottom']
       shoes = [i for i in self.controller.clothing_items if i['type'] == 'Shoes']
       outerwear = [i for i in self.controller.clothing_items if i['type'] == 'Outerwear']


       # Checks if there are enough items to make suggestions
       if not tops or not bottoms or not shoes:
           tk.Label(self.outfit_frame, text="Not enough items to create outfits.\nAdd at least one Top, Bottom, and Shoes.",
                    bg=BG, fg=MUTED, font=FONT_NORMAL, justify="center").pack(pady=20)
           return


       # Create outfit suggestions
       outfits = []
       attempts = 0
       while len(outfits) < 3 and attempts < 60:
           top = random.choice(tops)
           bottom = random.choice(bottoms)
           shoe = random.choice(shoes)
           outfit = [top, bottom, shoe]
           if weather in ("Cold", "Rainy") and outerwear:
               outfit.append(random.choice(outerwear))
           if not any(self._outfits_equal(outfit, o) for o in outfits):
               outfits.append(outfit)
           attempts += 1


       # Display each outfit suggestion
       for idx, outfit in enumerate(outfits, start=1):
           card = tk.Frame(self.outfit_frame, bg=CARD_BG)
           card.pack(fill="x", padx=6, pady=8)
           tk.Label(card, text=f"Outfit {idx}", font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=TEXT).pack(anchor="w", padx=8, pady=(8,0))




           row = tk.Frame(card, bg=CARD_BG)
           row.pack(fill="x", padx=8, pady=10)
           for item in outfit:
               item_frame = tk.Frame(row, bg=CARD_BG)
               item_frame.pack(side="left", padx=12)
               tk.Label(item_frame, text=item['name'], bg=CARD_BG, fg=TEXT, font=FONT_NORMAL).pack()
               tk.Label(item_frame, text=f"{item['type']}", bg=CARD_BG, fg=MUTED, font=("Segoe UI", 9, "italic")).pack()




   def _outfits_equal(self, a, b):
       def key(x):
           return (x.get("name"), x.get("category"), x.get("type"))
       return all(key(ai) == key(bi) for ai, bi in zip(a, b))




# Run the app
if __name__ == "__main__":
   app = SmartClosetApp()
   app.mainloop()



