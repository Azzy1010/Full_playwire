import json
import os
import logging
import Objects
import pyautogui

from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

profile = getattr(Objects, settings.PROFILE)
def iframe_switch_with_single_option(page, iframe_xpath, element, type1, fill=None):
    key = profile[element]
    iframe1 = page.frame_locator(profile[iframe_xpath])
    if type1.lower() == 'click':
        iframe1.locator(key).scroll_into_view_if_needed()
        iframe1.locator(key).click()
    if type1.lower() == 'fill':
        iframe1.locator(key).scroll_into_view_if_needed()
        iframe1.locator(key).click()
        iframe1.locator(key).fill(fill)
    if type1.lower() == 'text':
        iframe1.locator(key).scroll_into_view_if_needed()
        return iframe1.locator(key).inner_text()
    return None


def twice_iframe_switch_with_option(page, first_iframe_xpath, second_xpath, element, type1, fill=None):
    key = profile[element]
    iframe1 = page.frame_locator(profile[first_iframe_xpath])
    iframe2 = iframe1.frame_locator(profile[second_xpath])
    if type1.lower() == 'click':
        iframe2.locator(key).scroll_into_view_if_needed()
        iframe2.locator(key).click()
    if type1.lower() == 'fill':
        iframe2.locator(key).scroll_into_view_if_needed()
        iframe2.locator(key).click()
        iframe2.locator(key).fill(fill)
    if type1.lower() == 'text':
        iframe2.locator(key).scroll_into_view_if_needed()
        return iframe2.locator(key).inner_text()
    return None



def scroll_click(page, element):
    element = page.locator(element)
    element.scroll_into_view_if_needed()
    try:
        element.click()
    except (Exception,):
        pass


def exception_click(page, element):
    try:
        page.locator(element).click()
    except (Exception,):
        pass

def show_alert(text):
    pyautogui.alert(text=text)

def get_value(file,path):
    path1 = os.getcwd().replace(r'\utils',r'\data_files')
    with open(fr"data_files\{file}.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    keys = [key.strip() for key in path.split(">")]

    result = data

    for key in keys:

        # Handle list index
        if isinstance(result, list):
            result = result[int(key)]

        else:
            result = result[key]

    return result

def find_all_keys(data, target_key, results=None):
    if results is None:
        results = []

    if isinstance(data, dict):
        for key, value in data.items():

            if key == target_key:
                results.append(value)

            find_all_keys(value, target_key, results)

    elif isinstance(data, list):
        for item in data:
            find_all_keys(item, target_key, results)

    return results


def get_all_values_from_json(file_name, key):
    # project root = parent of utils folder
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_files_dir = os.path.join(root_dir, "data_files")

    # If an absolute path was given and the file exists, use it directly
    if os.path.isabs(file_name) and os.path.isfile(file_name):
        json_path = file_name

    # Check whether file_name already includes a sub-folder (relative path)
    elif os.path.isfile(os.path.join(data_files_dir, file_name)):
        json_path = os.path.join(data_files_dir, file_name)

    else:
        # Walk the entire data_files tree and locate the file by its basename
        target = os.path.basename(file_name)
        matches = [
            os.path.join(dirpath, fname)
            for dirpath, _, filenames in os.walk(data_files_dir)
            for fname in filenames
            if fname == target
        ]

        if not matches:
            raise FileNotFoundError(
                f"JSON file '{target}' not found anywhere under: {data_files_dir}"
            )
        if len(matches) > 1:
            raise FileNotFoundError(
                f"Ambiguous: multiple files named '{target}' found under {data_files_dir}:\n"
                + "\n".join(f"  {m}" for m in matches)
            )

        json_path = matches[0]

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return find_all_keys(data, key)