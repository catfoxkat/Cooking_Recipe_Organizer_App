# import typing
import os # for os.PathLike (apparently its better to use this for type annotations)
from pathlib import Path 
import typing
import json
import shutil

if typing.TYPE_CHECKING:
    from cr_recipeManager import Recipe

PROJECT_DIRECTORY =  os.path.dirname(os.path.realpath(__file__)) # gets the path to the main python file's directory

def file_exists(file_name : str, subpath="\\", in_project_dir=True) -> bool:
    '''
    Defaults to root project dir if subpath is not given.\n
    use "\\\\" for directories.
    '''
    try:
        if in_project_dir:
            file = Path(PROJECT_DIRECTORY, subpath, file_name)
        else:
            file = Path(subpath, file_name)
        if file.is_file():
            return True
    except:
        return False
    return False

def create_file(file_name : str, subpath="\\", in_project_dir=True) -> bool:
    '''
    Creates in subpath of project dir, exp: "sub_dir\\\\myFile.txt"\n
    Defaults to root project dir if subpath is not given.\n
    Don't add \\ on the left of the outermost dir or file\n
    Use "\\\\" for sub-directories.
    True: file created.\n
    False: file already exists or encountered error in creation.\n
    json files are initialized with "{}"
    '''
    if file_exists(file_name, subpath, in_project_dir):
        print(f"Warn: File \'{file_name}\' already exists, path \'{subpath}\'")
        return False
    try:
        if in_project_dir:
            file = open(Path(PROJECT_DIRECTORY, subpath, file_name), 'x')
        else:
            file = open(Path(subpath, file_name), 'x')
        
        if file.name[-4:] == "json":
            file.write("{}")
        file.close()
        return True
    except Exception as error_msg:
        print(f"Warn: Failure to create file \'{file_name}\', path \'{subpath}\'. \n Error: \'{error_msg}\'")
        return False

def make_directory(directory_path : str | os.PathLike, in_project_dir=True) -> bool:
    '''
    Creates directory in project dir, exp: "sub_dir\\\\another_dir"\n
    Don't add \\ on the left of the outermost dir\n
    True: dir created.\n
    False: dir already exists.
    '''
    if in_project_dir:
        directory = Path(PROJECT_DIRECTORY, directory_path)
    else:
        directory = Path(directory_path)
    if directory.is_dir():
        return False
    directory.mkdir()
    return True

# make_directory("newdir")

# print(file_exists("myDB.txt", "\\newdir\\"))
# print(create_file("myDB.txt", "\\newdir\\"))
    
# print(PROJECT_DIRECTORY)

def check_create(file_name : str, subpath="\\", in_project_dir=True) -> str:
    '''
    Check if a file exists and tries to create it if it does not.\n
    Returns valid translation strings\n
    file_already_exists\n
    success_create_file\n
    fail_create_file
    '''
    if file_exists(file_name, subpath, in_project_dir):
        print(f"\t{file_name} found.")
        return "file_already_exists"
    elif create_file(file_name, subpath, in_project_dir):
        print(f"\t{file_name} created.")
        return "success_create_file"
    else:
        print(f"Warn: {file_name} failed to be created. ")
        return "fail_create_file"

def init_files_and_directories():
    if make_directory("cr_data"):
        print("Directory \'cr_data\' created.")
    else:
        print("Directory \'cr_data\' found.")

    if make_directory("cr_data\\images"):
        print("Directory \'cr_data\\images\' created.")
    else:
        print("Directory \'cr_data\\images\' found.") 
    
    check_create("settings.json", "cr_data\\")
    # check_create("ingredients.json", "cr_data\\")
    check_create("recipes.json", "cr_data\\")

# ====================
#  Recipes
#  for recipe saving, some things could be changed to use index instead of dicts to save space
# ====================
RECIPE_FILE_PATH = Path(PROJECT_DIRECTORY, "cr_data", "recipes.json")
RECIPE_IMAGES_DIRECTORY = Path(PROJECT_DIRECTORY, "cr_data", "images")
def add_recipe(recipe : "Recipe"):
    '''
    Adds recipe to recipes.json. Overwrites existing recipes with matching name.
    '''
    print(f"LOG: Saving recipe: \"{recipe.name}\" to recipes.json")
    #could do it with 1 open operation but its simpler this way
    with open(RECIPE_FILE_PATH, "r") as json_file:
        json_data = json.load(json_file)
        json_file.close()

    json_data[recipe.name] = recipe.pack_data()

    with open(RECIPE_FILE_PATH, "w") as json_file:
        json.dump(json_data, json_file, indent=4)
        json_file.close()

def get_recipes() -> dict[str, dict[str, typing.Any]]:
    with open(RECIPE_FILE_PATH, "r") as json_file:
        data : dict = json.load(json_file)
        json_file.close()
        return data

def remove_recipe(recipe_name : str) -> None:
    print(f"LOG: Removing recipe: \"{recipe_name}\"")
    with open(RECIPE_FILE_PATH, "r") as json_file:
        json_data : dict = json.load(json_file)
        json_file.close()

    if json_data.get(recipe_name):
        json_data.pop(recipe_name)

    with open(RECIPE_FILE_PATH, "w") as json_file:
        json.dump(json_data, json_file)
        json_file.close()

def get_file_extension(path : str | Path) -> str:
    # print(str(path).split(".")[-1])
    return str(path).split(".")[-1]

def create_local_image(image_path : str | Path, to_name : str) -> str | None:
    '''Creates a local copy of the given image \n
    -> returns renamed file'''
    image_path = Path(image_path)

    if not image_path.is_file():
        return

    destination = Path(PROJECT_DIRECTORY, "cr_data", "images")
    result_name = (to_name + '.' + get_file_extension(image_path))
    result = shutil.copy(image_path, destination /  result_name)
    # print(Path(result).relative_to(PROJECT_DIRECTORY))
    return result_name

def export_recipe(recipe : Recipe, path : str) -> str:
    if not Path(path).is_dir():
        print(f"Warn: Invalid directory given, could not export. \"{path}\"")
        return "invalid_directory_given"
    file_name = recipe.name + ".json"
    result = check_create(file_name, path, in_project_dir=False)
    if result != "success_create_file":
        return result
    json_file = open(Path(path, file_name), "w")
    json.dump({recipe.name: recipe.pack_data()}, json_file, indent=4)

    json_file.close()
    return result

def get_recipes_from(path : str) -> tuple[str, dict | None]:
    if not Path(path).is_file():
        return "fail_access_file", None
    if not get_file_extension(str(path)) == "json":
        return "unsupported_filetype", None
    
    try:
        with open(path, "r") as json_file:
            data : dict[str, dict[str, typing.Any]] = json.load(json_file)
            if len(data) < 1:
                return "no_recipes_found", None
            # for key in data:
                # if key in existing_recipes.keys():
                    
    except Exception as e:
        print(e) 
        return "fail_decode_import_file", None

    return "success_file_import", data