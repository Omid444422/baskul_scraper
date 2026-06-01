from requests import get,post,Session
from json import loads,dumps
from os import mkdir,getcwd
from os.path import exists,join
from urllib.parse import unquote
from time import sleep
from glob import glob
from datetime import datetime
import jdatetime
from pandas import DataFrame

class ScraperApi:
    
    LOCATION_INFO_API = "https://www.buskool.com/location/get_location_info"
    PRODUCT_LIST_API = "https://www.buskool.com/user/get_product_list"
    CATEOGRY_LIST_API = "https://www.buskool.com/get_category_list"
    PRODUCT_PHONE_NUMBER_API = "https://www.buskool.com/get_seller_phone_number"
    PRODUCT_DETAIL_API = "https://www.buskool.com/get_product_by_id"
    
    DATA_PATH = join(getcwd(),'data')
    PROFILES_PATH = join(getcwd(),'profiles')
    
    def __init__(self):
        if not exists(self.DATA_PATH):
            mkdir(self.DATA_PATH)
            
    def gregorian_datetime_to_jalali_date(self,datetime_str):

        g_date = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
        j_date = jdatetime.date.fromgregorian(date=g_date.date())
        return j_date.strftime("%Y/%m/%d")
    
    def get_locations_info_json(self):
        
        res = post(self.LOCATION_INFO_API,{
        "cascade_list": True,
        "client": "web"
        })
        
        data = loads(res.content)
        
        if data['status'] != True and len(data['provinces']) == 0:
            return

        open('locations_info.json','w',encoding='utf-8').write(dumps(data,ensure_ascii=False))
        
        
    def extract_category_name(self,url):
        decoded_url = unquote(url)
    
        parts = decoded_url.strip('/').split('/')
    
        last_part = parts[-1]
    
        result = last_part.replace('-', ' ')
    
        return result
        
    
    def select_locations_filter(self):
        
        if not exists('locations_info.json'):
            self.get_locations_info_json()
            
        data = loads(open('locations_info.json','r',encoding='utf-8').read())
        
        state_input = str(input('enter state name: '))
        city_input = str(input('enter city name: '))
        
        state_id = None
        city_id = None
        
        for province in data['provinces']:
            
            state = str(province['province_name']).strip()
            
            if state == state_input:
                state_id = province['id']
                
            for city in province['cities']:
                
                try:
                    city_name = str(city['city_name']).strip()
                    
                    if city_input == city_name:
                        city_id = city['id']
                        break
                
                except:
                    city_name = str(province['cities'][city]['city_name']).strip()
                    
                    if city_input == city_name:
                        city_id = province['cities'][city]['id']       
                        break  
                
                
        return state_id,city_id

    def get_products_url_json(self):
        
        category_url_input = str(input('enter category url: '))
        category_url = self.extract_category_name(category_url_input)
        
        if not exists(join(self.DATA_PATH,category_url)):
            mkdir(join(self.DATA_PATH,category_url))
            
        if not exists(join(self.DATA_PATH,category_url,'pages')):
            mkdir(join(self.DATA_PATH,category_url,'pages'))
        
        state_id , city_id = self.select_locations_filter()
        
        from_product = int(input('enter from product: ') or 0)
        to_product = int(input('enter to product: ') or 16)
        
        post_form = {
            "search_text": category_url,
            "from_record_number": from_product,
            "to_record_number": to_product,
            "sort_by": "RD",
            "client": "web",
            "province_id": state_id,
            "city_id": city_id,
            }
        
        if state_id == None:
            del post_form['province_id']
            
        if city_id == None:
            del post_form['city_id']
        
        while True:
            
            res = post(self.PRODUCT_LIST_API,post_form)
            
            data = loads(res.content)
            
            if data['status'] == True and len(data['products']) == 0:
                break
            
            open(join(self.DATA_PATH,category_url,'pages',f'{from_product}_{to_product}.json'),'w',encoding='utf-8').write(dumps(data,ensure_ascii=False))
            
            print(from_product)
            print(to_product)
            print('='*50)
            
            
            from_product = to_product
            to_product += 16
            
            post_form['from_record_number'] = from_product
            post_form['to_record_number'] = to_product
            
            sleep(2)  
            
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
        
        return auth_profile_json 

    def get_product_phone_number(self):
        
        categories_path = glob(join(getcwd(),'data/**'))
        
        session = Session()
        
        session.headers = {
        "User-Agent": "Mozilla/5.0"
        }
        
        cookies = self.load_auth_info()
        
        for cookie in cookies:
            session.cookies.set(cookie['name'],cookie['value'],domain= cookie.get('domain'))
        
        for index,category_path in enumerate(categories_path):
            print(f"{index}: {category_path.split('/')[-1]}")
            
        
        category_index = int(input('enter categoriy index: '))
        category_path = categories_path[category_index]
        
        product_phone_number_path = join(category_path,'phone_numbers')
           
        if not exists(product_phone_number_path):
            mkdir(product_phone_number_path)
               

        pagination_product_lists = glob(join(category_path,'pages/*.json'))
            
        for pagination_product_list in pagination_product_lists:
                
            pagination_product_list_json = loads(open(pagination_product_list,'r',encoding='utf-8').read())
                
            for product in pagination_product_list_json['products']:
                    
                p_id = product['main']['id']
                s_id = product['main']['myuser_id']
                    
                if exists(join(product_phone_number_path,f'{p_id}.txt')):
                    print(f"{p_id} has phone number")
                    continue
                    
                res = session.post(self.PRODUCT_PHONE_NUMBER_API,{
                    "s_id": s_id,
                    "p_id": p_id,
                    "item": "PRODUCT",
                    "client": "web"
                    })
                    
                data = loads(res.content)
                    
                if data['status'] == True and data['phone']:
                    open(join(product_phone_number_path,f"{p_id}.txt"),'w',encoding='utf-8').write(data['phone'])
                        
                    print(f'done {p_id}')
                    
                elif data['status'] == False and data['code'] == 3:
                    open(join(product_phone_number_path,f"{p_id}.txt"),'w',encoding='utf-8').write(data['msg'])
                        
                else:
                    print(f"{p_id}: {data['msg']}")
                        
                sleep(3) 
                
                
    def get_category_products_details(self):
        
        categories_path = glob(join(getcwd(),'data/**'))
        
        for index,category_path in enumerate(categories_path):
            print(f"{index}: {category_path.split('/')[-1]}")
            
        category_index = int(input('enter categoriy index: '))
        category_path = categories_path[category_index]
        
        products_path = join(category_path,'products')
        
        if not exists(products_path):
            mkdir(products_path)
        
        pages_json_file = glob(join(category_path,'pages/*.json'))
        
        for page_json_file in pages_json_file:
            
            page_json = loads(open(page_json_file,'r',encoding='utf-8').read())
            
            for product in page_json['products']:
                
                id = product['main']['id']
                
                if exists(join(products_path,f"{id}.json")):
                    print(f"{id} exist")
                    continue
                
                res = post(self.PRODUCT_DETAIL_API,{
                    'client':'web',
                    'product_id': id
                })
                
                data = loads(res.content)
                
                open(join(products_path,f"{id}.json"),'w',encoding='utf-8').write(dumps(data,ensure_ascii=False))
                
                
                print(f"{id} done")
                sleep(3)
            
    def category_products_to_excel(self):
        
        categories_path = glob(join(getcwd(),'data/**'))
        
        for index,category_path in enumerate(categories_path):
            print(f"{index}: {category_path.split('/')[-1]}")
        
        category_index = int(input('enter categoriy index: '))
        category_path = categories_path[category_index]
        
        data = {'first_name':[],'last_name':[],'phone':[],'company_name':[],'product_name':[],'category':[],'state':[],'city':[],'address':[],'is_special_seller':[],'last_updated_at':[],'stocks':[],'min_sale_amount':[],'min_sale_unit':[],'rating':[],'comments_count':[],'url':[]}
        
        products_json_file = glob(join(category_path,'products/*.json'))
        product_phone_number_path = join(category_path,'phone_numbers')
        
        for product_json_file in products_json_file:
            
            products_json = loads(open(product_json_file,'r',encoding='utf-8').read())['product']
                            
            id = products_json['main']['id']
            first_name = products_json['user_info']['first_name']
            last_name = products_json['user_info']['last_name']
            product_name = products_json['main']['product_name']
            category = products_json['main']['super_category_name'] + ' / ' + products_json['main']['category_name'] + ' / ' + products_json['main']['sub_category_name']
            state = products_json['main']['province_name']
            city = products_json['main']['city_name']
            address = products_json['main']['address']
            is_special_seller = products_json['user_info']['active_pakage_type'] == 3
            updated_at = self.gregorian_datetime_to_jalali_date(products_json['main']['updated_at'])
            stock = str(products_json['main']['stock'])
            min_sale_amount = str(products_json['main']['min_sale_amount'])
            min_sale_unit = str(products_json['main']['unit'])
            rating = products_json['user_info']['review_info']['avg_score'] or None
            comments_count = products_json['user_info']['review_info']['total_count'] or None
                
                
                
            url = f"https://www.buskool.com/product-view/%D8%AE%D8%B1%DB%8C%D8%AF-%D8%B9%D9%85%D8%AF%D9%87-%D8%B2%D8%B1%D8%B4%DA%A9/%D8%AE%D8%B4%DA%A9%D8%A8%D8%A7%D8%B1/{id}"
            
            if exists(join(product_phone_number_path,f"{id}.txt")):
                phone_number = open(join(product_phone_number_path,f"{id}.txt"),'r',encoding='utf-8').read()
                
                data['phone'].append(phone_number)
                
            else:
                data['phone'].append(None)
                    
            if str(first_name).find('شرکت') >= 0:
                data['company_name'].append(first_name + ' ' + last_name)
                
            else:
                data['company_name'].append(None)
                    
            data['first_name'].append(first_name)
            data['last_name'].append(last_name)
            data['product_name'].append(product_name)
            data['category'].append(category)
            data['state'].append(state)
            data['city'].append(city)
            data['address'].append(address)
            data['is_special_seller'].append(is_special_seller),
            data['last_updated_at'].append(updated_at),
            data['stocks'].append(stock)
            data['min_sale_amount'].append(min_sale_amount)
            data['min_sale_unit'].append(min_sale_unit)
            data['rating'].append(rating)
            data['comments_count'].append(comments_count)
            data['url'].append(url)
            
        df = DataFrame(data)
        df.to_excel('output.xlsx',index=False)
    