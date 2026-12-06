from enum import IntEnum

'''
# simple support for multiple languages #
translations may not be accurate

this module assumes there will always be an English string to fallback to, will return base string if not
a better method of handling multiple languages might be to load them in from files and just have a reference for each language
'''



class Languages(IntEnum):
    English = 0
    Malay = 1
    Simplified_Chinese = 2



class Localization():
    __language_dictionary : dict[str, list[str]] = { # [0] EN, [1] MY, [2] ZH
    "none": ["","",""],
    "nav_bar_recipe_editor_btn": ["Recipe Viewer and Editor", "Pemapar dan Penyunting Resipi", "食谱查看与编辑工具"],
    "nav_bar_recipe_categorizer_btn": ["Recipe Categorizer", "Pengkategorian Resipi", "食谱分类器"],
    "nav_bar_meal_planner_btn": ["Meal Planner", "Perancang dan Penjejak Hidangan", "膳食规划与记录"],
    "nav_bar_nutrition_tracker_btn": ["Nutrition Tracker", "Perancang dan Penjejak Hidangan", "膳食规划与记录"],
    "nav_bar_settings_btn": ["Settings", "Tetapan", "设置"],
    "settings_language": ["Language", "Bahasa", "语言"],
    "settings_app_title": ["App Title", "Tajuk Aplikasi", "应用标题"],
    "selected_recipe": ["Selected recipe", "Resipi dipilih", "已选食谱"],
    "new_recipe": ["New recipe", "Resipi baharu", "新建食谱"],
    "set_recipe_name": ["Set recipe name", "Tetapkan nama resipi", "设置食谱名称"],
    "import_recipe_btn": ["Import recipe", "Import resipi", "导入食谱"],
    "export_recipe_btn": ["Export recipe", "Eksport resipi", "导出食谱"],
    "set_image_cover_btn": ["Set image cover", "Tetapkan kulit imej", "设置封面图片"],
    "save_recipe_btn": ["Save recipe", "Simpan resipi", "保存食谱"],
    "delete_recipe_btn": ["Delete recipe", "Padam resipi", "删除食谱"],
    "yes": ["Yes", "Ya", "是"],
    "no": ["No", "Tidak", "否"],
    "ok": ["Ok", "OK", "确定"],
    "confirm_delete": ["Confirm deletion", "Sahkan pemadaman", "确认删除"],
    "no_recipe_selected": ["No recipe selected", "Tiada resipi dipilih", "未选择食谱"],
    "unsupported_filetype": ["Unsupported filetype", "Jenis fail tidak disokong", "不支持的文件类型"],
    "error_fail_local_image": ["Local copy of image could not be created", "Salinan tempatan imej tidak dapat dibuat", "无法创建图片的本地副本"],
    "success_image_add": ["Image added successfully. (save recipe to complete action)", "Imej berjaya ditambah. (simpan resipi untuk melengkapkan tindakan)", "图片添加成功。（保存食谱以完成操作）"],
    "success_save": ["Recipe saved successfully", "Resipi berjaya disimpan", "食谱保存成功"],
    "file_already_exists": ["File already exists"],
    "success_create_file":["File saved successfully"],
    "fail_create_file": ["Failed to create file"],
    "overwrite_existing_recipe":["Recipe \"{recipe_name}\" already exists in database. Overwrite existing recipe?"],
    "fail_import_recipe": ["Recipe \"{recipe_name}\" could not be imported."],
    "show_imported_count": ["{imported_count} recipes imported successfully."],
    "unit_teaspoon": ["Teaspoon", "Sudu teh", "茶匙"],
    "unit_dessertspoon": ["Dessertspoon", "Sudu pencuci mulut", "甜品匙"],
    "unit_tablespoon": ["Tablespoon", "Sudu besar", "汤匙"],
    "unit_fluidounce": ["Fluid ounce", "Auns cecair", "液盎司"],
    "unit_cup": ["Cup", "Cawan", "杯"],
    "unit_pint": ["Pint", "Pain", "品脱"],
    "unit_quart": ["Quart", "Kuart", "夸脱"],
    "unit_gallon": ["Gallon", "Gelen", "加仑"],
    "unit_milli_gram": ["Milligram", "Miligram", "毫克"],
    "unit_gram": ["Gram", "Gram", "克"],
    "unit_millilitre": ["Millilitre", "Mililiter", "毫升"],
    "unit_second": ["Second", "Saat", "秒"],
    "unit_minute": ["Minute", "Minit", "分钟"],
    "unit_hour": ["Hour", "Jam", "小时"],
    "unit_kcal": ["kcal", "kkal", "千卡"],
    "unit_internation_unit": ["IU", "IU", "国际单位"]
    }

    _language_options = ["English", "Bahasa Melayu", "简体中文"]

    __current_language : Languages

    def __init__(self, language : Languages):
        self.__current_language = language

    
    def get(self, text_string : str) -> str:
        text_list : list[str] | None = self.__language_dictionary.get(text_string)
        if text_list == None:
            print(f"Warn: Could not get app text list for \"{text_string}\".")
            return text_string + " NO LANGUAGE LIST SET"

        if len(text_list) == 0:
            print(f"Warn: No fallback language has been set for \"{text_string}\".")
            return text_string + " NO FALLBACK LANGUAGE"

        if len(text_list) - 1 < self.__current_language:
            print(f"Warn: There is no translation string for \"{text_string}\". Using fallback language.")
            return text_list[0]

        return text_list[self.__current_language]
    
    def check_completeness(self) -> None:
        print("-----| VALIDATING LOCALES |-----")
        print(f"Total languages: {len(Languages)}")
        print(f"Total labels: {len(self.__language_dictionary)}")
        for text_string in self.__language_dictionary:
            text_list : list[str] | None = self.__language_dictionary.get(text_string)
            if text_list == None:
                print(f"Warn: Could not get app text list for \"{text_string}\".")
                continue

            if len(text_list) == 0:
                print(f"Warn: No fallback language has been set for \"{text_string}\".")
                continue

            if len(Languages) > len(text_list):
                print(f"Warn: {text_string} does not have strings for all languages. Missing {len(Languages) - len(text_list)} strings")
                continue

            if len(Languages) < len(text_list):
                print(f"Warn: {text_string} has more elements in list than there are set languages.")
                continue
            
            print(f"    {text_string}: OK ({len(text_list)}/{len(Languages)})")
        print("-" * 32)

    def get_language_options(self) -> list[str]:
        return self._language_options
    
if __name__ == "__main__":
    Localization(Languages.English).check_completeness()