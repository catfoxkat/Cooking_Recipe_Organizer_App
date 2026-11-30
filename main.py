import tkinter as tk
from tkinter import ttk
from cr_util import from_rgb
from cr_localization import *
from cr_recipeManager import *
import cr_fileHandler
import typing
from enum import IntEnum

'''
🦊
'''

'''
C. Cooking Recipe Organizer App
This is a digital personal cookbook and kitchen assistant that handles the entire
process of meal preparation, from collecting and organizing recipes to meal planning,
shopping, cooking, inventory management and step-by-step cooking.

1. Custom Recipe Editor Module: allows users to manually create and edit recipe
title, ingredients, add step photos, tag, and categorize custom recipes.

2. Tagging & Categorization Module: organizes recipes by cuisine, meal type
(breakfast, dinner, snack), preparation time, dietary preference (keto, vegan,
gluten-free), and custom collections.

3. Meal Planning & Calendar Module: drag-and-drop calendar interface to assign
recipes to specific dates and meal times.

4. Nutritional Tracking Module: automatically calculates total macro- and micro-
nutrients (calories, protein, carbs, fat) for scheduled meals.

5. Social and Sharing Module: converts recipes or meal plans into clean PDFs,
printable cards, or text formats for record or sharing purposes.

Groups
1, 2 and 5
3 and 4
'''

class OptionType(IntEnum):
    Dropdown = 0
    Checkbox = 1
    Text = 2
    # ColorSelection = 3

cr_fileHandler.init_files_and_directories()

#TODO: this whole colour list will also be put into settings
colours = {
    "nav_bar": "#413131",
    "nav_button": "#FFFFFF",
    "content_frame_wrapper": "#000000",
    "content_frame": "#282828",
    "font": "#FFFFFF"    
}
default_font = ("Consolas", 16, "bold") # multi input so setup this later

#TODO: overwrite this if there is an existing config file
# default fallback settings
app_settings : dict[str, list] = { # each key here must have a matching key in locale for setting labels
    "settings_language": [OptionType.Dropdown, Languages.English],
    # "settings_unit_of_measurement": [OptionType.Dropdown, MeasurementSystem.Metric],
    "settings_app_title": [OptionType.Text, "Cooking Recipe Organizer App"],
    "placeholder_option_false": [OptionType.Checkbox, False],
    "placeholder_option_true": [OptionType.Checkbox, True]
}

app_locale = Localization(app_settings["settings_language"][1]) # safest way to reapply this is to just force a restart
# app_locale.check_completeness()

app_settings_dropdown_options = { # KEY MUST MATCH KEY IN app_settings
    "settings_language": app_locale.get_language_options()
}

class App():
    # app_styles : AppStyles
    nav_bar : tk.Frame
    content_frame_wrapper : tk.Frame

    nav_bar_editor_btn : tk.Button
    nav_bar_planner_tracker_btn : tk.Button
    nav_bar_settings_btn : tk.Button

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cooking Recipe Organizer App")
        self.root.geometry("1200x800")
        self.root.minsize(width=800,height=600) # i am assuming this app won't be run on anything lower

        self.__init_layout()

        self.__init_nav_bar()
        self.__init_recipe_editor()
        self.__init_recipe_categorizer()
        self.__init_meal_planner()
        self.__init_nutrition_tracker()
        self.__init_settings()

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
        self.nav_bar_settings_btn = tk.Button(self.nav_bar, text=app_locale.get("nav_bar_settings_btn"), bg=colours["nav_button"])

        self.nav_bar_recipe_editor_btn.grid(column=0, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_recipe_categorizer_btn.grid(column=1, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_meal_planner_btn.grid(column=2, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_nutrition_tracker_btn.grid(column=3, row=0, sticky=tk.NSEW, padx=4, pady=4)
        self.nav_bar_settings_btn.grid(column=5, row=0, sticky=tk.NSEW, padx=4, pady=4)

        self.nav_bar.columnconfigure(0, weight=1)
        self.nav_bar.columnconfigure(1, weight=1)
        self.nav_bar.columnconfigure(2, weight=1)
        self.nav_bar.columnconfigure(3, weight=1)
        self.nav_bar.columnconfigure(4, weight=4)
        self.nav_bar.columnconfigure(5, weight=1)
        self.nav_bar.rowconfigure(0, weight=1)

        self.nav_bar_recipe_editor_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_recipe_editor_btn"))
        self.nav_bar_recipe_categorizer_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_recipe_categorizer_btn"))
        self.nav_bar_meal_planner_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_meal_planner_btn"))
        self.nav_bar_nutrition_tracker_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_nutrition_tracker_btn"))
        self.nav_bar_settings_btn.bind('<Button-1>', lambda event:self.__set_current_menu(event, "nav_bar_settings_btn"))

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
        self.nav_bar_settings_btn.config(relief="raised", state=tk.ACTIVE)
        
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

            case "nav_bar_settings_btn":
                self.nav_bar_settings_btn.config(relief="sunken", state=tk.DISABLED)
                self.__clear_page()
                self.content_frame_settings.grid()

            case _:
                raise RuntimeError(f"__set_current_menu received unknown sender \"{sender}\"")

    def __clear_page(self) -> None:
        for content_frame in self.content_frame_wrapper.winfo_children():
            if type(content_frame) == tk.Frame:
                content_frame.grid_remove() # this just forgets the placement, disabling frame visibility and usage; grid() will bring it back

    # ----- Page initialization -----

    def __init_recipe_editor(self):
        '''
        TODO:list
        create, view edit recipe
            - insert step (optional image)
            - recipe ingredients
            - recipe title (optional cover)
            (5) export / sharing
        '''
        # -- Layout --
        self.content_frame_recipe_editor = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame_wrapper"], padx=3, pady=3)
        self.content_frame_recipe_editor.grid(column=0, row=0, sticky=tk.NSEW)
        self.content_frame_recipe_editor.grid_propagate(False)

        self.content_frame_recipe_editor.columnconfigure(0, weight=2, pad=3)
        self.content_frame_recipe_editor.columnconfigure(1, weight=1, pad=3)
        self.content_frame_recipe_editor.columnconfigure(2, weight=1, pad=3)

        self.content_frame_recipe_editor.rowconfigure(0, weight=1, pad=3)
        self.content_frame_recipe_editor.rowconfigure(1, weight=1, pad=3)

        # -- Content --
        self.__recipe_editor_setup()

        recipe_browser_canvas = tk.Canvas(self.recipe_browser_frame)
        recipe_steps_canvas = tk.Canvas(self.recipe_steps_frame)
        recipe_ingredients_canvas = tk.Canvas(self.recipe_ingredients_frame)
        for element in [recipe_browser_canvas, recipe_steps_canvas, recipe_ingredients_canvas]:
            vertical_scrollbar = ttk.Scrollbar(element, orient=tk.VERTICAL, command=element.yview)
                        
            element.config(bg=colours["content_frame"], scrollregion=(0,0,0,10000), highlightthickness=0, yscrollcommand=vertical_scrollbar.set)
            vertical_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            element.pack(fill=tk.BOTH, expand=True)


        # test fill data
        # for step in range(400):
        #     new_step = tk.Label(recipe_steps_canvas,text="My step placeholder " + str(step), font=default_font, fg=colours["font"], background=colours["content_frame"])
        #     recipe_steps_canvas.create_window((0,25*step),window=new_step, anchor=tk.NW)
            
        


    def __recipe_editor_setup(self):
        self.recipe_browser_frame = tk.Frame(self.content_frame_recipe_editor, bg="pink")
        self.recipe_browser_frame.grid(column=0, row=0, rowspan=2, sticky=tk.NSEW)
        self.recipe_browser_frame.pack_propagate(False)

        self.recipe_steps_frame = tk.Frame(self.content_frame_recipe_editor, bg="purple")
        self.recipe_steps_frame.grid(column=1, row=0, columnspan=2, sticky=tk.NSEW, padx=(3,0), pady=(0,3))
        self.recipe_steps_frame.pack_propagate(False)

        self.recipe_ingredients_frame = tk.Frame(self.content_frame_recipe_editor, bg="green")
        self.recipe_ingredients_frame.grid(column=1, row=1, sticky=tk.NSEW, padx=(3,0))
        self.recipe_ingredients_frame.pack_propagate(False)

        self.recipe_buttons_wrapper = tk.Frame(self.content_frame_recipe_editor, bg="yellow")
        self.recipe_buttons_wrapper.grid(column=2, row=1, sticky=tk.NSEW, padx=(3,0))


        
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

    def __init_settings(self):
        self.content_frame_settings = tk.Frame(self.content_frame_wrapper, bg=colours["content_frame"], padx=3, pady=3)
        self.content_frame_settings.columnconfigure(0, weight=1)
        self.content_frame_settings.rowconfigure(0, weight=1)
        self.content_frame_settings.grid_propagate(False)

        # tk.frame doesnt have a yscrollcommand config so a canvas is used here instead
        # put things under settings_canvas instead
        scroll_bar_expansion = 25 * (len(app_settings))
        self.settings_canvas = tk.Canvas(self.content_frame_settings, bg=colours["content_frame"], scrollregion=(0,0,0,1000 + scroll_bar_expansion), highlightthickness=0)
        self.settings_canvas.grid(column=0, row=0, sticky=tk.NSEW)
        # self.settings_canvas.grid_propagate(False)

        vertical_scrollbar = ttk.Scrollbar(self.content_frame_settings, orient=tk.VERTICAL, command=self.settings_canvas.yview)

        self.settings_canvas.configure(yscrollcommand=vertical_scrollbar.set)

        vertical_scrollbar.grid(column=1, row=0, sticky='NS') # cant use pack() since it is managed by a grid()
        
        title = tk.Label(self.settings_canvas, text=app_locale.get("nav_bar_settings_btn"), font=default_font, fg=colours["font"], background=colours["content_frame"])
        self.settings_canvas.create_window((0,0), window=title, anchor="nw") # it'd center the title of this but it would require a bunch of work
        
        offset_y = 25
        for index, option in enumerate(app_settings):
            # print(index, option, app_settings[option][0], app_settings[option][1])
            new_option = self.__settings_create_option(option, app_settings[option][0])
            self.settings_canvas.create_window((0, offset_y * (index + 1)), window=new_option, anchor="nw")

        self.content_frame_settings.grid(column=0, row=0, sticky=tk.NSEW)

    def __settings_create_option(self, option_label : str, option_type : OptionType) -> tk.Frame:
        '''
        option_label must match a key in app_settings
        ! OptionType.Dropdown: expects a predefined list[str] for options in app_settings_dropdown_options[option_label]
        '''
        new_option_frame = tk.Frame(self.settings_canvas, bg=colours["content_frame"])
        new_option_frame.grid_columnconfigure(0, weight=1)
        new_option_frame.grid_columnconfigure(1, weight=1)
        new_option_frame.grid_rowconfigure(0, weight=1)

        new_option_input: tk.BaseWidget
        if not app_settings.get(option_label):
            raise RuntimeError(f"__settings_create_option: Invalid option \"{option_label}\"")
        
        current_value : typing.Any = app_settings[option_label][1]

        # print(f"Creating new option: {option_label}, {option_type}, current val: {current_value}")

        new_option_label = tk.Label(new_option_frame, text=app_locale.get(option_label) + ": ", font=default_font, fg=colours["font"], bg=colours["content_frame"])
        new_option_label.grid(column=0, row=0)
        match option_type:
            #TODO: link each input to respective config change
            case OptionType.Dropdown:
                options : list[str] = app_settings_dropdown_options[option_label]
                current_value = options[current_value]
                # reference code: https://www.geeksforgeeks.org/python/dropdown-menus-tkinter/
                # if you want to add user-colour-customization to dropdown, 
                # refer to this https://stackoverflow.com/questions/6178153/how-to-change-menu-background-color-of-tkinters-optionmenu-widget
                #TODO: reminder to take a look at tk.StringVar(), unsure about it
                new_option_input = tk.OptionMenu(new_option_frame, tk.StringVar(value=current_value), *options)
                new_option_input["highlightthickness"] = 0

            case OptionType.Checkbox:
                new_option_input = tk.Checkbutton(new_option_frame, onvalue=True, offvalue=False) #, command=
                if current_value: 
                    new_option_input.select()

            #TODO: add current_value text to textbox (currently doesn't set)
            case OptionType.Text:
                new_option_input = tk.Entry(new_option_frame, bg=colours["content_frame"]) #TODO: fix bug where same values will update all other boxes with same values
                new_option_input.insert(0,current_value)

            case _:
                raise RuntimeError(f"__settings_create_option: Invalid OptionType \"{option_type}\"")

        # checkboxes were left white regardless of user colour settings, so if font is also white, the check will be invisible
        if option_type != OptionType.Checkbox: 
            new_option_input.config(fg=colours["font"])        
        
        new_option_input.config(bg=colours["content_frame"])

        new_option_input.grid(column=1, row=0)

        return new_option_frame

main_window = App()

main_window.root.mainloop()