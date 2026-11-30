from enum import IntEnum

'''
# simple support for multiple languages #
(most of the other languages are Google Translated)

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
    "nav_bar_recipe_categorizer_btn": ["Recipe Categorizer"],
    "nav_bar_meal_planner_btn": ["Meal Planner", "Perancang dan Penjejak Hidangan", "膳食规划与记录"],
    "nav_bar_nutrition_tracker_btn": ["Nutrition Tracker", "Perancang dan Penjejak Hidangan", "膳食规划与记录"],
    "nav_bar_settings_btn": ["Settings", "Tetapan", "设置"],
    "settings_language": ["Language", "Bahasa", "语言"],
    "settings_app_title": ["App Title"]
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