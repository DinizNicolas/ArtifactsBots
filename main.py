import time

from datetime import datetime, timedelta

from Character import Character
from constants import tasksdict
import config

import tasks

def parse_time(time_string):
    date_object = datetime.strptime(time_string, "%Y-%m-%dT%H:%M:%S.%fZ")
    date_object += timedelta(hours = config.timezonedelta) # Server is in a different timezone

    return date_object

if __name__ == "__main__":
    
    characters_dict = {
        "Maguy":Character("Maguy"),
        "Fraise":Character("Fraise"),
        "Celeste":Character("Celeste"),
        "Dumber":Character("Dumber"),
        "Pierre":Character("Pierre")
    }

    characters_tasks = {
        "Maguy":tasksdict.gather_coal_task,
        "Fraise":tasksdict.fight_yellow_slime_task,
        "Celeste":tasksdict.gather_sunflower_task,
        "Dumber":tasksdict.gather_ash_tree_task,
        "Pierre":tasksdict.gather_gudgeon_task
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
                cooldown = tasks.gather_loop(characters_dict[character_name], task_data)
            case "fight":
                cooldown = tasks.fight_cooking_loop(characters_dict[character_name], task_data)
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

