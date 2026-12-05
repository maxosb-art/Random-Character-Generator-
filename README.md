# drafter-deployment-template-v1

# page flow home -> fantasy type -> character options -> background
# -> generate -> results -> final options

import random  # need this for random.choice things like (names, hair, companion, etc)
from dataclasses import dataclass  
from drafter import *  # all the drafter stuff (Page, Button, TextBox, route...)


# dataclass #1 (character)
# one Character object = one finished character
# i made this one first because State needs to use it
# every field is a str because i'm just storing text to show on the results page
@dataclass
class Character:
    name: str
    fantasy_type: str
    gender: str
    character_class: str
    primary_ability: str
    homeland: str
    family_background: str
    social_status: str
    appearance: str
    companion: str
    rival: str
    backstory: str


# dataclass #2 (state)
# state is basically the website's memory
# character_history is a list of Character objects. this is the list i loop
# through later on the final options page
@dataclass
class State:
    player_name: str
    fantasy_type: str
    gender: str
    character_class: str
    primary_ability: str
    homeland: str
    family_background: str
    social_status: str
    include_companion: bool
    has_rival: bool
    current_character: Character
    character_history: list[Character]


# route 1 home page
# TextBox name is "player_name" and that has to match the parameter in
# save_player_name below or drafter won't pass the value in
# state.player_name is the default text so if they come back it's still filled
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("The Fantasy Character Generator"),
        "Welcome to your own fantasy world!\n",
        "Pick some options and we'll mix them with random details.\n",
        "What should we call you?",
        TextBox("player_name", state.player_name, placeholder="Enter your name"),
        "\n",
        # second thing in Button is the NAME of the route it opens (a string)
        Button("Start Creating", "save_player_name")
    ])


# route 2 save the name
# how this works: button on index -> drafter calls this route and passes the
# textbox value in as player_name
# .strip() removes extra spaces so "   " counts as empty
@route
def save_player_name(state: State, player_name: str) -> Page:
    # blank name -> use "Adventurer" so later pages don't say "Welcome, !"
    if player_name.strip() == "":
        state.player_name = "Adventurer"
    else:
        state.player_name = player_name.strip()
    # return the next page by calling that route function directly
    return fantasy_type(state)


# route 3 pick the fantasy world
# SelectBox name, list of options, default choice
# the default is state.fantasy_type so it remembers what they picked before
@route
def fantasy_type(state: State) -> Page:
    return Page(state, [
        Header("Step 1: Choose Your Fantasy World"),
        "Welcome, " + state.player_name + "!\n",
        "Classic Fantasy: discovery, magic, and adventure.\n",
        "Dark Fantasy: secrets and hard choices.\n",
        SelectBox("chosen_fantasy_type", ["Classic Fantasy", "Dark Fantasy"],
                  state.fantasy_type),
        "\n",
        Button("Continue", "save_fantasy_type"),
        Button("Return Home", "index")
    ])


# route 4 save fantasy type
# parameter name chosen_fantasy_type matches the SelectBox name above
@route
def save_fantasy_type(state: State, chosen_fantasy_type: str) -> Page:
    state.fantasy_type = chosen_fantasy_type
    return character_options(state)


# route 5: character options page
# 3 dropdowns + 1 checkbox
# each input name needs its own matching parameter in save_character_options
# chosen_gender, chosen_class, chosen_ability, wants_companion
# CheckBox name, starting value -> text next to it is just a normal string
@route
def character_options(state: State) -> Page:
    return Page(state, [
        Header("Step 2: Choose Your Character"),
        "Character gender:",
        SelectBox("chosen_gender", ["Woman", "Man", "Nonbinary"], state.gender),
        "\n",
        "Character class:",
        SelectBox("chosen_class",
                  ["Mage", "Ranger", "Healer", "Bard", "Knight", "Scholar"],
                  state.character_class),
        "\n",
        "Main ability:",
        SelectBox("chosen_ability",
                  ["Nature Magic", "Healing", "Illusion", "Elemental Magic",
                   "Ancient Knowledge", "Light Magic"],
                  state.primary_ability),
        "\n",
        CheckBox("wants_companion", state.include_companion),
        " Give my character a companion\n",
        Button("Save Character Choices", "save_character_options"),
        Button("Back to Fantasy Type", "fantasy_type")
    ])


# route 6 save character options
# dropdown values come in as strings. the checkbox comes in as True/False
# because the parameter is annotated with bool forgot this at first and it
# was giving me a string
# order of the parameters doesn't matter as long as the names match
@route
def save_character_options(state: State, chosen_gender: str, chosen_class: str,
                           chosen_ability: str, wants_companion: bool) -> Page:
    state.gender = chosen_gender
    state.character_class = chosen_class
    state.primary_ability = chosen_ability
    state.include_companion = wants_companion
    return character_background(state)


# route 7 background page
# this one has all 4 input types: TextBox, TextArea, SelectBox, CheckBox
# TextArea is like TextBox but bigger, rows=4 is how tall the box is
# the rival checkbox decides if a rival gets generated later
@route
def character_background(state: State) -> Page:
    return Page(state, [
        Header("Step 3: Build Your Character's Background"),
        "Where did your character grow up?",
        TextBox("chosen_homeland", state.homeland,
                placeholder="Example: The Silverwood Kingdom"),
        "\n",
        "Describe your character's family or early life:",
        TextArea("chosen_family_background", state.family_background, rows=4),
        "\n",
        "Family social status:",
        SelectBox("chosen_social_status",
                  ["Commoner", "Merchant Family", "Noble Family", "Outcast"],
                  state.social_status),
        "\n",
        CheckBox("wants_rival", state.has_rival),
        " Give my character a rival\n",
        Button("Save Background", "save_character_background"),
        Button("Back to Character Options", "character_options")
    ])


# route 8 save background
# saves all 4 values into state, then goes to the summary page
@route
def save_character_background(state: State, chosen_homeland: str,
                              chosen_family_background: str,
                              chosen_social_status: str,
                              wants_rival: bool) -> Page:
    # empty homeland would make the backstory sentence read weird
    # "comes from . " so i use a default place instead
    if chosen_homeland.strip() == "":
        state.homeland = "the Uncharted Lands"
    else:
        state.homeland = chosen_homeland.strip()

    # empty family background is handled later in build_character
    state.family_background = chosen_family_background.strip()
    state.social_status = chosen_social_status
    state.has_rival = wants_rival
    return generate_character(state)


# route 9 summary page before generating
# this just shows what they picked so they can go back and change stuff
# str() is needed on the bools because you can't add a bool to a string with +
@route
def generate_character(state: State) -> Page:
    return Page(state, [
        Header("Step 4: Ready to Generate"),
        "Fantasy world: " + state.fantasy_type + "\n",
        "Gender: " + state.gender + "\n",
        "Class: " + state.character_class + "\n",
        "Main ability: " + state.primary_ability + "\n",
        "Homeland: " + state.homeland + "\n",
        "Social status: " + state.social_status + "\n",
        "Companion included: " + str(state.include_companion) + "\n",
        "Rival included: " + str(state.has_rival) + "\n",
        Button("Generate My Character", "build_character"),
        Button("Edit Background", "character_background")
    ])


# route 10 build the character ,all the random stuff happens here
# plan: use the user's choices + random picks -> make a Character object ->
# save it in state -> show the results page
@route
def build_character(state: State) -> Page:
    # name 
    # pick the name list based on the gender they chose
    # the else covers nonbinary since it's the only option left
    if state.gender == "Woman":
        name = random.choice(["Elara", "Mira", "Rowan", "Lyra", "Seren"])
    elif state.gender == "Man":
        name = random.choice(["Alden", "Finn", "Cedric", "Orin", "Tarin"])
    else:
        name = random.choice(["Ash", "Sage", "River", "Ari", "Morgan"])

    # appearance pieces 
    # random.choice grabs one item out of the list
    hair = random.choice(["dark braided hair", "short silver hair",
                          "curly auburn hair", "long black hair",
                          "wavy golden hair"])
    eyes = random.choice(["green eyes", "gray eyes", "brown eyes",
                          "blue eyes", "amber eyes"])
    clothing = random.choice(["a traveling cloak", "scholar's robes",
                              "a forest-green coat", "a decorated tunic",
                              "simple clothes marked with family colors"])

    # dark fantasy gets a spooky description, anything else classic gets the
    # adventurous one. the first part of each sentence is the same, only the
    # ending changes. setting is a sentence used in the backstory later
    if state.fantasy_type == "Dark Fantasy":
        appearance = ("They have " + hair + ", " + eyes + ", and wear " +
                      clothing + ". Their look has a mysterious, weathered quality.")
        setting = "Their homeland is filled with old secrets and forgotten places."
    else:
        appearance = ("They have " + hair + ", " + eyes + ", and wear " +
                      clothing + ". Their look suggests a curious and determined traveler.")
        setting = "Their homeland is known for its colorful festivals and old legends."

    # extra ability is separate from the main ability they picked
    # it just adds a bit more detail to the backstory
    extra_ability = random.choice(["speaking with animals", "reading ancient maps",
                                   "creating clever illusions",
                                   "understanding forgotten languages",
                                   "finding hidden paths"])

    # companion 
    # only random pick if the checkbox was checked (True)
    # otherwise store a message so the results page isn't blank
    if state.include_companion:
        companion = random.choice(["a small owl named Pebble",
                                   "a clever fox named Bramble",
                                   "a tiny dragon named Cinder",
                                   "a loyal dog named Fern"])
    else:
        companion = "No companion was selected."

    # rival 
    if state.has_rival:
        rival = random.choice(["a former friend who became a competitor",
                               "a mysterious traveler with the same goal",
                               "a noble who doubts the character's abilities",
                               "a rival scholar searching for the same secret"])
    else:
        rival = "No rival was selected."

    # if they skipped the family box, fill in a default sentence
    # family_story is what gets saved 
    if state.family_background == "":
        family_story = "Their early life remains a mystery."
    else:
        family_story = state.family_background

    # backstory
    # building one long string by adding pieces together with +
    backstory = (name + " comes from " + state.homeland + ". " + family_story +
                 " " + setting + " As a " + state.character_class +
                 ", they are known for " + state.primary_ability +
                 " and for " + extra_ability + ".")

    # only mention the rival if picked
    if state.has_rival:
        backstory = backstory + " Their journey is complicated by " + rival + "."

    # make the Character object. the order here has to match the order of the
    # fields in the dataclass up top
    new_character = Character(name, state.fantasy_type, state.gender,
                              state.character_class, state.primary_ability,
                              state.homeland, family_story, state.social_status,
                              appearance, companion, rival, backstory)

    # current_character is the one shown on the results page
    # append adds it to the history list so older characters aren't lost
    state.current_character = new_character
    state.character_history.append(new_character)
    return character_results(state)


# route 11 results page
# pulls everything from state.current_character (a Character object)
# dot notation gets each field, like character.name
@route
def character_results(state: State) -> Page:
    character = state.current_character
    return Page(state, [
        Header("Your Character Has Been Created!"),
        Header(character.name),
        "Fantasy type: " + character.fantasy_type + "\n",
        "Gender: " + character.gender + "\n",
        "Class: " + character.character_class + "\n",
        "Main ability: " + character.primary_ability + "\n",
        "Homeland: " + character.homeland + "\n",
        "Family background: " + character.family_background + "\n",
        "Social status: " + character.social_status + "\n",
        Header("Appearance"),
        character.appearance + "\n",
        Header("Companion"),
        character.companion + "\n",
        Header("Rival"),
        character.rival + "\n",
        Header("Character Backstory"),
        character.backstory + "\n",
        # len() gives how many characters are in the list
        "Characters created so far: " + str(len(state.character_history)) + "\n",
        Button("Continue to Final Options", "final_options"),
        Button("Create Another Character", "new_character")
    ])


# route 12 final options
# THE LOOP (project requirement): goes through every Character in
# character_history and adds a one line summary to the page
# i build the page as a list first (content) since a for loop can't go inside
# the Page([...]) list directly. then i add the buttons at the end
@route
def final_options(state: State) -> Page:
    content = [
        Header("Final Options"),
        "You have created " + str(len(state.character_history)) + " character(s).\n",
        "Your character collection:\n"
    ]

    for character in state.character_history:
        content.append(character.name + " - " + character.character_class +
                       " (" + character.fantasy_type + ")\n")

    content.append(Button("Create Another Character", "new_character"))
    content.append(Button("Return to Home", "index"))
    return Page(state, content)


# route 13 new character
# resets the choices back to the starting defaults so the old character's
# options don't carry over. does NOT touch character_history, so the
# final options page still lists every character made so far
# (player_name also stays so they don't have to retype it)
@route
def new_character(state: State) -> Page:
    state.fantasy_type = "Classic Fantasy"
    state.gender = "Woman"
    state.character_class = "Ranger"
    state.primary_ability = "Nature Magic"
    state.homeland = ""
    state.family_background = ""
    state.social_status = "Commoner"
    state.include_companion = False
    state.has_rival = False
    return fantasy_type(state)


# start the site this gotta be the last thing in the file
# the State(...) values are the starting values, in the same order as the
# fields in the State dataclass. current_character starts as a blank
# placeholder Character and history starts as an empty list []
# theme: there's no "dark" theme in drafter, yorha is a dark one
start_server(
    State("", "Classic Fantasy", "Woman", "Ranger", "Nature Magic", "", "",
          "Commoner", False, False,
          Character("Not generated yet", "", "", "", "", "", "", "", "", "", "", ""),
          []),
    site_title="Fantasy Character Generator",
    theme="yorha"
)


fantasy_character_generator (3).py
Code
hey look over this code and give me a bunch of way's too improve on it specifically I want to write more options for my user and I want it to all work in drafter
I went through your entire Fantasy Character Generator code. Overall, I think you have a really good foundation. You already have the important pieces working:

Multiple Drafter pages and routes.

User input through TextBox, TextArea, SelectBox, and CheckBox.

Dataclasses (Character and State).

Random character generation with random.choice().

Conditional generation based on user selections.

A list that stores previously generated characters.

A for loop that displays your character collection.

My biggest recommendation is to make the generator feel less like a simple random character creator and more like a customizable fantasy RPG character generator.

I would add more choices for the user, but also make those choices actually influence the generated character. That will make the program much more interesting.

1. My biggest recommendation: Add more character options
Here are the features I'd consider adding, ranked by how useful I think they would be.

2. New options I would add
These are all features you can build using the Drafter components you're already using.

The Iconic Characters of First Edition AD&D Players Handbook | Dungeons and dragons, D&d, Advanced dungeons and dragons

1. Character race / species

Let users choose:

Human

Elf

Dwarf

Orc

Halfling

Dragonborn

Fairy

This could influence appearance, abilities, and backstory.

High priority
AI Game Asset Generator — Create Game Art Free | Nano Banana 2

2. Preferred weapon

Sword

Bow

Staff

Daggers

Warhammer

Spear

No weapon

The weapon could appear in the character's appearance and backstory.

【ファンタジーキャラクターセット Vol.1 冒険者編】冒険者・弓使い・戦士・僧侶・アサシンの立ち絵素材5人セット・表情差分あり - 素材POMPACK - BOOTH

3. Personality

Brave

Intelligent

Mischievous

Quiet

Reckless

Kind

Ambitious

You could use this to generate a personality description.

Talisman of Pure Good 5e — Caverns & Creatures

4. Special item

Enchanted necklace

Ancient sword

Magical book

Cursed ring

Mysterious crystal

Family heirloom

Randomly assign an item or let the user select one.

Map of Faladrim | Friends & Fables

5. Homeland environment

Enchanted forest

Frozen mountains

Desert kingdom

Floating islands

Underground city

Coastal village

This could change the setting descriptions in the backstory.

Mastering WoW Classic 20th Anniversary: Unveiling the Sec...

6. Companion type

Instead of only having a random companion, let users choose:

Animal

Magical creature

Dragon

Spirit

No preference

Then randomly generate the actual companion.

3. More advanced options
Once those are working, I'd consider these:

Feature

What it adds

Character flaw

A weakness such as arrogance or impatience

Greatest fear

Gives the character more depth

Life goal

Find a lost city, become king, discover magic

Secret

Something the character hides

Faction

A guild, royal family, thieves' group, etc.

Magical element

Fire, water, earth, air, shadow

Reputation

Hero, criminal, unknown, legendary

Character alignment

Lawful, chaotic, neutral

Quest

A randomly generated mission

Special ability

An additional power based on class

My favorite idea: Add a character's greatest strength, greatest weakness, and life goal. These three details could make the backstories significantly more interesting.

4. How to add these options in Drafter
This is probably the most important part. You want to make sure everything works with your existing routing system.

Let's use race, weapon, and personality as an example.

Step 1: Add the fields to your Character dataclass
Your current Character dataclass stores all the information displayed on the results page.

Add three fields:

race: str
weapon: str
personality: str

For example:

@dataclass
class Character:
    name: str
    fantasy_type: str
    gender: str
    character_class: str
    primary_ability: str
    homeland: str
    family_background: str
    social_status: str
    appearance: str
    companion: str
    rival: str
    backstory: str

    # NEW OPTIONS
    race: str
    weapon: str
    personality: str

Step 2: Add them to State
Remember, State stores the user's selections before the character is generated.

Add:

race: str
weapon: str
personality: str

Give them default values in your start_server() State initialization later.

Step 3: Put the options on your Drafter page
You can add these directly to your existing character_options() page.

"Character Race:",
SelectBox("chosen_race",
          ["Human", "Elf", "Dwarf", "Orc",
           "Halfling", "Dragonborn", "Fairy"],
          state.race),
"\n",

"Preferred Weapon:",
SelectBox("chosen_weapon",
          ["Sword", "Bow", "Staff", "Daggers",
           "Warhammer", "Spear", "None"],
          state.weapon),
"\n",

"Personality:",
SelectBox("chosen_personality",
          ["Brave", "Intelligent", "Mischievous",
           "Quiet", "Reckless", "Kind", "Ambitious"],
          state.personality),
"\n",

These use the same SelectBox component you're already using, so you aren't introducing a new type of Drafter input.

Step 4: Save the options
Your save_character_options() route needs to receive the three new values.

def save_character_options(
    state: State,
    chosen_gender: str,
    chosen_class: str,
    chosen_ability: str,
    wants_companion: bool,
    chosen_race: str,
    chosen_weapon: str,
    chosen_personality: str
) -> Page:

    state.gender = chosen_gender
    state.character_class = chosen_class
    state.primary_ability = chosen_ability
    state.include_companion = wants_companion

    # NEW
    state.race = chosen_race
    state.weapon = chosen_weapon
    state.personality = chosen_personality

    return character_background(state)

The important Drafter rule is that the names in your SelectBox components must match the parameter names in your route.

For example:

SelectBox("chosen_race", ...)

chosen_race: str

Those names match, so Drafter can pass the selection correctly.

Step 5: Use the new options in character generation
This is where things get interesting.

You don't want to simply save the selections. You want them to affect the generated character.

For example, you could add this to build_character():

# Generate a race-specific description
if state.race == "Elf":
    race_description = "They have an unusually strong connection to nature."
elif state.race == "Dwarf":
    race_description = "They are known for their craftsmanship and resilience."
elif state.race == "Dragonborn":
    race_description = "They carry the ancient blood of dragons."
else:
    race_description = "They come from a long line of adventurers."

# Personality description
if state.personality == "Brave":
    personality_description = "They rarely back down from a challenge."
elif state.personality == "Intelligent":
    personality_description = "They prefer solving problems through knowledge."
elif state.personality == "Mischievous":
    personality_description = "They enjoy tricks and clever schemes."
else:
    personality_description = "They have a personality that makes them unique."

You can then combine these descriptions with your existing backstory.

For example:

backstory = (
    name + " comes from " + state.homeland + ". "
    + family_story + " "
    + race_description + " "
    + personality_description + " "
    + "As a " + state.character_class
    + ", they are known for " + state.primary_ability + "."
)

You would also save the three selections in your Character(...) constructor and display them on the results page.

Step 6: Update the Character constructor
This is a really important step because your Character dataclass now has three additional fields.

Change your existing constructor in build_character() to include:

new_character = Character(
    name, state.fantasy_type, state.gender,
    state.character_class, state.primary_ability,
    state.homeland, family_story, state.social_status,
    appearance, companion, rival, backstory,

    # NEW
    state.race,
    state.weapon,
    state.personality
)

Also update the blank Character(...) placeholder in start_server() with three additional empty strings.

Step 7: Display the new options
Inside character_results(), add:

"Race: " + character.race + "\n",
"Weapon: " + character.weapon + "\n",
"Personality: " + character.personality + "\n",

Step 8: Update new_character()
You also need to reset the new selections when someone creates another character.

state.race = "Human"
state.weapon = "Sword"
state.personality = "Brave"

Otherwise, the old choices will carry over.

5. Other improvements I'd make to your existing code
Beyond adding options, there are a few things I'd improve.

1. Make character classes influence generation.

Currently, someone can select Mage, Ranger, or Knight, but the generation process doesn't really change based on their class.

I'd add conditional descriptions:

if state.character_class == "Mage":
    class_description = "They have spent years studying the arcane arts."
elif state.character_class == "Ranger":
    class_description = "They are skilled at navigating dangerous wilderness."
elif state.character_class == "Knight":
    class_description = "They follow a strict code of honor."
else:
    class_description = "They have developed unique skills through experience."

This would make each class feel different.

2. Make fantasy types influence more than appearance.

Currently, Classic Fantasy and Dark Fantasy mainly change two descriptions.

I'd give them different:

Companion possibilities.

Rival possibilities.

Backstory events.

Special items.

Quests.

3. Add a reroll button.

On the results page, add:

Button("Generate Another Version", "build_character")

This lets users keep their selections but get a completely different randomized character.

4. Improve your character collection.

Your character_history is already a great feature. I'd expand the final page to show more information:

Character name.

Race.

Class.

Homeland.

Fantasy type.

You could also add a button to view an individual character again.

5. Improve your random generation.

Instead of putting all your random lists inside build_character(), organize them at the top of the program.

For example:

ELF_NAMES = ["Elara", "Mira", "Lyra", "Seren"]

HUMAN_NAMES = ["Alden", "Finn", "Cedric", "Orin"]

WEAPONS = ["Sword", "Bow", "Staff", "Daggers"]

COMPANIONS = [
    "a small owl named Pebble",
    "a clever fox named Bramble",
    "a tiny dragon named Cinder"
]

This makes your program easier to maintain and gives you one place to add more possibilities.

6. My suggested new website structure
If I were developing your project, I'd organize the pages like this:

Home Page

Player name and introduction

Step 1: Fantasy World

Classic, Dark, Medieval, Mythological

Step 2: Character Identity

Race, gender, class, personality

Step 3: Abilities and Equipment

Magic, weapon, special item

Step 4: Background

Homeland, family, social status, rival

Step 5: Generate Character

Combine user selections with random details

Character Results

Full character profile and backstory

Character Collection

View all previously generated characters

7. What I'd prioritize
Here is the order I'd actually work in so you don't overwhelm yourself or break your existing program.

Development checklist

0/8 completed

Add character race

Update State, Character, the input page, generation, and results.


Add personality

Make personality influence the backstory.


Add weapons and special items

Give characters equipment.


Make classes affect generation

Give each class unique descriptions and abilities.


Expand fantasy worlds

Add more settings and different random possibilities.


Add quests and character flaws

Make generated characters more interesting.


Improve character collection

Display more information and revisit old characters.


Add reroll functionality

Generate another version without resetting selections.

My final advice
I wouldn't completely rewrite your program. Your existing Drafter structure is good, and you already have a working foundation.

I'd focus on making the random generation smarter. The best generators are ones where the user's choices actually change what gets generated.

One thing I'd particularly like to help you build next: a system where your character's race, class, personality, and fantasy world all influence the random backstory. That would make this project considerably more impressive without requiring you to learn a completely different programming system.

One technical note: whenever you add a field to a dataclass, remember to update every constructor, including your initial placeholder and State(...) initialization. That's the easiest way to avoid errors while expanding this project.

i also want to improve the name option i want to be able to name my chracter
Absolutely! I actually think this is one of the best improvements you could make. Instead of automatically generating every character's name, let the user decide whether they want to name their character themselves or have the program generate one.

I'd implement three naming options:

Choose my own name – User types in a name.

Generate a random name – Your existing random name system.

Surprise me – Generate a completely random name regardless of gender.

1. Add a name input to your character options page
Inside character_options(), add:

"How would you like to name your character?",

SelectBox("name_choice",
          ["I want to choose my own name",
           "Generate a random name"],
          state.name_choice),

"\n",

"Enter your character's name (optional):",

TextBox("custom_name", state.custom_name,
        placeholder="Enter character name"),

"\n",

This lets the user choose their naming method and enter a name.

2. Add two fields to State
Add these to your State dataclass:

name_choice: str
custom_name: str

3. Update save_character_options()
Add two parameters:

name_choice: str,
custom_name: str

Then save them:

state.name_choice = name_choice
state.custom_name = custom_name.strip()

4. Change your build_character() function
Currently, you have this:

if state.gender == "Woman":
    name = random.choice(["Elara", "Mira", "Rowan", "Lyra", "Seren"])
elif state.gender == "Man":
    name = random.choice(["Alden", "Finn", "Cedric", "Orin", "Tarin"])
else:
    name = random.choice(["Ash", "Sage", "River", "Ari", "Morgan"])

Replace it with:

# Character name generation

if state.name_choice == "I want to choose my own name" and state.custom_name != "":
    name = state.custom_name

else:
    if state.gender == "Woman":
        name = random.choice(["Elara", "Mira", "Rowan", "Lyra", "Seren"])
    elif state.gender == "Man":
        name = random.choice(["Alden", "Finn", "Cedric", "Orin", "Tarin"])
    else:
        name = random.choice(["Ash", "Sage", "River", "Ari", "Morgan"])

Now the program uses the user's name if they entered one. Otherwise, it generates a random name.

5. Update your new_character() function
Add:

state.name_choice = "Generate a random name"
state.custom_name = ""

This resets the naming choices when someone creates another character.

6. One more improvement I'd recommend
Eventually, I'd expand your name generator to have different naming styles depending on race and fantasy world.

For example:

Race

Example names

Elf

Aelindra, Faelar, Sylvara

Dwarf

Thorin, Bruni, Dagna

Human

Alden, Mira, Cedric

Dragonborn

Vaerix, Zyra, Drakhan

Fairy

Luma, Faye, Twinkle

That way, if someone chooses an Elf, the random name generator selects from an Elf name collection.

One important Drafter detail: Your TextBox and SelectBox names must match the parameters in the route that receives their values.

I'd also recommend eventually making the custom-name field conditional, so it only appears when the user selects the custom-name option. That would make your interface cleaner.






