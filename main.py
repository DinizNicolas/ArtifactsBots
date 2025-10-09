import requests
import time
import json

from datetime import datetime, timedelta

from secret_token import TOKEN

server = "https://api.artifactsmmo.com"
character = "Maguy" 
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

    def gather_loop(self,gather_loc=(-1,0)):
        move_url = f"{server}/my/{self.name}/action/move"
        gather_url = f"{server}/my/{self.name}/action/gathering"
        bank_url = f"{server}/my/{self.name}/action/bank/deposit/item"
        bank_loc = (4,1)

        # print(f"fullness {self.get_inventory_fullness()}")

        if self.get_inventory_fullness() > 90:
            if (self.x,self.y) != bank_loc:
                data = {
                    "x":bank_loc[0],
                    "y":bank_loc[1],
                    }
                print("Moving to bank")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_short(response)
            else:
                print("Depositing all items")
                items = [item for item in self.inventory if item["quantity"] != 0]
                response = requests.post(bank_url,headers=headers, json=items)
                self.update_short(response)
        elif (self.x,self.y) != gather_loc:
            data = {
                "x":gather_loc[0],
                "y":gather_loc[1],
                }
            print("Moving to gather point")
            response = requests.post(move_url,headers=headers, json=data)
            self.update_short(response)
        else:
            print("Gathering")
            response = requests.post(gather_url,headers=headers)
            self.update_short(response)

        return response.json()["data"]["cooldown"]["expiration"]
    
    def update_long(self, response):
        # print(json.dumps(response.json(),indent=6))
        data = None
        for character in response.json()["data"]["characters"]:
            if character["name"] == self.name:
                data = character

        self.inventory = data["inventory"]
        self.inventory_size = data["inventory_max_items"]
        self.hp = data["hp"]
        self.x = data["x"]
        self.y = data["y"]
        self.gold = data["gold"]
        
    def update_short(self, response):
        # print(json.dumps(response.json(),indent=6))
        data = response.json()["data"]["character"]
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

    def fight_cooking_loop(self, fight_loc=(0,1)):
        cooking_loc = (1,1)
        bank_loc = (4,1)

        fight_url = f"{server}/my/{self.name}/action/fight"
        rest_url = f"{server}/my/{self.name}/action/rest"
        cook_chicken_url = f"{server}/my/{self.name}/action/crafting"
        move_url = f"{server}/my/{self.name}/action/move"
        use_url = f"{server}/my/{self.name}/action/use"
        bank_url = f"{server}/my/{self.name}/action/bank/deposit/item"
        bank_gold_url = f"{server}/my/{self.name}/action/bank/deposit/gold"

        min_raw_chicken_to_cook = 10

        if self.get_inventory_fullness() > 90:
            if (self.x,self.y) != bank_loc:
                data = {
                    "x":bank_loc[0],
                    "y":bank_loc[1],
                    }
                print("Moving to bank")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_short(response)
            elif self.gold > 0:
                print("Depositing all gold")
                response = requests.post(bank_gold_url,headers=headers, json={"quantity":self.gold})
                self.update_short(response)
            else:
                print("Depositing all items")
                items = [item for item in self.inventory if item["quantity"] != 0]
                response = requests.post(bank_url,headers=headers, json=items)
                self.update_short(response)

        elif self.hp > 60:
            if (self.x,self.y) != fight_loc:
                data = {
                    "x":fight_loc[0],
                    "y":fight_loc[1],
                    }
                print("Moving to fight")
                response = requests.post(move_url,headers=headers, json=data)
                self.update_short(response)
            else:
                print("Fighting")
                response = requests.post(fight_url, headers=headers)
                self.update_long(response)
        else:
            if self.get_number_of_inventory_item("cooked_chicken") > 0:
                data = {
                    "code":"cooked_chicken",
                    "quantity":1
                    }
                print("Eating chicken")
                response = requests.post(use_url,headers=headers, json=data)
                self.update_short(response)
            elif self.get_number_of_inventory_item("raw_chicken") > min_raw_chicken_to_cook:
                if (self.x,self.y) != cooking_loc:
                    data = {
                        "x":cooking_loc[0],
                        "y":cooking_loc[1]
                        }
                    print("Moving to cook")
                    response = requests.post(move_url,headers=headers, json=data)
                    self.update_short(response)
                else:
                    data = {
                        "code":"cooked_chicken",
                        "quantity":self.get_number_of_inventory_item("raw_chicken")
                    }
                    print("Cooking chicken")
                    response = requests.post(cook_chicken_url,headers=headers, json=data)
                    self.update_short(response)
            else:
                print("Resting")
                response = requests.post(rest_url, headers=headers)
                self.update_short(response)
    
        return response.json()["data"]["cooldown"]["expiration"]

        
        

        

def parse_time(time_string):
    date_object = datetime.strptime(time_string, "%Y-%m-%dT%H:%M:%S.%fZ")
    date_object += timedelta(hours = 2) # Server is in different timezone

    return date_object


if __name__ == "__main__":
    maguy = Character("Maguy")
    fraise = Character("Fraise")
    celeste = Character("Celeste")
    dumber = Character("Dumber")
    pierre = Character("Pierre")
    
    characters_dict = {
        "Maguy":maguy,
        "Fraise":fraise,
        "Celeste":celeste,
        "Dumber":dumber,
        "Pierre":pierre
    }

    # characters_tasks = {
    #     "Maguy":"fight",
    #     "Fraise":"gather",
    #     "Celeste":"gather",
    #     "Dumber":"gather",
    #     "Pierre":"fight"
    # }

    fight_chicken_task = {
        "type":"fight",
        "data":(0,1)
    }

    fight_yellow_slime_task = {
        "type":"fight",
        "data":(4,-1)
    }

    fight_green_slime_task = {
        "type":"fight",
        "data":(3,-2)
    }

    gather_copper_task = {
        "type":"gather",
        "data":(2,0)
    }

    gather_iron_task = {
        "type":"gather",
        "data":(1,7)
    }

    characters_tasks = {
        "Maguy":gather_iron_task,
        "Fraise":fight_yellow_slime_task,
        "Celeste":fight_chicken_task,
        "Dumber":fight_chicken_task,
        "Pierre":gather_copper_task
    }
    
    characters_to_update = ["Maguy"]
    cooldown_list = [(datetime.now(),"Fraise"),
                    (datetime.now(),"Celeste"),
                    (datetime.now(),"Dumber"),
                    (datetime.now(),"Pierre")]

    while True :

        character_name = characters_to_update.pop(0)

        task_type = characters_tasks[character_name]["type"]
        task_data = characters_tasks[character_name]["data"]

        match task_type:
            case "gather":
                cooldown = characters_dict[character_name].gather_loop(task_data)
            case "fight":
                 cooldown = characters_dict[character_name].fight_cooking_loop(task_data)
            case _:
                print(f"Unknown task : {characters_tasks[character_name]}")
        
        cooldown = parse_time(cooldown)
        cooldown_list.append((cooldown,character_name))
        
        cooldown_list = sorted(cooldown_list, key=lambda x:x[0])
        cooldown, character_name = cooldown_list.pop(0)

        cooldown_seconds = max((cooldown-datetime.now()).total_seconds(),0) # max function in case code running time is greater than cooldown
        characters_to_update.append(character_name)

        print(f"\n{character_name} : cooldown {cooldown_seconds}")
        # print(cooldown_list)
        time.sleep(cooldown_seconds)

