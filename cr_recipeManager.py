from enum import Enum, StrEnum
# import json
# import cr_fileHandler
# from typing import Callable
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

class Units(StrEnum):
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
    Millilitre = "unit_millilitre"
    Second = "unit_second"
    Minute = "unit_minute"
    Hour = "unit_hour"
    Person = "unit_person" # servings
    Kcal = "unit_kcal"
    IU = "unit_internation_unit"
    
class Nutrition(StrEnum): # i have no clue how food nutrition works so ill just have these for now, also unsure if it should be in plural or singular form (likely change to singular)
    Carbohydrates = "nutrition_carbohydrates"
    Proteins = "nutrition_proteins"
    Fats = "nutrition_fats"
    Vitamins = "nutrition_vitamins"
    Minerals = "nutrition_minerals"
    DietaryFibre = "nutrition_dietary_fibre"
    Water = "nutrition_water"
    Calories = "nutrition_calories"

# def diet_to_string()

#TODO: add cuisine type, meal type

class Ingredient():
    def __init__(self, ingredient_name : str, unit_amount : float, unit_type : Units):
        self.ingredient_name : str = ingredient_name
        self.unit_amount : float = unit_amount
        self.unit_type : Units = unit_type

    def pack_data(self):
        return {
            "ingredient_name": self.ingredient_name,
            "unit_amount": self.unit_amount,
            "unit_type": self.unit_type
        }

class NutritionalData(): # for now just accept str directly for nutrition but if planning to add every single nutrition value, change it to the Nutrition type and edit the Recipe() class code
    def __init__(self, nutrition : str, amount : str | int | float, unit_type : Units):
        self.nutrition : str = nutrition
        self.amount : str | int | float = amount
        self.unit_type : Units = unit_type

    def pack_data(self):
        return {
            "nutrition": self.nutrition,
            "amount": self.amount,
            "unit_type": self.unit_type
        }

class Recipe():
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

        if name == None or name == "":
            print(f"Warn: No name was given for recipe initialization!")
            return

        self.__recipe_name = name

    def get_name(self) -> str:
        return self.__recipe_name


    def add_diet_tags(self, *args : Diets) -> None:
        for tag in args:
            if type(tag) != Diets:
                print(f"Invalid tag! \"{tag}\", type: {type(tag)}")
                continue

            self.__dietary_restrictions.add(tag)

    def get_diet_tags(self) -> set[Diets]:
        return self.__dietary_restrictions
    
    def remove_diet_tag(self, *args  : Diets) -> None:
        for tag in args:
            if type(tag) != Diets:
                print(f"Invalid tag! \"{tag}\", type: {type(tag)}")
                continue

            self.__dietary_restrictions.remove(tag)


    def add_ingredient(self, ingredient : Ingredient) -> None:
        self.__ingredients.append(ingredient)

    def get_ingredients(self) -> list[Ingredient]:
        return self.__ingredients
    
    def remove_ingredient(self, index : int) -> None:
        self.__ingredients.pop(index)
    

    def add_nutritional_info(self, nutritional_data : NutritionalData) -> None:
        self.__nutritional_info.append(nutritional_data)

    def get_nutritional_info(self) -> list[NutritionalData]:
        return self.__nutritional_info
    
    def remove_nutritional_info(self, index : int) -> None:
        self.__nutritional_info.pop(index)


    def add_step(self, step : str) -> None:
        self.__steps.append(step)

    def set_step(self, step : str, index : int) -> None:
        if len(self.__steps) <= index:
            print(f"Warn: Could not set step for {self.__recipe_name}, invalid step index: {index}!")
            return
        self.__steps[index] = step

    def get_step(self, index : int) -> str:
        if len(self.__steps) <= index:
            print(f"Warn: Could not get step for {self.__recipe_name}, invalid step index: {index}!")
            return "?"
        return self.__steps[index]
    
    def get_steps(self) -> list[str]:
        return self.__steps
    

    def set_prep_time(self, time : int) -> None:
        '''in seconds'''
        self.__prep_time = time

    def get_prep_time(self) -> int:
        return self.__prep_time
    

    def set_cook_time(self, time : int) -> None:
        '''in seconds'''
        self.__cook_time = time

    def get_cook_time(self) -> int:
        return self.__cook_time
    

    def set_refrigerate_time(self, time : int) -> None:
        '''in seconds'''
        self.__refrigerate_time = time

    def get_refrigerate_time(self) -> int:
        return self.__refrigerate_time
    

    def set_servings(self, amount : int) -> None:
        self.__servings = amount

    def get_servings(self) -> int:
        return self.__servings

    def pack_data(self):
        return {
                "dietary_restrictions": [x for x in self.__dietary_restrictions],
                "ingredients": [x.pack_data() for x in self.__ingredients],
                "nutritional_info": [x.pack_data() for x in self.__nutritional_info],
                "steps": self.__steps,
                "prep_time": self.__prep_time,
                "cook_time": self.__cook_time,
                "refrigerate_time": self.__refrigerate_time,
                "servings": self.__servings
        }

        # print(json.dumps(data, default=lambda x: x.__dict__))
        # return data

def test_recipe():
    my_apple_pie = Recipe("Easy Apple Pie") # recipe reference: https://littlespoonfarm.com/apple-pie-recipe/

    my_apple_pie.set_prep_time(1 * 60 * 60) # 1 hour
    my_apple_pie.set_cook_time(1 * 60 * 60) # 1 hour

    my_apple_pie.set_servings(8)

    my_apple_pie.add_diet_tags(Diets.Dairy_Free, Diets.Halal, Diets.Vegeterian, Diets.Lactose_Intolerant, Diets.Kosher)

    ingredients = [
        Ingredient("pie Crust", 2, Units.none),
        Ingredient("large Granny Smith apples", 7, Units.none),
        Ingredient("granulated sugar", 1/2, Units.Cup),
        Ingredient("light brown sugar", 1/2, Units.Cup),
        Ingredient("all-purpose flour", 2, Units.Tablespoon),
        Ingredient("ground cinnamon", 1, Units.Teaspoon),
        Ingredient("ground nutmeg", 1/8, Units.Teaspoon),
        Ingredient("lemon juice", 1, Units.Tablespoon),
        Ingredient("large egg", 1, Units.none),
        Ingredient("sanding sugar", 2, Units.Tablespoon)
    ]

    for ingredient in ingredients:
        my_apple_pie.add_ingredient(ingredient)

    steps = "Start by preparing this flaky pie crust recipe which makes 2 (9\") pie crusts, one for the bottom and one for the top of the pie. The pie dough will need to chill for at least 1 hour before rolling out. Or use a store-bought pie crust and follow package directions.\n" \
    "Place oven rack in the center position and Preheat the oven to 400°F (204°C).\n" \
    "In a large bowl, combine the sliced apples, granulated sugar, light brown sugar, flour, cinnamon, nutmeg, and lemon juice and lemon zest; toss to coat evenly.\n" \
    "Remove the pie crust dough from the fridge and let rest at room temperature for 5-10 minutes. On a lightly floured surface, roll one disc into a 12\" circle that is ⅛\" thick. Carefully lay the crust into the bottom of a deep dish pie plate.\n" \
    "Spoon the apple filling over the bottom crust and discard juices at the bottom of the bowl. Roll out the second disc of pie crust until it is ⅛\" thick and lay it over the apple filling.\n" \
    "Use a sharp knife to trim the dough along the outside edge of the pie plate. Lift the edges where the two pie crust meet, gently press to seal and fold them under. Rotate the pie plate and repeat this process until edges are neatly tucked under themselves. Cut 4 slits in the top of the dough to allow steam to vent. Place the pie on a baking sheet.\n" \
    "Brush the surface of the pie crust with the egg wash and sprinkle with sanding sugar. Cover the edges with a pie shield or a strip of foil to keep them from over browning during the first 25 minutes.\n" \
    "Bake at 400°F (204°C) for 25 minutes. Carefully remove the pie shield, turn the oven down to 375° and continue to bake for an additional 30-35 minutes or until the top is golden brown and the juices are bubbly. Cool at room temperature for at least 3 hours. "

    for step in steps.split("\n"):
        my_apple_pie.add_step(step=step)

    nutrition_values = [
        NutritionalData(Nutrition.Calories, 413, Units.Kcal),
        NutritionalData(Nutrition.Carbohydrates, 77, Units.Gram),
        NutritionalData(Nutrition.Fats, 12, Units.Gram),
        NutritionalData("Saturated Fat", 4, Units.Gram),
        NutritionalData("Polyunsaturated Fat", 2, Units.Gram),
        NutritionalData("Monounsaturated Fat", 5, Units.Gram),
        NutritionalData("Trans Fat", 1, Units.Gram),
        NutritionalData("Cholesterol", 23, Units.MilliGram),
        NutritionalData("Sodium", 189, Units.MilliGram),
        NutritionalData("Potassium", 299, Units.MilliGram),
        NutritionalData(Nutrition.DietaryFibre, 6, Units.Gram),
        NutritionalData("Sugar", 46, Units.Gram),
        NutritionalData("Vitamin A", 143, Units.IU),
        NutritionalData("Vitamin C", 16, Units.MilliGram),
        NutritionalData("Calcium", 41, Units.MilliGram),
        NutritionalData("Iron", 2, Units.MilliGram),
    ]

    for nutrition in nutrition_values:
        my_apple_pie.add_nutritional_info(nutrition)

    # print(f"Recipe name: {my_apple_pie.get_name()}")
    # print(f"Prep time: {my_apple_pie.get_prep_time() / 60 / 60}")
    # print(f"Cook time: {my_apple_pie.get_cook_time() / 60 / 60}")
    # print(f"Servings: {my_apple_pie.get_servings()}")
    # print()
    # print("Ingredients: ")

    # for ingredient in my_apple_pie.get_ingredients():
    #     u_type = ingredient.unit_type
    #     if ingredient.unit_type == Units.none:
    #         u_type = ""

    #     print(f"\t{ingredient.unit_amount} {u_type} {ingredient.ingredient_name}")

    # print()
    # print("Steps: ")

    # for index, step in enumerate(my_apple_pie.get_steps()):
    #     print(f"\tStep {index + 1}: {step}")

    # print()
    # print("Nutrition: ")

    # for nutrition_data in my_apple_pie.get_nutritional_info():
    #     print(f"\t{nutrition_data.nutrition}: {nutrition_data.amount}{nutrition_data.unit_type}")

    return my_apple_pie

if __name__ == "__main__":
    test_recipe_data = test_recipe()
    print(test_recipe_data.pack_data())