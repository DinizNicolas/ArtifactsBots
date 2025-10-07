import requests
import time
import json

from secret_token import TOKEN

server = "https://api.artifactsmmo.com"
character = "Maguy" 
headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {TOKEN}"
    }

class Maguy():
    def __init__(self):
        response = requests.get("https://api.artifactsmmo.com/my/characters?page=1&size=50", headers=headers)
        
        data = response.json()["data"][0]
        
        self.map_id = data["map_id"]
        self.x = data["x"]
        self.y = data["y"]

        self.hp = data["hp"]
        self.inventory = data["inventory"]

    def get_number_of_inventory_item(self,item_code):
        count = 0
        for item in self.inventory:
            if item["code"] == item_code:
                count = item["quantity"]
                break
        
        return count

    def gather_loop(self,gather_loc=(-1,0)):
        move_url = f"{server}/my/{character}/action/move"
        gather_url = f"{server}/my/{character}/action/gathering"

        if (self.x,self.y) != gather_loc:
            data = {
                "x":fight_loc[0],
                "y":fight_loc[1],
                }
            print("Moving to gather point")
            response = requests.post(move_url,headers=headers, json=data)
            self.update_short(response)
        else:
            print("Gathering")
            response = requests.post(gather_url,headers=headers)

        return response.json()["data"]["cooldown"]["remaining_seconds"]
    
    def update_long(self, response):
        print(json.dumps(response.json(),indent=6))
        self.inventory = response.json()["data"]["characters"][0]["inventory"]
        self.hp = response.json()["data"]["characters"][0]["hp"]
        self.x = response.json()["data"]["characters"][0]["x"]
        self.y = response.json()["data"]["characters"][0]["y"]
        
    def update_short(self, response):
        print(json.dumps(response.json(),indent=6))
        self.inventory = response.json()["data"]["character"]["inventory"]
        self.hp = response.json()["data"]["character"]["hp"]
        self.x = response.json()["data"]["character"]["x"]
        self.y = response.json()["data"]["character"]["y"]

    def fight_cooking_loop(self):
        fight_loc = (0,1)
        cooking_loc = (1,1)

        fight_url = f"{server}/my/{character}/action/fight"
        rest_url = f"{server}/my/{character}/action/rest"
        cook_chicken_url = f"{server}/my/{character}/action/crafting"
        move_url = f"{server}/my/{character}/action/move"
        use_url = f"{server}/my/{character}/action/use"

        min_raw_chicken_to_cook = 10

        if self.hp > 60:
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
                        "quantity":min_raw_chicken_to_cook
                    }
                    print("Cooking chicken")
                    response = requests.post(cook_chicken_url,headers=headers, json=data)
                    self.update_short(response)
            else:
                print("Resting")
                response = requests.post(rest_url, headers=headers)
                self.update_short(response)
    
        return response.json()["data"]["cooldown"]["remaining_seconds"]

        
        

        




if __name__ == "__main__":
    maguy = Maguy()


    while True :
        cooldown = maguy.gather_loop((2,0))
       
        cooldown = maguy.fight_cooking_loop()
        
        print(f"Cooldown {cooldown}")
        time.sleep(cooldown)

