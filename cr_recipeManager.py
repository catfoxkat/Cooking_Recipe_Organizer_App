from enum import Enum, StrEnum
from pathlib import Path
import cr_fileHandler
import typing
# from dataclasses import dataclass # could be used as an alt as structs

# the strings are meant to be valid translation keys, convert through app_locale.get()
class Diets(StrEnum): 
    Vegeterian = "diet_vegeterian"
    Vegan = "diet_vegan"
    Lactose_Intolerant = "diet_lactose_intolerant"
    Gluten_Intolerant = "diet_gluten_intolerant"
    Kosher = "diet_kosher"
    Keto = "diet_keto"
    Diabetes = "diet_diabetes"
    Dairy_Free = "diet_dairy_free"
    Halal = "diet_halal"

class Units(StrEnum): # 0 - 11 are ingredient measurements
    none = "none"
    Teaspoon = "unit_teaspoon"
    Dessertspoon = "unit_dessertspoon"
    Tablespoon = "unit_tablespoon"
    FluidOunce = "unit_fluidounce"
    Cup = "unit_cup"
    Pint = "unit_pint"
    Quart = "unit_quart"
    Gallon = "unit_gallon"
    MilliGram = "unit_milli_gram"
    Gram = "unit_gram"
    Millilitre = "unit_millilitre" #12

    Second = "unit_second"
    Minute = "unit_minute"
    Hour = "unit_hour"
    Kcal = "unit_kcal"
    IU = "unit_internation_unit"
    
class Nutrition(StrEnum):
    Carbohydrates = "nutrition_carbohydrates"
    Proteins = "nutrition_proteins"
    Fats = "nutrition_fats"
    Vitamins = "nutrition_vitamins"
    Minerals = "nutrition_minerals"
    DietaryFibre = "nutrition_dietary_fibre"
    Water = "nutrition_water"
    Calories = "nutrition_calories"

class UnitStruct:
    def __init__(self, name : str, amount : float, unit_type : Units):
        self.name : str = name
        self.amount : float = amount
        self.unit_type : Units = unit_type

    def pack_data(self):
        return {
            "name": self.name,
            "amount": self.amount,
            "unit_type": self.unit_type
        }

# 2 classes here are just renamed derivatives of the UnitStruct class so code is more legible
class Ingredient(UnitStruct):
    pass    

class NutritionalData(UnitStruct):
    pass


image_type_list = ["png", "jpg", "jpeg", "avif", "bmp", "gif", "webp"] #this could be moved to cr_fileHandler
def valid_image(extension : str) -> bool:
    if extension.lower() in image_type_list: # on MAC and Windows, file extensions are case insensitive but it is otherwise on linux!
        return True
    return False

class Recipe:
    def __init__(self, name : str):
        # apparently all class variables are shared among other of the same class 
        # (exp: list data from old class will transfer over to new)
        # thus all the variables are put here now 

        self.__recipe_name : str = ""
        self.__dietary_restrictions : set[Diets] = set()
    
        self.__ingredients : list[Ingredient] = []
    
        self.__nutritional_info : list[NutritionalData] = []
    
        self.__steps : list[str] = [] # each step is ordered within the list,
    
        # Units are in seconds
        self.__prep_time : int = 0
        self.__cook_time : int = 0
        self.__refrigerate_time : int = 0
    
        self.__servings : int = 0

        self.__image_filename = ""

        if name == None or name == "":
            print(f"Warn: No name was given for recipe initialization!")
            return None

        self.__recipe_name = name

    @classmethod
    def from_json(cls, name, json_dict : dict[str, typing.Any]) -> Recipe | None:
        if name == None or name == "":
            print(f"Warn: No name was given for recipe initialization!")
            return None

        recipe = cls(name)

        recipe.prep_time = json_dict["prep_time"]
        recipe.cook_time = json_dict["cook_time"]
        recipe.servings = json_dict["servings"]
        recipe.image_filename = json_dict["image_filename"]

        for tag in json_dict["diet_tags"]:
            recipe.diets = Diets(tag)

        for ingredient in json_dict["ingredients"]:
            recipe.ingredients = Ingredient(ingredient["name"], ingredient["amount"], ingredient["unit_type"])

        for step in json_dict["steps"]:
            recipe.steps = step

        for info in json_dict["nutritional_info"]:
            recipe.nutritional_info = NutritionalData(info["name"], info["amount"], info["unit_type"])

        return recipe

    @property
    def name(self) -> str:
        return self.__recipe_name

    @name.setter
    def name(self, name : str) -> None:
        self.__recipe_name = name

    @property
    def diets(self) -> set[Diets]:
        return self.__dietary_restrictions

    @diets.setter
    def diets(self, *args : Diets) -> None:
        for tag in args:
            if type(tag) != Diets:
                print(f"Invalid tag! \"{tag}\", type: {type(tag)}")
                continue

            self.__dietary_restrictions.add(tag)

    

    @property
    def ingredients(self) -> list[Ingredient]:
        return self.__ingredients

    @ingredients.setter
    def ingredients(self, ingredient : Ingredient) -> None:
        self.__ingredients.append(ingredient)

    @property
    def nutritional_info(self) -> list[NutritionalData]:
        return self.__nutritional_info

    @nutritional_info.setter
    def nutritional_info(self, nutritional_data : NutritionalData) -> None:
        self.__nutritional_info.append(nutritional_data)

    @property
    def steps(self) -> list:
        return self.__steps

    @steps.setter
    def steps(self, step : str) -> None:
        self.__steps.append(step)

    @property
    def prep_time(self) -> int:
        return self.__prep_time
    
    @prep_time.setter
    def prep_time(self, time : int) -> None:
        '''in seconds'''
        self.__prep_time = time

    @property
    def cook_time(self) -> int:
        return self.__cook_time

    @cook_time.setter
    def cook_time(self, time : int) -> None:
        '''in seconds'''
        self.__cook_time = time

    @property
    def refrigerate_time(self) -> int:
        return self.__refrigerate_time  

    @refrigerate_time.setter
    def refrigerate_time(self, time : int) -> None:
        '''in seconds'''
        self.__refrigerate_time = time

    @property
    def servings(self) -> int:
        return self.__servings

    @servings.setter
    def servings(self, amount : int) -> None:
        self.__servings = amount

    @property
    def image_filename(self) -> str:
        return self.__image_filename

    @image_filename.setter
    def image_filename(self, path : Path | str) -> None:
        '''Assumes the image is already in RECIPE_IMAGES_DIRECTORY'''
        if str(path) == "":
            # print("WARN: Image filename cannot be empty.") # commented to allow init as empty
            return

        if not (Path(cr_fileHandler.RECIPE_IMAGES_DIRECTORY, path).is_file()):
            print("WARN: Image could not be accessed.")
            return

        if not valid_image(cr_fileHandler.get_file_extension(str(path))):
            print("WARN: Unsupported image type.")
            return
        
        self.__image_filename = str(path)

    def pack_data(self):
        return {
                "diet_tags": [x for x in self.__dietary_restrictions],
                "ingredients": [x.pack_data() for x in self.__ingredients],
                "nutritional_info": [x.pack_data() for x in self.__nutritional_info],
                "steps": self.__steps,
                "prep_time": self.__prep_time,
                "cook_time": self.__cook_time,
                "refrigerate_time": self.__refrigerate_time,
                "servings": self.__servings,
                "image_filename": str(self.image_filename)
        }