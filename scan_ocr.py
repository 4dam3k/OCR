import glob
import re
from pprint import pprint
from PIL import Image
import pytesseract
import sys, os
import pdf2image
from pdf2image import convert_from_path

pattern_dict:dict = {
    "MTU": r'911\d{9}',
    "WARTA": r'9200\d{8}'
}

viable_dict:dict = {
    "m": "MTU",
    "w": "WARTA"
}

def load_filenames(rel_path:str = "./") -> tuple:
    for possible_filename in glob.iglob("*.pdf", root_dir=rel_path):
        if possible_filename[0].lower() in viable_dict.keys():
            yield possible_filename, viable_dict[possible_filename[0].lower()]


def get_ocr_text(filename:str, rel_path:str="./", width_div:int=1, height_div:int=1) -> str:
    custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789'

    pdf_image = convert_from_path(os.path.join(rel_path, filename), first_page=1, last_page=1, dpi=300)[0]
    pdf_image = pdf_image.crop((0, 0, pdf_image.size[0]/width_div, pdf_image.size[1]/height_div))
    ocr_string = pytesseract.image_to_string(pdf_image, config=custom_config).strip()
    return ocr_string

def match_filenames(rel_path:str) -> dict:
    width_divs:list = [2,2,1,1]
    height_divs:list = [8,4,2,1]
    pdf_numbers:dict = {}
    for pdf_name, search_type in load_filenames(rel_path):
        pdf_number = find_number(pdf_name, pattern_dict[search_type], rel_path, width_divs, height_divs)
        if pdf_number is None:
            pdf_numbers[pdf_name] = None
        else:
            pdf_numbers[pdf_name] = [pdf_number, search_type]
        print(pdf_number, search_type)
    return pdf_numbers

def find_number(filename:str, pattern:str, rel_path, width_divs:list, height_divs:list):
    for i in range(len(width_divs)):
        ocr_string = get_ocr_text(filename, rel_path, width_divs[i], height_divs[i])
        found_number = re.search(pattern, ocr_string)
        if found_number is not None:
            return found_number.group()
    return None

def rename_files(rel_path, pdf_numbers:dict) -> None:
    for filename, (pdf_number, search_type) in pdf_numbers.items():
        if pdf_number is None:
            continue
        abs_path = os.path.join(os.getcwd(), rel_path)
        source_path = os.path.join(abs_path, filename)
        dest_path = os.path.join(abs_path, f"{search_type}_{pdf_number}.pdf")
        print(pdf_number, filename)
        os.rename(source_path, dest_path)

rel_path = './test'
rename_files(rel_path, match_filenames(rel_path))
