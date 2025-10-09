import requests
import json

import config
from constants import locations

from secret_token import TOKEN

server = config.server_url
headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {TOKEN}"
    }

class Character():
    def __init__(self, name):
        self.name = name

        response = requests.get("https://api.artifactsmmo.com/my/characters?page=1&size=50", headers=headers)
        data = None
        for character in response.json()["data"]:
            if character["name"] == self.name:
                data = character
        if data == None:
            print(f"No character named {self.name}")
        
        self.map_id = data["map_id"]
        self.x = data["x"]
        self.y = data["y"]

        self.hp = data["hp"]
        self.inventory_size = data["inventory_max_items"]
        self.inventory = data["inventory"]
        self.gold = data["gold"]

    def get_number_of_inventory_item(self,item_code):
        count = 0
        for item in self.inventory:
            if item["code"] == item_code:
                count = item["quantity"]
                break
        
        return count

    def update_character(self, response):
        # print(json.dumps(response.json(),indent=6))
        
        # There are two different type of response
        # Second one has only been observed in the fight action response
        if "character" in response.json()["data"]:
            data = response.json()["data"]["character"]
        else:
            data = None
            for character in response.json()["data"]["characters"]:
                if character["name"] == self.name:
                    data = character
                    break

        self.inventory = data["inventory"]
        self.inventory_size = data["inventory_max_items"]
        self.hp = data["hp"]
        self.x = data["x"]
        self.y = data["y"]
        self.gold = data["gold"]

    def get_inventory_fullness(self):
        item_count = 0
        for item in self.inventory:
            item_count += item["quantity"]
        
        return round(item_count/self.inventory_size*100)

    def gather_loop(self,gather_loc=(-1,0)):
        move_url = f"{server}/my/{self.name}/action/move"
        gather_url = f"{server}/my/{self.name}/action/gathering"
        bank_url = f"{server}/my/{self.name}/action/bank/deposit/item"
        bank_loc = locations.bank

        # print(f"fullness {self.get_inventory_fullness()}")

        if self.get_inventory_fullness() > config.max_inventory_fullness:
            if (self.x,self.y) != bank_loc:
                data = {
                    "x":bank_loc[0],
                    "y":bank_loc[1],
                    }
                print("Moving to bank")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_character(response)
            else:
                print("Depositing all items")
                items = [item for item in self.inventory if item["quantity"] != 0]
                response = requests.post(bank_url,headers=headers, json=items)
                self.update_character(response)
        elif (self.x,self.y) != gather_loc:
            data = {
                "x":gather_loc[0],
                "y":gather_loc[1],
                }
            print("Moving to gather point")
            response = requests.post(move_url,headers=headers, json=data)
            self.update_character(response)
        else:
            print("Gathering")
            response = requests.post(gather_url,headers=headers)
            self.update_character(response)

        return response.json()["data"]["cooldown"]["expiration"]

    def fight_cooking_loop(self, fight_loc=(0,1)):
        cooking_loc = locations.cooking
        bank_loc = locations.bank

        fight_url = f"{server}/my/{self.name}/action/fight"
        rest_url = f"{server}/my/{self.name}/action/rest"
        cook_chicken_url = f"{server}/my/{self.name}/action/crafting"
        move_url = f"{server}/my/{self.name}/action/move"
        use_url = f"{server}/my/{self.name}/action/use"
        bank_url = f"{server}/my/{self.name}/action/bank/deposit/item"
        bank_gold_url = f"{server}/my/{self.name}/action/bank/deposit/gold"

        if self.get_inventory_fullness() > config.max_inventory_fullness:
            if (self.x,self.y) != bank_loc:
                data = {
                    "x":bank_loc[0],
                    "y":bank_loc[1],
                    }
                print("Moving to bank")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_character(response)
            elif self.gold > 0:
                print("Depositing all gold")
                response = requests.post(bank_gold_url,headers=headers, json={"quantity":self.gold})
                self.update_character(response)
            else:
                print("Depositing all items")
                items = [item for item in self.inventory if item["quantity"] != 0]
                response = requests.post(bank_url,headers=headers, json=items)
                self.update_character(response)

        elif self.hp > config.min_hp_before_healing:
            if (self.x,self.y) != fight_loc:
                data = {
                    "x":fight_loc[0],
                    "y":fight_loc[1],
                    }
                print("Moving to fight")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_character(response)
            else:
                print("Fighting")
                response = requests.post(fight_url, headers=headers)
                self.update_character(response)
        else:
            if self.get_number_of_inventory_item("cooked_chicken") > 0:
                data = {
                    "code":"cooked_chicken",
                    "quantity":1
                    }
                print("Eating chicken")
                response = requests.post(use_url,headers=headers, json=data)
                self.update_character(response)
            elif self.get_number_of_inventory_item("raw_chicken") > config.min_raw_chicken_to_cook:
                if (self.x,self.y) != cooking_loc:
                    data = {
                        "x":cooking_loc[0],
                        "y":cooking_loc[1]
                        }
                    print("Moving to cook")
                    response = requests.post(move_url,headers=headers, json=data)
                    self.update_character(response)
                else:
                    data = {
                        "code":"cooked_chicken",
                        "quantity":self.get_number_of_inventory_item("raw_chicken")
                    }
                    print("Cooking chicken")
                    response = requests.post(cook_chicken_url,headers=headers, json=data)
                    self.update_character(response)
            else:
                print("Resting")
                response = requests.post(rest_url, headers=headers)
                self.update_character(response)
    
        return response.json()["data"]["cooldown"]["expiration"]