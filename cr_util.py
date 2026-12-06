

def from_rgb(colour_tuple : tuple[int, int, int]) -> str:
    '''
    returns colour code usable in tkinter from rgb code
    '''
    return "#%02x%02x%02x" % colour_tuple

class Coordinate:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def get(self) -> tuple[int, int]:
        return (self.x, self.y)

def key_from_value(dictionary : dict, value):
    return list(dictionary.keys())[list(dictionary.values()).index(value)]

def validate_positive_number(string : str) -> bool:
    '''Check if number and non-negative'''
    if string == "":
        return True
    if string == ".":
        return True
    try:
        if float(string) >= 0:
            return True
    except: 
        return False        
    return False