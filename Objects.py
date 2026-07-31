#'''=========================Variables========================='''
upload_url = 'https://practice.expandtesting.com/upload'
base_url = 'https://vinothqaacademy.com/iframe/'
base_orange = 'https://orangehrm.com/book-a-free-demo'
NoOfEmployees = '11 - 50'
country = 'Albania'
#'''=========================locators========================='''
path = {
    'text_get_get_demo': """//*[@class='privacy-policy']""",
    'login': """//input[contains(@name, 'Full1Name')]""",
    'employee_table': """//*[@name='employeetable']""",
    'login1': """//*[@id='nameInput']""",
    'text': """//*[text()='Jessica Taylor']""",
    'maps': """//*[@href='https://orangehrm.com/company/careers']""",
    'text_get': """//*[contains(text(),'Exceptional Talent')]""",
    'allow all': """//*[text()='Allow all']""",
    'iframe_input': """//*[@id='nameInput']""",
    'iframe_xp_emp_table': """//*[@name='employeetable']""",
    'scroll_to_text': """//*[contains(text(),'We Just Need a Few Details.')]""",
    'NoOfEmployees': """//select[contains(@name, 'NoOfEmployees')]""",
    'email': """//input[contains(@type, 'email')]""",
    'Country_select': """//select[contains(@name, 'Country')]""",
    'placeholder_email': """//*[@placeholder='Work Email*']""",
    'file': """//input[contains(text(), '')]""",
    'Full Name': """//*[@placeholder='Full Name*']""",
    'file_1': """//input[contains(text(), '')]""",
    'list_emp': """//*[@name='NoOfEmployees']/option""",
    'FullName': """//*[@name="FullName"]"""
}

    