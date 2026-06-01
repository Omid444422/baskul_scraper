from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from time import sleep,time
from os.path import exists,join
from os import getcwd,mkdir
from json import loads,dumps
from glob import glob
from urllib.parse import urljoin

class Scraper:
    
    driver = None
    URL = "https://www.buskool.com/"
    CATEGORY_PRODUCT_URL = urljoin(URL,"get_product_list")
    PROFILE = None
    
    PROFILES_PATH = join(getcwd(),'profiles')
    DATA_PATH = join(getcwd(),'data')
    
    def __init__(self):
        
        chrome_options = Options()
        # chrome_options.add_argument('--headless')
                
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.get(self.URL)
        
        if not exists(self.PROFILES_PATH):
            mkdir(self.PROFILES_PATH)
            
        if not exists(self.DATA_PATH):
            mkdir(self.DATA_PATH)
                
    def login_by_phone_number(self):
        
        phone_number = str(input('enter phone number: '))
        self.driver.get('https://www.buskool.com/register')
        
        sleep(2)
        
        phone_number_input = self.driver.find_element(By.CSS_SELECTOR,'form input')
        phone_number_input.send_keys(phone_number)
        
        phone_number_input.send_keys(Keys.ENTER)
        
        sleep(3)
        
        verify_code = str(input('enter verify code: '))
        
        verify_code_inputs = self.driver.find_elements(By.CSS_SELECTOR,'div.input-wrapper input')
        
        for index in range(len(verify_code_inputs)):
            verify_code_inputs[index].send_keys(verify_code[index])
            
        sleep(20)
        
        self.save_auth_info(phone_number)
        
    
    def save_auth_info(self,phone_number):
        open(f"{join(self.PROFILES_PATH,phone_number)}.json",'w',encoding='utf-8').write(dumps(self.driver.get_cookies(),ensure_ascii=False))
        
        
    def load_auth_info(self):
        auth_files = glob(f"{join(self.PROFILES_PATH,'*.json')}")
        
        if len(auth_files) == 0:
            print('no profile founded')
            return
        
        for index,auth_file in enumerate(auth_files):
            phone_number = auth_file.split('/')[-1].split('.')[0]
            print(f"{index}: {phone_number}")
            
        auth_index = int(input('choose a profile to login: '))
        phone_number = auth_files[auth_index].split('/')[-1].split('.')[0]
        
        auth_profile_json = loads(open(f"{auth_files[auth_index]}",'r',encoding='utf-8').read())
        
        for cookie in auth_profile_json:
            self.driver.add_cookie(cookie)
            
            
        self.driver.refresh()
        self.PROFILE = phone_number
            
        
    def check_auth(self):
        
        self.driver.get('https://www.buskool.com/buyer/my-buskool')
        
        sleep(5)
        
        if self.driver.current_url != 'https://www.buskool.com/buyer/my-buskool':
            print(f"profile {self.PROFILE} is not authenticated , please login again")
        