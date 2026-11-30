

def from_rgb(colour_tuple : tuple[int, int, int]) -> str:
    '''
    returns colour code usable in tkinter from rgb code
    '''
    return "#%02x%02x%02x" % colour_tuple


def remove_this_file_if_it_goes_unused():
    print("Refer to function name.")