# TODO list by order of priority
- Auto weapon crafting
- Auto weapon recycling


# Bank inventory management
Bank size is generous but still limited, two ways to manage unanted resources :
1. Make lowest tier item with it and recycle it (or use it) until there's none
Exemple : unwanted copper ore -> repeat [make copper bar, make copper glove (or other copper item), recycle it]
This is to advance in the recycling achievement
2. Delete the items
When both recycling achievements are completed (5000 items recylced) no need to recycle for unwanted resources. So we just delete them

TODO
- Define at what point a resource becomes unwanted
    - All receipe that involves make unwanted items ?

To think about : unwanted equipment. This will probably take a lot of slots very quickly. Problem present in the definition of an unwanted resource

# Auto gear crafting
- Passive gear crafting
Look at what resources are in bank, if not best item to craft is not in equal number of characters, craft it
- Passive gear equipment : always have the best possible gear from what's in storage
- Active gear crafting, when power level is under requirements to fight a monster look at what's achievable and craft sufficient gear for it

# Gear management
- make system to require gear from other characters

# Auto task completion
- compute if task can be done
    - gather : gathering resource level, map accessibility
    - fight : fight simulation, map accessibility 

# Task handler (name idea : TaskMaster)
- remove tasks from character task, should be handled by task handler

# Brain (name idea : GreyMatter)
- make a brain to compute any requirements and path to requierements
- Task ahndle should be the one generating tasks and asigning them, but the required informations should be computed by brain