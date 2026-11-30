# import typing
import os # for os.PathLike (apparently its better to use this for type annotations)
from pathlib import Path 
from cr_recipeManager import Recipe
import json

PROJECT_DIRECTORY =  os.path.dirname(os.path.realpath(__file__)) # gets the path to the main python file's directory

def file_exists(file_name : str, subpath="\\") -> bool:
    '''
    Defaults to root project dir if subpath is not given.\n
    use "\\\\" for directories.
    '''
    try:
        file = Path(os.path.join(PROJECT_DIRECTORY, subpath, file_name))
        if file.is_file():
            return True
    except:
        return False
    return False

def create_file(file_name : str, subpath="\\") -> bool:
    '''
    Creates in subpath of project dir, exp: "sub_dir\\\\myFile.txt"\n
    Defaults to root project dir if subpath is not given.\n
    Don't add \\ on the left of the outermost dir or file\n
    Use "\\\\" for sub-directories.
    True: file created.\n
    False: file already exists or encountered error in creation.\n
    json files are initialized with "{}"
    '''
    if file_exists(file_name, subpath):
        print(f"Warn: File \'{file_name}\' already exists, path \'{subpath}\'")
        return False
    try:
        file = open(os.path.join(PROJECT_DIRECTORY, subpath, file_name), 'x')
        if file.name[-4:] == "json":
            file.write("{}")
        file.close()
        return True
    except Exception as error_msg:
        print(f"Warn: Failure to create file \'{file_name}\', path \'{subpath}\'. \n Error: \'{error_msg}\'")
        return False

def make_directory(directory_path : str | os.PathLike) -> bool:
    '''
    Creates directory in project dir, exp: "sub_dir\\\\another_dir"\n
    Don't add \\ on the left of the outermost dir\n
    True: dir created.\n
    False: dir already exists.
    '''
    directory = Path(os.path.join(PROJECT_DIRECTORY, directory_path))
    if directory.is_dir():
        return False
    directory.mkdir()
    return True

# make_directory("newdir")

# print(file_exists("myDB.txt", "\\newdir\\"))
# print(create_file("myDB.txt", "\\newdir\\"))
    
# print(PROJECT_DIRECTORY)

def check_create(file_name : str, subpath="\\") -> None:
    '''
    Check if a file exists and tries to create it if it does not.
    '''
    if file_exists(file_name, subpath):
        print(f"\t{file_name} found.")
    elif create_file(file_name, subpath):
        print(f"\t{file_name} created.")
    else:
        print(f"Warn: {file_name} failed to be created. ")

def init_files_and_directories():
    if make_directory("cr_data"):
        print("Directory \'cr_data\' created.")
    else:
        print("Directory \'cr_data\' found.")
    
    check_create("settings.json", "cr_data\\")
    # check_create("ingredients.json", "cr_data\\")
    check_create("recipes.json", "cr_data\\")

# ====================
#  Recipes
# ====================
RECIPE_FILE_PATH = os.path.join(PROJECT_DIRECTORY, "cr_data", "recipes.json")
def add_recipe(recipe : Recipe):
    '''
    Adds recipe and overwrites it if it already exists.
    '''
    #could do it with 1 open operation but its simpler this way
    with open(RECIPE_FILE_PATH, "r") as json_file:
        json_data = json.load(json_file)

    json_data[recipe.get_name()] = recipe.pack_data()

    with open(RECIPE_FILE_PATH, "w") as json_file:
        json.dump(json_data, json_file)

def get_recipes() -> dict:
    with open(RECIPE_FILE_PATH, "r") as json_file:
        return json.load(json_file)

def remove_recipe(recipe_name : str) -> None:
    with open(RECIPE_FILE_PATH, "r") as json_file:
        json_data : dict = json.load(json_file)

    if json_data.get(recipe_name):
        json_data.pop(recipe_name)

    with open(RECIPE_FILE_PATH, "w") as json_file:
        json.dump(json_data, json_file)


def DEBUG_CLEAR_RECIPE():
    with open(RECIPE_FILE_PATH, "w") as json_file:
        json_file.write("{}")

if __name__ == "__main__":
    from cr_recipeManager import test_recipe
    init_files_and_directories()
    # DEBUG_CLEAR_RECIPE()
    add_recipe(test_recipe())
    # add_recipe(Recipe("Cat food"))
    # add_recipe(Recipe("Smoked Grilled Baked Ovened Deepfried Pan Seared Freeze Dried Fermented Salmon And Chips"))
    # remove_recipe("Salmon")
    print(json.dumps(get_recipes(), indent=4))
    # print(json.dumps(get_recipes()["Easy Apple Pie"], indent=4))
    
# def 
