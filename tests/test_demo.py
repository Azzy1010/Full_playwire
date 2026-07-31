import os

from Objects import *
from time import sleep
from utils.baseclass import get_all_values_from_json
try:
    from tests.self_healer_playwright import *
except (Exception,):
    from self_healer_playwright import *
from utils import baseclass

a = get_all_values_from_json('data.json', 'username')
b = get_all_values_from_json('data.json', 'email')

credentials = list(zip(a, b))
#make sure json file is in the folder
@pytest.mark.parametrize("username,email", credentials)
def test_login_parameterized(page, username, email):
    a = get_all_values_from_json('data.json', 'username')
    b = get_all_values_from_json('data.json', 'email')
    perform_action(page, 'healing', 'FullName').fill(username)
    perform_action(page, 'healing', 'email').fill(email)

@pytest.mark.smoke
def test_home_page_failure(page):
    baseclass.logging.info('test home_page with failure')
    baseclass.exception_click(page, path['allow all'])
    perform_action(page, 'healing', 'login').fill( value='test')
    perform_action(page, 'healing', 'login').fill( value='test')
    
def test_open_and_navigate_pass(page):
    baseclass.exception_click(page, path['allow all'])
    # perform_action(page, 'healing', 'file').set_input_files( r'D:\framework\test_open_and_navigate_pass.png')
    perform_action(page, 'healing', 'Full Name',debug=None).fill(country)
    perform_action(page,'healing_select_option','NoOfEmployees').select_option(index=1)
    
def test_open_and_navigate_single_iframe(page):
    page.goto(base_url)
    baseclass.iframe_switch_with_single_option(page, 'iframe_xp_emp_table', 'iframe_input', 'click')
    new_context_win = page.context
    new_context_win = new_context_win.new_page()
    new_context_win.bring_to_front()
    new_context_win.goto(base_orange)
    print(new_context_win.locator('//*[@class="copyright-text"]//p').inner_text())
    new_context_win.close()
    page.bring_to_front()
    page.goto(base_orange)
    page.wait_for_load_state('load')
    baseclass.exception_click(page, path['allow all'])
    with page.context.expect_page() as new_tab_info:
        baseclass.scroll_click(page, path['maps'])
    # logger.info(f"Clicked login button")
    new_tab_info = new_tab_info.value
    new_tab_info.bring_to_front()
    sleep(2)
    print(perform_action(new_tab_info, 'healing', 'text_get', debug=None).inner_text())
    new_tab_info.bring_to_front()
    sleep(2)
    page.bring_to_front()
    baseclass.scroll_click(page, path['scroll_to_text'])
    
def test_upload(page):
    page.goto(upload_url)
    upload_file(page,'file_1','dummy.txt')
    