from os import listdir, mkdir, path
from sys import argv
from pathlib import Path
from warnings import warn
from xml.dom.minidom import parseString


def read_svg(filename):
    data = Path(filename).read_bytes()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Some Windows exports declare UTF-8 but contain single-byte accents.
        warn(f"{filename} is not UTF-8, trying Windows-1252")
        return data.decode("cp1252")


def search_and_replace(svg_string, color):
    with parseString(svg_string) as document:
        root = document.documentElement
        paths = root.getElementsByTagNameNS("*", "path")
        if not paths:
            raise ValueError("Expected an SVG containing a path")

        first_path = paths[0]
        classes = first_path.getAttribute("class").split()
        if "iconincolor" not in classes:
            classes.append("iconincolor")
        first_path.setAttribute("class", " ".join(classes))

        style = document.createElement("style")
        style.setAttribute("type", "text/css")
        style.appendChild(document.createTextNode(".iconincolor{fill:" + color + ";}"))
        root.appendChild(style)
        return root.toxml()


if __name__ == "__main__":
    # Check if input arguments are present
    try:
        input_file_path = argv[1]
        if input_file_path.startswith('#'):
            print("Only color provided as input.")
            argv[2] = input_file_path
            raise IndexError 
    except IndexError:
        input_file_path = input("Enter the folder path with the svg files: ")        
    try:
        color = argv[2]
    except IndexError:
        color = input("Enter the color you want for the svg files: ")

    output_file_path = f"{input_file_path}{color}/"
    if not path.exists(output_file_path):
        mkdir(output_file_path)

    # Loop over all files in input folder
    for input_filename in listdir(input_file_path):
        if input_filename.endswith(".svg"):
            #   Read file to string
            svg_string = read_svg(path.join(input_file_path, input_filename))
            #   Replace color in string
            new_svg_string = search_and_replace(svg_string, color)
            #   Save string to new file
            with open(f"{output_file_path}{input_filename}", "w", encoding="utf-8") as new_svg_file:
                new_svg_file.write(new_svg_string)
