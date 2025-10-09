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
