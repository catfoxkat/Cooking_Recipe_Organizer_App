import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog, tkinter.simpledialog
from tkinter.scrolledtext import ScrolledText
import cr_fileHandler
from pathlib import Path
from cr_recipeManager import Recipe, Ingredient, Units, valid_image
from cr_util import Coordinate, key_from_value, validate_positive_number
from PIL import ImageTk, Image

import typing
import os

colours : dict
NO_ASSET_image_filename = Path(cr_fileHandler.PROJECT_DIRECTORY, "assets", "NOCOVER.png")
units_ingredients_dropdown_options : dict



# constants but could be changed
BROWSER_GRID_COLUMN_COUNT = 4
BROWSER_GRID_SPACING = (12, 12)
RECIPE_STEP_INGREDIENT_ROW_SPACING = 3
RECIPE_STEP_HEIGHT = 75
RECIPE_INGREDIENT_HEIGHT = 75
BROWSER_ITEM_SIZE = (175, 175)
RECIPE_NAME_MAX_LEN = 24

class CustomFrame: #might change the name of this class later but this is actually a tk.canvas
    wrapper_canvas : tk.Canvas
    size_info : tuple[int, int]
    def __init__(self, parent_widget : tk.BaseWidget, size : tuple[int, int]):
        self.wrapper_canvas = tk.Canvas(parent_widget, height=size[0], width=size[1], background=colours["content_frame"])
        self.wrapper_canvas.grid_propagate(False)
        self.size_info = size

class BrowserItem(CustomFrame):
    '''Object should have a reference kept to prevent garbage collector from destroying image! (The garbage collector can delete objects without a reference)'''
    item_label : tk.Label
    image_tk : ImageTk.PhotoImage # reference must be kept or image will be removed
    image_id : int = 0 
    recipe : Recipe

    def __init__(self, parent_widget : tk.BaseWidget, size : tuple[int,int], recipe : Recipe, click_send_to : typing.Callable):
        super().__init__(parent_widget, size)
        self.recipe = recipe
        self.item_label = tk.Label(self.wrapper_canvas, text=self.recipe.name, fg=colours["font"], background="black", anchor=tk.W)
        
        self.set_background_image(NO_ASSET_image_filename) # to optimize this more, preload this specific image in the event most recipes have no cover

        self.wrapper_canvas.columnconfigure(0,weight=1)

        self.wrapper_canvas.rowconfigure(0,weight=6)
        self.wrapper_canvas.rowconfigure(1,weight=1)

        self.item_label.grid(column=0, row=1, sticky=tk.NSEW)

        self.wrapper_canvas.bind("<Button-1>", lambda event: click_send_to(recipe, "Browser item click"))

    def set_background_image(self, image_filename : os.PathLike): # optimization would be to cache the image
        image : Image.Image
        try:
            image = Image.open(image_filename)
        except:
            print(f"Warn: Could not set PhotoImage, given could not be found. {image_filename}")
            return

        image = image.resize(self.size_info)
        self.image_tk = ImageTk.PhotoImage(image)
        image.close()
        if self.image_id != 0:
            self.wrapper_canvas.delete(self.image_id) # prev image is only removed *after* a new one can be put in place
        self.image_id = self.wrapper_canvas.create_image(0, 0, image=self.image_tk, anchor=tk.NW)

class RecipeStep(CustomFrame):
    index_label : tk.Label
    item_label : ScrolledText
    remove_btn : tk.Button
    add_btn : tk.Button
    def __init__(self, root, parent_widget : tk.BaseWidget, step_index : int, recipe_step : str, on_edit : typing.Callable, on_remove : typing.Callable, last : bool, on_add : typing.Callable):
        super().__init__(parent_widget, (RECIPE_STEP_HEIGHT, 0))
        self.wrapper_canvas.columnconfigure(0, weight=1)
        self.wrapper_canvas.columnconfigure(1, weight=128)
        self.wrapper_canvas.rowconfigure(0, weight=1)
        self.wrapper_canvas.rowconfigure(1, weight=1)
        self.wrapper_canvas.rowconfigure(2, weight=1)
        root.update_idletasks()
        self.wrapper_canvas.config(width=parent_widget.winfo_width())

        self.index_label = tk.Label(self.wrapper_canvas, fg=colours["font"], background=colours["recipe_step_bg"], text=step_index, anchor=tk.NW)
        self.index_label.grid(column=0, row=0, sticky=tk.NSEW)
        self.index_label.grid_propagate(False)

        self.step_label = ScrolledText(self.wrapper_canvas, fg=colours["font"], background=colours["recipe_step_bg"])
        self.step_label.grid(column=1, row=0, rowspan=3, sticky=tk.NSEW)
        self.step_label.grid_propagate(False)

        self.step_label.bind('<KeyRelease>', lambda e: on_edit(step_index - 1, self.step_label.get("1.0", tk.END)))

        self.remove_btn = tk.Button(self.wrapper_canvas, fg=colours["font"], background=colours["delete_btn"], text="X")
        self.remove_btn.grid(column=0, row=1, rowspan=2, sticky=tk.NSEW)
        self.remove_btn.grid_propagate(False)

        self.remove_btn.bind('<Button-1>', lambda e: on_remove(step_index - 1))

        if last:
            self.add_step_button = tk.Button(self.wrapper_canvas, fg=colours["font"], background=colours["add_btn"], text="+")
            self.remove_btn.grid(column=0, row=1, rowspan=1, sticky=tk.NSEW)
            self.add_step_button.grid(column=0, row=2, sticky=tk.NSEW)
            self.add_step_button.grid_propagate(False)
            self.add_step_button.bind('<Button-1>', lambda e: on_add())

        self.step_label.insert(tk.INSERT, recipe_step)

class IngredientItem(CustomFrame):
    index_label : tk.Label
    item_label : tk.Entry
    remove_btn : tk.Button
    add_btn : tk.Button

    index : int
    ingredient : Ingredient
    on_edit : typing.Callable
    def __init__(self, root, parent_widget : tk.BaseWidget, ingredient_index : int, ingredient : Ingredient, on_edit : typing.Callable, on_remove : typing.Callable, last : bool, on_add : typing.Callable, validate_positive_number_command : tuple[str, str]):
        super().__init__(parent_widget, (RECIPE_INGREDIENT_HEIGHT, 0))
        self.wrapper_canvas.columnconfigure(0, weight=1)
        self.wrapper_canvas.columnconfigure(1, weight=32) # amount
        self.wrapper_canvas.columnconfigure(2, weight=32) # unit
        self.wrapper_canvas.columnconfigure(3, weight=32) # name

        self.wrapper_canvas.rowconfigure(0, weight=1)
        self.wrapper_canvas.rowconfigure(1, weight=1)
        self.wrapper_canvas.rowconfigure(2, weight=1)
        root.update_idletasks()
        self.wrapper_canvas.config(width=parent_widget.winfo_width())

        self.index_label = tk.Label(self.wrapper_canvas, fg=colours["font"], background=colours["recipe_step_bg"], text=ingredient_index, anchor=tk.NW)
        self.index_label.grid(column=0, row=0, sticky=tk.NSEW)
        self.index_label.grid_propagate(False)

        self.ingredient = ingredient

        self.amount_entry = tk.Entry(self.wrapper_canvas, fg=colours["font"], background=colours["recipe_step_bg"], validate="key", validatecommand=validate_positive_number_command)
        self.amount_entry.grid(column=1, row=0, rowspan=3, sticky=tk.NSEW)
        self.amount_entry.grid_propagate(False)

        self.current_value : str = units_ingredients_dropdown_options[ingredient.unit_type]

        clicked = tk.StringVar(value=self.current_value)
        clicked.trace_add("write", lambda _,__,___: self.__update_ingredient) #type: ignore
        
        self.ingredient_unit_dropdown = ttk.Combobox(self.wrapper_canvas, values=list(units_ingredients_dropdown_options.values()), state="readonly")
        self.ingredient_unit_dropdown.grid(column=2, row=0, rowspan=3, sticky=tk.NSEW)
        self.ingredient_unit_dropdown.set(units_ingredients_dropdown_options[ingredient.unit_type])
        self.ingredient_unit_dropdown.grid_propagate(False)

        self.ingredient_name_entry = tk.Entry(self.wrapper_canvas, fg=colours["font"], background=colours["recipe_step_bg"])
        self.ingredient_name_entry.grid(column=3, row=0, rowspan=3, sticky=tk.NSEW)
        self.ingredient_name_entry.grid_propagate(False)

        self.amount_entry.bind('<KeyRelease>', lambda e: self.__update_ingredient())

        self.ingredient_unit_dropdown.bind('<<ComboboxSelected>>', lambda e: self.__update_ingredient())
        
        self.ingredient_name_entry.bind('<KeyRelease>', lambda e: self.__update_ingredient())

        self.remove_btn = tk.Button(self.wrapper_canvas, fg=colours["font"], background=colours["delete_btn"], text="X")
        self.remove_btn.grid(column=0, row=1, rowspan=2, sticky=tk.NSEW)
        self.remove_btn.grid_propagate(False)

        self.remove_btn.bind('<Button-1>', lambda e: on_remove(ingredient_index - 1))

        if last:
            self.add_step_button = tk.Button(self.wrapper_canvas, fg=colours["font"], background=colours["add_btn"], text="+")
            self.remove_btn.grid(column=0, row=1, rowspan=1, sticky=tk.NSEW)
            self.add_step_button.grid(column=0, row=2, sticky=tk.NSEW)
            self.add_step_button.grid_propagate(False)
            self.add_step_button.bind('<Button-1>', lambda e: on_add(Ingredient("",0,Units.none)))

        self.index = ingredient_index - 1
        self.on_edit = on_edit
        self.ingredient_name_entry.insert(tk.INSERT, ingredient.name)
        self.amount_entry.insert(tk.INSERT, str(ingredient.amount))

    def __update_ingredient(self) -> None:
        self.ingredient.name =  self.ingredient_name_entry.get()
        self.ingredient.amount = float(self.amount_entry.get()) if self.amount_entry.get() != "." and not self.amount_entry.get().count(".") > 1 and len(self.amount_entry.get()) else 0
        self.ingredient.unit_type = Units(key_from_value(units_ingredients_dropdown_options, self.ingredient_unit_dropdown.get()))
        self.on_edit(self.index, self.ingredient)

class DialogueConfirm(tkinter.simpledialog.Dialog):
    '''Use class attribute ".confirm" to determine yes(True) or no(false)'''
    confirm : bool = False

    def __init__(self, parent, title, msg=""):
        self.msg = msg
        super().__init__(parent, title)

    def body(self, master):
        tk.Label(master, text=self.msg).pack()

    def _ok(self):
        self.confirm = True
        super().ok()

    def buttonbox(self):
        box = tk.Frame(self)
        tk.Button(box, text=locale("yes"), width=10, command=self._ok, default=tk.ACTIVE).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(box, text=locale("no"), width=10, command=self.cancel).pack(side=tk.LEFT, padx=5, pady=5)
        box.pack()

    def apply(self) -> bool: # type: ignore
        return self.confirm

class PopupInfo(tkinter.simpledialog.Dialog):
    confirm : bool = False
    def __init__(self, parent, msg):
        self.msg = msg
        super().__init__(parent, "Info")

    def body(self, master):
        tk.Label(master, text=self.msg).pack()


    def buttonbox(self):
        box = tk.Frame(self)
        tk.Button(box, text=locale("ok"), width=10, command=self.ok, default=tk.ACTIVE).pack(side=tk.LEFT, padx=5, pady=5)        
        box.pack()

# refer to App.__show_recipe() for explanation 
# def set_canvas_width(widget_list : list[tk.Canvas], new_width : int):
#     for widget in widget_list:
#         widget.config(width=new_width)

def kill_all_children(widget : tk.BaseWidget):
    for child in widget.winfo_children():
        child.destroy()

class RecipeEditor:
    recipe_browser_reference : list[BrowserItem] = []
    recipe_step_reference : list[RecipeStep] = []
    recipe_ingredient_reference : list[IngredientItem] = []
    
    def __init__(self, root, body, di_locale : typing.Callable, colours_dict, app_default_font):
        global locale
        locale = di_locale
        global units_ingredients_dropdown_options
        units_ingredients_dropdown_options = {x : locale(x) for x in list(Units)[:12]}
        self.validate_positive_number_command = (root.register(validate_positive_number), "%P") #%P gives the post edit string

        self.root = root
        self.body = body
        self.body.columnconfigure(0, weight=2, pad=3)
        self.body.columnconfigure(1, weight=1, pad=3)
        self.body.columnconfigure(2, weight=1, pad=3)

        self.body.rowconfigure(0, weight=1, pad=3)
        self.body.rowconfigure(1, weight=8, pad=3)
        self.body.rowconfigure(2, weight=8, pad=3)

        locale = locale

        global colours
        colours = colours_dict

        global default_font
        default_font = app_default_font

        # -- Content --
        self.__recipe_editor_setup()

        self.__populate_recipe_browser()


    
    def __recipe_editor_setup(self):
        self.recipe_browser_search_bar_frame = tk.Frame(self.body, bg="red")
        self.recipe_browser_search_bar_frame.grid(column=0, row=0, sticky=tk.NSEW, pady=(0,3))
        self.recipe_browser_search_bar_frame.grid_propagate(False)

        self.recipe_title_frame = tk.Frame(self.body, bg=colours["content_frame"])
        self.recipe_title_frame.grid(column=1, row=0, columnspan=2, sticky=tk.NSEW, pady=(0,3))
        self.recipe_title_frame.grid_propagate(False)

        self.recipe_title_frame.columnconfigure(0, weight=16)
        self.recipe_title_frame.columnconfigure(1, weight=1)
        self.recipe_title_frame.rowconfigure(0, weight=1)

        self.recipe_title = tk.Label(self.recipe_title_frame, bg=colours["content_frame"], fg=colours["font"], text=f"{locale("selected_recipe")}:", font=default_font, anchor=tk.W)
        self.recipe_title.grid(column=0, row=0, sticky=tk.NSEW)
        self.recipe_title.grid_propagate(False)

        self.create_new_recipe_btn = tk.Button(self.recipe_title_frame, bg=colours["content_frame"], fg=colours["font"], text=locale("new_recipe"), font=default_font, command=self.__create_new_recipe)
        self.create_new_recipe_btn.grid(column=1, row=0, sticky=tk.NSEW)
        self.create_new_recipe_btn.grid_propagate(False)

        self.recipe_browser_frame = tk.Frame(self.body, bg="pink")
        self.recipe_browser_frame.grid(column=0, row=1, rowspan=2, sticky=tk.NSEW)
        self.recipe_browser_frame.grid_propagate(False)
        
        self.recipe_steps_frame = tk.Frame(self.body, bg="purple")
        self.recipe_steps_frame.grid(column=1, row=1, columnspan=2, sticky=tk.NSEW, padx=(3,0), pady=(0,3))
        self.recipe_steps_frame.grid_propagate(False)

        self.recipe_ingredients_frame = tk.Frame(self.body, bg="green")
        self.recipe_ingredients_frame.grid(column=1, row=2, sticky=tk.NSEW, padx=(3,0))
        self.recipe_ingredients_frame.grid_propagate(False)

        self.recipe_buttons_wrapper = tk.Frame(self.body, bg=colours["content_frame"])
        self.recipe_buttons_wrapper.grid(column=2, row=2, sticky=tk.NSEW, padx=(3,0))
        self.recipe_buttons_wrapper.grid_propagate(False)

        self.recipe_buttons_wrapper.columnconfigure(0, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(0, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(1, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(2, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(3, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(4, weight=1)
        self.recipe_buttons_wrapper.rowconfigure(5, weight=4)
        self.recipe_buttons_wrapper.rowconfigure(6, weight=1)

        self.set_recipe_name = tk.Button(self.recipe_buttons_wrapper, name="set_recipe_name", command=self.__set_recipe_name)
        self.import_recipe_btn = tk.Button(self.recipe_buttons_wrapper, name="import_recipe_btn", command=self.__import_recipe)
        self.export_recipe_btn = tk.Button(self.recipe_buttons_wrapper, name="export_recipe_btn", command=self.__export_recipe)
        self.set_image_cover_btn = tk.Button(self.recipe_buttons_wrapper, name="set_image_cover_btn", command=self.__set_image_cover)
        self.save_recipe_btn = tk.Button(self.recipe_buttons_wrapper, name="save_recipe_btn", command=self.__save_recipe)
        self.delete_recipe_btn = tk.Button(self.recipe_buttons_wrapper, name="delete_recipe_btn", command=self.__delete_recipe)

        for index, btn in enumerate([self.set_recipe_name, self.import_recipe_btn, self. export_recipe_btn, self.set_image_cover_btn, self.save_recipe_btn, None, self.delete_recipe_btn]):
            if btn == None:
                continue
            btn.configure(text=locale(btn.winfo_name()), bg=colours["content_frame"], fg=colours["font"], font=default_font)
            btn.grid(column=0, row=index, sticky=tk.NSEW)
            btn.grid_propagate(False)

        self.recipe_browser_canvas = tk.Canvas(self.recipe_browser_frame)
        self.recipe_steps_canvas = tk.Canvas(self.recipe_steps_frame)
        self.recipe_ingredients_canvas = tk.Canvas(self.recipe_ingredients_frame)

        # add a scrollbar for the canvas in each frames, this frame(canvas, scrollbar) ~should~ be turned into a function
        canvas_list : list[tk.Canvas] = [self.recipe_browser_canvas, self.recipe_steps_canvas, self.recipe_ingredients_canvas]
        for index, element in enumerate([self.recipe_browser_frame, self.recipe_steps_frame, self.recipe_ingredients_frame]):
            element.columnconfigure(0, weight=64)
            element.columnconfigure(1, weight=1)
            element.rowconfigure(0, weight=1)

            vertical_scrollbar = ttk.Scrollbar(element, orient=tk.VERTICAL, command=canvas_list[index].yview)
            canvas_list[index].config(bg=colours["content_frame"], scrollregion=(0,0,0,10000), highlightthickness=0, yscrollcommand=vertical_scrollbar.set)
            canvas_list[index].grid(column=0, row=0, sticky=tk.NSEW)
            vertical_scrollbar.grid(column=1, row=0, sticky=tk.NSEW) 

    def __populate_recipe_browser(self): #ISSUE: there is a leak somewhere that causes the program to take longer to close, however, it does not appear to influence actual memory usage
        self.__clear_recipe_browser()

        recipes : list[Recipe] = []
        recipes_dict = cr_fileHandler.get_recipes()
        for recipe_name in recipes_dict:
            parsed_recipe = Recipe.from_json(recipe_name, recipes_dict[recipe_name])

            if parsed_recipe == None:
                print(f"{recipe_name} could not be parsed.")
                continue

            recipes.append(parsed_recipe)

        position_offset = Coordinate(BROWSER_GRID_SPACING[0], BROWSER_GRID_SPACING[1])
        grid_position_x = 0
        recipe : Recipe
        
        for recipe in recipes:
            new_item = BrowserItem(self.recipe_browser_canvas, BROWSER_ITEM_SIZE, recipe, self.__show_recipe)
            if recipe.image_filename != "":
                new_item.set_background_image(Path(cr_fileHandler.RECIPE_IMAGES_DIRECTORY, recipe.image_filename))
            self.recipe_browser_canvas.create_window(position_offset.get(), window=new_item.wrapper_canvas, anchor=tk.NW)

            self.recipe_browser_reference.append(new_item)

            if grid_position_x == BROWSER_GRID_COLUMN_COUNT - 1: # reached the end of col, next row
                grid_position_x = 0
                position_offset.x = 0 + BROWSER_GRID_SPACING[0]
                position_offset.y += BROWSER_ITEM_SIZE[1] + BROWSER_GRID_SPACING[1]
                continue

            position_offset.x += BROWSER_ITEM_SIZE[0] + BROWSER_GRID_SPACING[0]
            grid_position_x += 1

    def __create_new_recipe(self):
        self.__clear_recipe_details()
        new_recipe = Recipe("My new recipe")
        self.selected_recipe = new_recipe # show recipe already sets it but its needed here

        if not self.__set_recipe_name(): # cancel creation if name input is cancelled
            return
        # print()
        self.__show_recipe(self.selected_recipe, "__create_new_recipe")

    def __show_recipe(self, recipe : Recipe, log_source="Unspecified"):
        print(f"Show recipe {recipe.name}. from {log_source}")
        self.__clear_recipe_details()
        self.selected_recipe = recipe

        self.recipe_title.config(text=f"{locale("selected_recipe")}: {recipe.name}")

        y_offset = 0
        if not len(recipe.steps):
            self.__add_step()
        
        for index, step in enumerate(recipe.steps):
            # as code is still running, the step isn't scaled until code execution is completed. 
            # the fix is to tell tkinter to let the ui continue first before continuing the code here.
            self.root.update_idletasks() 
            last = False
            if index == len(recipe.steps) - 1:
                last = True

            new_step = RecipeStep(self.root, self.recipe_steps_canvas, index + 1, step, self.__edit_step, self.__remove_step, last, self.__add_step)
            y_coordinate = y_offset + sum([element.wrapper_canvas.winfo_reqheight() for element in self.recipe_step_reference[:index]]) # count total height of frames before current step
            
            self.recipe_steps_canvas.create_window((0, y_coordinate), window=new_step.wrapper_canvas, anchor=tk.NW)
            
            self.recipe_step_reference.append(new_step)
            y_offset += RECIPE_STEP_INGREDIENT_ROW_SPACING

        y_offset = 0
        if not len(recipe.ingredients):
            self.__add_ingredient(Ingredient("ingredient_name",0, Units.none))
        for index, ingredient in enumerate(recipe.ingredients):
            self.root.update_idletasks() 
            last = False
            if index == len(recipe.ingredients) - 1:
                last = True

            new_recipe = IngredientItem(self.root, self.recipe_ingredients_canvas, index + 1, ingredient, self.__edit_ingredient, self.__remove_ingredient, last, self.__add_ingredient, self.validate_positive_number_command)
            y_coordinate = y_offset + sum([element.wrapper_canvas.winfo_reqheight() for element in self.recipe_ingredient_reference[:index]])
            
            self.recipe_ingredients_canvas.create_window((0, y_coordinate), window=new_recipe.wrapper_canvas, anchor=tk.NW)
            
            self.recipe_ingredient_reference.append(new_recipe)
            y_offset += RECIPE_STEP_INGREDIENT_ROW_SPACING
        
        # this is a fix to let the steps resize automatically, it is however, extremely non-performant so the current answer is to just click and load the recipe again
        # self.recipe_steps_canvas.bind("<Configure>", lambda event: set_canvas_width([frame.wrapper_canvas for frame in self.recipe_step_reference], event.width))

    def __clear_recipe_browser(self):
        self.recipe_browser_canvas.delete("all")
        self.recipe_browser_reference.clear()
        kill_all_children(self.recipe_browser_canvas)

    def __clear_recipe_details(self):
        self.selected_recipe = None
        self.recipe_title.config(text=f"{locale("selected_recipe")}: ")

        self.recipe_steps_canvas.delete("all")
        self.recipe_step_reference.clear()
        kill_all_children(self.recipe_steps_canvas)

        self.recipe_ingredients_canvas.delete("all")
        self.recipe_ingredient_reference.clear()
        kill_all_children(self.recipe_ingredients_canvas)


    def __refresh_recipe_editor(self, val=0):
        '''
        [0]: Both
        [1]: Details only
        [2]: Browser
        '''
        if val == 0 or val == 1:
            self.__clear_recipe_browser()
        if val == 0 or val == 2:
            self.__clear_recipe_details()
            self.__populate_recipe_browser()

    # Steps field
    
    def is_recipe_selected(self, log_source="unspecified") -> bool:
        if hasattr(self, "selected_recipe"):
            return True
        print(f"WARN: No recipe selected. from {log_source}")
        return False
    
    def __edit_step(self, index : int, new_step : str):
        if not self.is_recipe_selected("__edit_step"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.steps[index] = new_step

    def __remove_step(self, index : int):
        if not self.is_recipe_selected("__remove_step"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.steps.pop(index)
        self.__show_recipe(self.selected_recipe, "__remove_step")

    def __add_step(self):
        if not self.is_recipe_selected("__add_step"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.steps.append("")
        self.__show_recipe(self.selected_recipe, "__add_step")

    # Ingredients field

    def __edit_ingredient(self, index : int, ingredient : Ingredient):
        if not self.is_recipe_selected("__edit_ingredient"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.ingredients[index] = ingredient

    def __remove_ingredient(self, index : int):
        if not self.is_recipe_selected("__remove_ingredient"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.ingredients.pop(index)
        self.__show_recipe(self.selected_recipe, "__remove_ingredient")

    def __add_ingredient(self, ingredient : Ingredient):
        if not self.is_recipe_selected("__add_ingredient"):
            return
        assert self.selected_recipe is not None
        self.selected_recipe.ingredients.append(ingredient)
        self.__show_recipe(self.selected_recipe, "__add_ingredient")



    def __set_recipe_name(self) -> bool:
        if not self.is_recipe_selected("__set_recipe_name"):
            PopupInfo(self.root, locale("no_recipe_selected"))
            return False
        assert self.selected_recipe is not None
        while True:
            name = tkinter.simpledialog.askstring("Recipe name","Enter name for recipe.\nMust be 1-24 characters long")
            # print(name)
            if name == None:
                return False
            if len(name) > 0 and len(name) < 24:
                cr_fileHandler.remove_recipe(self.selected_recipe.name)
                self.selected_recipe.name = name
                cr_fileHandler.add_recipe(self.selected_recipe)
                self.__refresh_recipe_editor(0)
                
                # print(self.selected_recipe.name)
                
                return True
        

    def __import_recipe(self):
        file_path = tkinter.filedialog.askopenfilename(defaultextension='.json',filetypes=[('JSON file','*.json')])
        if file_path == "" or file_path == None:
            return
        # print(file_path)
        existing_recipes : dict[str, dict[str, typing.Any]] = cr_fileHandler.get_recipes()

        result : str
        recipes : dict[str, dict[str, typing.Any]] | None 
        result, recipes = cr_fileHandler.get_recipes_from(file_path)
        if not recipes:
            PopupInfo(self.root, result[0])
            return

        imported_count : int = 0
        for recipe_name in recipes:
            if recipe_name in existing_recipes.keys():
                if not DialogueConfirm(self.root, "", locale("overwrite_existing_recipe").format(recipe_name=recipe_name)).confirm:
                    continue
            new_recipe = Recipe.from_json(recipe_name, recipes[recipe_name])
            if not new_recipe:
                PopupInfo(self.root, locale("fail_import_recipe").format(recipe_name=recipe_name))
                continue
            cr_fileHandler.add_recipe(new_recipe)
            imported_count += 1
        PopupInfo(self.root, locale("show_imported_count").format(imported_count=str(imported_count)))

        self.__refresh_recipe_editor(2)



    
    def __export_recipe(self):
        if not self.is_recipe_selected():
            PopupInfo(self.root, locale("no_recipe_selected"))
            return
        assert self.selected_recipe is not None
        # pass
        directory_path = tkinter.filedialog.askdirectory()
        if directory_path == "" or directory_path == None:
            return
        # print(directory_path)

        PopupInfo(self.root, cr_fileHandler.export_recipe(self.selected_recipe, directory_path))



    def __set_image_cover(self):
        if not self.is_recipe_selected("__set_image_cover"):
            PopupInfo(self.root, locale("no_recipe_selected"))
            return
        assert self.selected_recipe is not None # type hinter doesn't detect the check above so assert its not None

        file_path = tkinter.filedialog.askopenfilename()

        if file_path == "" or file_path == None:
            return
        
        if not valid_image(cr_fileHandler.get_file_extension(file_path)):
            PopupInfo(self.root, locale("unsupported_filetype"))
            return

        local_copy = cr_fileHandler.create_local_image(file_path, self.selected_recipe.name)

        if not local_copy:
            PopupInfo(self.root, locale("error_fail_local_image"))
            return
        # print(str(local_copy))
        self.selected_recipe.image_filename = str(local_copy)
        PopupInfo(self.root, locale("success_image_add"))
        

    def __save_recipe(self):
        if not self.is_recipe_selected("__save_recipe"):
            PopupInfo(self.root, locale("no_recipe_selected"))
            return
        assert self.selected_recipe is not None
        print(self.selected_recipe.pack_data())
        if self.selected_recipe.name == "" or self.selected_recipe.name == None:
            print("LOG: Cannot save recipe without a name.")
            return
        
        cr_fileHandler.add_recipe(self.selected_recipe)
        PopupInfo(self.root, locale("success_save"))

        self.__refresh_recipe_editor(2)

    def __delete_recipe(self):
        if not self.is_recipe_selected("__delete_recipe"):
            PopupInfo(self.root, locale("no_recipe_selected"))
            return
        assert self.selected_recipe is not None
    
        if self.selected_recipe.name == "" or self.selected_recipe.name == None:
            print("LOG: Cannot delete recipe without a name.")
            return

        if not DialogueConfirm(self.root, title=f"{locale("confirm_delete")}?").confirm:
            return

        cr_fileHandler.remove_recipe(self.selected_recipe.name)

        self.__refresh_recipe_editor()