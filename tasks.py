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

def gather_loop(character,gather_loc=(-1,0)):
        move_url = f"{server}/my/{character.name}/action/move"
        gather_url = f"{server}/my/{character.name}/action/gathering"
        bank_url = f"{server}/my/{character.name}/action/bank/deposit/item"
        bank_gold_url = f"{server}/my/{character.name}/action/bank/deposit/gold"
        bank_loc = locations.bank

        # print(f"fullness {character.get_inventory_fullness()}")

        if character.get_inventory_fullness() > config.max_inventory_fullness:
            if (character.x,character.y) != bank_loc:
                data = {
                    "x":bank_loc[0],
                    "y":bank_loc[1],
                    }
                print("Moving to bank")
                response = requests.post(move_url,headers=headers, json=data)
                character.update_character(response)
            elif character.gold > 0:
                print("Depositing all gold")
                response = requests.post(bank_gold_url,headers=headers, json={"quantity":character.gold})
                character.update_character(response)
            else:
                print("Depositing all items")
                items = [item for item in character.inventory if item["quantity"] != 0]
                response = requests.post(bank_url,headers=headers, json=items)
                character.update_character(response)
        elif (character.x,character.y) != gather_loc:
            data = {
                "x":gather_loc[0],
                "y":gather_loc[1],
                }
            print("Moving to gather point")
            response = requests.post(move_url,headers=headers, json=data)
            character.update_character(response)
        else:
            print("Gathering")
            response = requests.post(gather_url,headers=headers)
            character.update_character(response)

        return response.json()["data"]["cooldown"]["expiration"]

def fight_cooking_loop(character, fight_loc=(0,1)):
    cooking_loc = locations.cooking
    bank_loc = locations.bank

    fight_url = f"{server}/my/{character.name}/action/fight"
    rest_url = f"{server}/my/{character.name}/action/rest"
    cook_chicken_url = f"{server}/my/{character.name}/action/crafting"
    move_url = f"{server}/my/{character.name}/action/move"
    use_url = f"{server}/my/{character.name}/action/use"
    bank_url = f"{server}/my/{character.name}/action/bank/deposit/item"
    bank_gold_url = f"{server}/my/{character.name}/action/bank/deposit/gold"

    if character.get_inventory_fullness() > config.max_inventory_fullness:
        if (character.x,character.y) != bank_loc:
            data = {
                "x":bank_loc[0],
                "y":bank_loc[1],
                }
            print("Moving to bank")
            response = requests.post(move_url,headers=headers, json=data)
            character.update_character(response)
        elif character.gold > 0:
            print("Depositing all gold")
            response = requests.post(bank_gold_url,headers=headers, json={"quantity":character.gold})
            character.update_character(response)
        else:
            print("Depositing all items")
            items = [item for item in character.inventory if item["quantity"] != 0]
            response = requests.post(bank_url,headers=headers, json=items)
            character.update_character(response)

    elif character.hp > config.min_hp_before_healing:
        if (character.x,character.y) != fight_loc:
            data = {
                "x":fight_loc[0],
                "y":fight_loc[1],
                }
            print("Moving to fight")
            response = requests.post(move_url,headers=headers, json=data)
            character.update_character(response)
        else:
            print("Fighting")
            response = requests.post(fight_url, headers=headers)
            character.update_character(response)
    else:
        if character.get_number_of_inventory_item("cooked_chicken") > 0:
            data = {
                "code":"cooked_chicken",
                "quantity":1
                }
            print("Eating chicken")
            response = requests.post(use_url,headers=headers, json=data)
            character.update_character(response)
        elif character.get_number_of_inventory_item("raw_chicken") > config.min_raw_chicken_to_cook:
            if (character.x,character.y) != cooking_loc:
                data = {
                    "x":cooking_loc[0],
                    "y":cooking_loc[1]
                    }
                print("Moving to cook")
                response = requests.post(move_url,headers=headers, json=data)
                character.update_character(response)
            else:
                data = {
                    "code":"cooked_chicken",
                    "quantity":character.get_number_of_inventory_item("raw_chicken")
                }
                print("Cooking chicken")
                response = requests.post(cook_chicken_url,headers=headers, json=data)
                character.update_character(response)
        else:
            print("Resting")
            response = requests.post(rest_url, headers=headers)
            character.update_character(response)

    return response.json()["data"]["cooldown"]["expiration"]