import tkinter as tk
from tkinter import ttk


from cr_recipeEditor import RecipeEditor

import typing

from cr_localization import *
from cr_recipeManager import *
# cr_fileHandler already imported by cr_recipeManager

cr_fileHandler.init_files_and_directories()

#TODO: this whole colour list will also be put into settings
colours = {
    "nav_bar": "#413131",
    "nav_button": "#FFFFFF",
    "content_frame_wrapper": "#000000",
    "content_frame": "#282828",
    "font": "#FFFFFF",
    "recipe_step_bg": "#282828",
    "add_btn":"#00FF15",
    "delete_btn": "#FF0000"
}

# default fallback settings
app_settings : dict[str, typing.Any] = {
    "settings_language": Languages.English,
    "settings_app_title": "Cooking Recipe Organizer App",
}

app_locale = Localization(app_settings["settings_language"]) # safest way to reapply this is to just force a restart
# app_locale.check_completeness()

class App:
    nav_bar : tk.Frame
    content_frame_wrapper : tk.Frame

    nav_bar_editor_btn : tk.Button
    nav_bar_planner_tracker_btn : tk.Button
    nav_bar_settings_btn : tk.Button

    selected_recipe : Recipe | None

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cooking Recipe Organizer App")
        self.root.geometry("1200x800")
        self.root.minsize(width=800,height=600) # i am assuming this app won't be run on anything lower

        self.default_font = ("Consolas", 16, "bold") # multi input so setup this later

        self.__init_layout()

        self.__init_nav_bar()
        self.__init_recipe_editor()
        self.__init_recipe_categorizer()
        self.__init_meal_planner()
        self.__init_nutrition_tracker()

        self.__set_current_menu(None, "nav_bar_recipe_editor_btn") # you can change this to the page you are actively coding on


    def __init_layout(self):
        self.main_frame = tk.Frame(self.root, bg="black")
        self.nav_bar = tk.Frame(self.main_frame, bg=colours["nav_bar"])
        self.content_frame_wrapper = tk.Frame(self.main_frame, bg=colours["content_frame_wrapper"], padx=1, pady=1)

        self.main_frame.grid(column=0, row=0, sticky=tk.NSEW)
        self.nav_bar.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_wrapper.grid(column=0, row=1, sticky=tk.NSEW)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=15)

        self.content_frame_wrapper.columnconfigure(0, weight=1)
        self.content_frame_wrapper.rowconfigure(0, weight=1)

    # ----- Page navigation -----

    def __init_nav_bar(self):
        self.nav_bar_recipe_editor_btn = tk.Button(self.nav_bar, text=app_locale.get("nav_bar_recipe_editor_btn"), bg=colours["nav_button"])
        self.nav_bar_recipe_categorizer_btn = tk.Button(self.nav_bar, text=app_locale.get("nav_bar_recipe_categorizer_btn"), bg=colours["nav_button"])
        self.nav_bar_meal_planner_btn = tk.Button(self.nav_bar, text=app_locale.get("nav_bar_meal_planner_btn"), bg=colours["nav_button"])
        self.nav_bar_nutrition_tracker_btn = tk.Button(self.nav_bar, text=app_locale.get("nav_bar_nutrition_tracker_btn"), bg=colours["nav_button"])

        self.nav_bar_recipe_editor_btn.grid(column=0, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_recipe_categorizer_btn.grid(column=1, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_meal_planner_btn.grid(column=2, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_nutrition_tracker_btn.grid(column=3, row=0, sticky=tk.NSEW, padx=4, pady=4)

        self.nav_bar.columnconfigure(0, weight=1)
        self.nav_bar.columnconfigure(1, weight=1)
        self.nav_bar.columnconfigure(2, weight=1)
        self.nav_bar.columnconfigure(3, weight=1)
        self.nav_bar.columnconfigure(4, weight=4)
        self.nav_bar.rowconfigure(0, weight=1)

        self.nav_bar_recipe_editor_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_recipe_editor_btn"))
        self.nav_bar_recipe_categorizer_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_recipe_categorizer_btn"))
        self.nav_bar_meal_planner_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_meal_planner_btn"))
        self.nav_bar_nutrition_tracker_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_nutrition_tracker_btn"))

    def __set_current_menu(self, event, sender : str) -> None: # TODO: the event var is passed but currently unused, can remove later during cleanup
        '''
        How it works is that it receives what nav button was pressed, disables it, 
        grid_remove()s all child widgets under content_frame_wrapper 
        before doing grid() on the desired content_frame
        '''
        self.nav_bar_recipe_editor_btn.config(relief="raised", state=tk.ACTIVE)
        self.nav_bar_recipe_categorizer_btn.config(relief="raised", state=tk.ACTIVE)
        self.nav_bar_meal_planner_btn.config(relief="raised", state=tk.ACTIVE)
        self.nav_bar_nutrition_tracker_btn.config(relief="raised", state=tk.ACTIVE)
        
        match sender:
            case "nav_bar_recipe_editor_btn":
                self.nav_bar_recipe_editor_btn.config(relief="sunken", state=tk.DISABLED)
                self.__clear_page()
                self.content_frame_recipe_editor.grid()

            case "nav_bar_recipe_categorizer_btn":
                self.nav_bar_recipe_categorizer_btn.config(relief="sunken", state=tk.DISABLED)
                self.__clear_page()
                self.content_frame_recipe_categorizer.grid()

            case "nav_bar_meal_planner_btn":
                self.nav_bar_meal_planner_btn.config(relief="sunken", state=tk.DISABLED)
                self.__clear_page()
                self.content_frame_meal_planner.grid()

            case "nav_bar_nutrition_tracker_btn":
                self.nav_bar_nutrition_tracker_btn.config(relief="sunken", state=tk.DISABLED)
                self.__clear_page()
                self.content_frame_nutrition_tracker.grid()

            case _:
                raise RuntimeError(f"__set_current_menu received unknown sender \"{sender}\"")

    def __clear_page(self) -> None:
        for content_frame in self.content_frame_wrapper.winfo_children():
            if type(content_frame) == tk.Frame:
                content_frame.grid_remove() # this just forgets the placement, disabling frame visibility and usage; grid() will bring it back

    # ----- Page initialization -----

    def __init_recipe_editor(self):
        # -- Layout --
        self.content_frame_recipe_editor = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame_wrapper"], padx=3, pady=3)
        self.content_frame_recipe_editor.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_recipe_editor.grid_propagate(False)

        RecipeEditor(self.root, self.content_frame_recipe_editor, app_locale.get, colours, self.default_font)

    

    def __init_recipe_categorizer(self):
        self.content_frame_recipe_categorizer = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame"], padx=3, pady=3)
        self.content_frame_recipe_categorizer.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_recipe_categorizer.pack_propagate(False)

        self.content_frame_recipe_categorizer.rowconfigure(0, weight=1)
        self.content_frame_recipe_categorizer.columnconfigure(0, weight=1)
        
        
        

    def __init_meal_planner(self):
        self.content_frame_meal_planner = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame"], padx=3, pady=3)
        self.content_frame_meal_planner.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_meal_planner.grid_propagate(False)

        self.content_frame_meal_planner.columnconfigure(0, weight=1)
        self.content_frame_meal_planner.columnconfigure(1, weight=1)
        self.content_frame_meal_planner.columnconfigure(2, weight=1)

        self.content_frame_meal_planner.rowconfigure(0, weight=1)
        self.content_frame_meal_planner.rowconfigure(1, weight=1)
        self.content_frame_meal_planner.rowconfigure(2, weight=1)
        
        new_label = tk.Label(self.content_frame_meal_planner, text="meal planner stuff")
        new_label.grid(column=1, row=1, sticky=tk.NSEW)

    def __init_nutrition_tracker(self):
        self.content_frame_nutrition_tracker = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame"], padx=3, pady=3)
        self.content_frame_nutrition_tracker.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_nutrition_tracker.grid_propagate(False)

        self.content_frame_nutrition_tracker.columnconfigure(0, weight=1)
        self.content_frame_nutrition_tracker.columnconfigure(1, weight=1)
        self.content_frame_nutrition_tracker.columnconfigure(2, weight=1)
        self.content_frame_nutrition_tracker.columnconfigure(3, weight=1)
        self.content_frame_nutrition_tracker.columnconfigure(4, weight=1)

        self.content_frame_nutrition_tracker.rowconfigure(0, weight=1)
        self.content_frame_nutrition_tracker.rowconfigure(1, weight=1)
        self.content_frame_nutrition_tracker.rowconfigure(2, weight=1)
        
        new_label = tk.Label(self.content_frame_nutrition_tracker, text="very nutritious")
        new_label.grid(column=2, row=0, columnspan=2, rowspan=3, sticky=tk.NSEW)

main_window = App()
main_window.root.mainloop()