# Fantasy Character Generator (expanded version)
# page flow: home -> fantasy world -> character -> looks & personality
# -> background -> summary -> generate -> story -> write your ending
# -> final options
#
# IMPORTANT: run make_images.py ONE time first so the "images" folder exists
# (the images folder has to be in the same folder as this file)

import random  # random.choice picks one thing out of a list
from dataclasses import dataclass
from drafter import *  # Page, Button, TextBox, TextArea, SelectBox, CheckBox, Image...


# ---------------------------------------------------------------------------
# dataclasses
# ---------------------------------------------------------------------------

# one Character object = one finished character
# story is a list of strings (one string per paragraph) so the results page
# can loop over it and show every paragraph
@dataclass
class Character:
    name: str
    fantasy_type: str
    gender: str
    race: str
    character_class: str
    primary_ability: str
    personality: str
    weapon: str
    homeland: str
    family_background: str
    social_status: str
    appearance: str
    companion: str
    companion_kind: str  # "owl", "fox", "dragon", "dog" or "none" (for the picture)
    rival: str
    story: list[str]
    ending_note: str  # the text the user types at the very end


# state is the website's memory
@dataclass
class State:
    player_name: str
    character_name: str
    fantasy_type: str
    gender: str
    race: str
    character_class: str
    primary_ability: str
    hair: str
    eyes: str
    clothing: str
    personality: str
    weapon: str
    homeland: str
    family_background: str
    social_status: str
    include_companion: bool
    has_rival: bool
    current_character: Character
    character_history: list[Character]


# ---------------------------------------------------------------------------
# helper functions (these are NOT routes, they just return values)
# ---------------------------------------------------------------------------

# returns the picture file name for a fantasy world
def world_picture(fantasy_type: str) -> str:
    if fantasy_type == "Dark Fantasy":
        return "images/world_dark.png"
    elif fantasy_type == "Fairy Tale Fantasy":
        return "images/world_fairy.png"
    else:
        return "images/world_classic.png"


# returns the picture file name for a class
# lower() makes "Mage" into "mage" so it matches the file name
def class_picture(character_class: str) -> str:
    return "images/" + character_class.lower() + ".png"


# if the user picked "Surprise Me" choose a random option, otherwise keep
# what they picked
def pick_or_random(choice: str, options: list[str]) -> str:
    if choice == "Surprise Me":
        return random.choice(options)
    else:
        return choice


# a sentence about how the character was trained, based on their class
def class_training(character_class: str) -> str:
    if character_class == "Mage":
        return ("As a child they kept finding strange glowing letters in the "
                "margins of old books, and an elderly wizard soon took them "
                "on as an apprentice.")
    elif character_class == "Ranger":
        return ("They spent most of their childhood wandering the wilds, and "
                "a retired scout taught them to track, hunt, and read the "
                "weather in the clouds.")
    elif character_class == "Healer":
        return ("After nursing a wounded bird back to health, they began "
                "studying herbs at the village temple under a patient old "
                "priestess.")
    elif character_class == "Bard":
        return ("They could remember any song after hearing it once, and a "
                "traveling minstrel taught them that a good story can be "
                "stronger than a sword.")
    elif character_class == "Knight":
        return ("They trained in the castle yard from sunrise to sunset, "
                "swinging wooden swords until their hands were covered in "
                "blisters.")
    elif character_class == "Scholar":
        return ("They hid in the library after dark, reading every scroll "
                "they could find until the librarian gave up and handed "
                "them the keys.")
    elif character_class == "Rogue":
        return ("They learned to pick locks and slip through crowds on the "
                "back streets, where a quiet thief taught them that "
                "information is worth more than gold.")
    else:
        return ("They knelt in the old chapel and swore an oath to protect "
                "the weak, and a battle-scarred paladin trained them in "
                "sword and prayer.")


# a sentence about their social status
def status_line(social_status: str) -> str:
    if social_status == "Noble Family":
        return "Growing up in a noble house meant tutors, feasts, and a lot of expectations."
    elif social_status == "Merchant Family":
        return "Growing up around caravans and market stalls taught them how to haggle and how to read people."
    elif social_status == "Outcast":
        return "Being an outcast meant they learned early to depend on themselves and no one else."
    else:
        return "Growing up as a commoner meant long days of hard work, but also close friends."


# a sentence about their personality
def personality_line(personality: str) -> str:
    if personality == "Brave":
        return "Their courage is famous, though it sometimes pulls them into fights they should have avoided."
    elif personality == "Curious":
        return "Their curiosity leads them to open every door and ask every question, even the dangerous ones."
    elif personality == "Cunning":
        return "They always have a plan, and usually a backup plan for the backup plan."
    elif personality == "Kind":
        return "Their kindness is so strong that strangers trust them within minutes."
    elif personality == "Stubborn":
        return "Once they decide something, nothing in the world can change their mind."
    else:
        return "They joke when nervous, which means they joke a lot."


# ---------------------------------------------------------------------------
# route 1: home page
# ---------------------------------------------------------------------------
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("The Fantasy Character Generator"),
        Image("images/world_classic.png", width=200),
        Image("images/world_dark.png", width=200),
        Image("images/world_fairy.png", width=200),
        "\nWelcome to your own fantasy world!\n",
        "Pick some options and we'll mix them with random details to write "
        "your character's story.\n",
        "What should we call you?",
        TextBox("player_name", state.player_name, placeholder="Enter your name"),
        "\n",
        Button("Start Creating", "save_player_name")
    ])


# route 2: save the player's name
@route
def save_player_name(state: State, player_name: str) -> Page:
    if player_name.strip() == "":
        state.player_name = "Adventurer"
    else:
        state.player_name = player_name.strip()
    return fantasy_type(state)


# ---------------------------------------------------------------------------
# route 3: pick the world
# ---------------------------------------------------------------------------
@route
def fantasy_type(state: State) -> Page:
    return Page(state, [
        Header("Step 1: Choose Your Fantasy World"),
        "Welcome, " + state.player_name + "!\n",
        Image(world_picture(state.fantasy_type), width=300),
        "\nClassic Fantasy: discovery, magic, and adventure.\n",
        "Dark Fantasy: secrets and hard choices.\n",
        "Fairy Tale Fantasy: talking animals, enchanted forests, and happy endings.\n",
        SelectBox("chosen_fantasy_type",
                  ["Classic Fantasy", "Dark Fantasy", "Fairy Tale Fantasy"],
                  state.fantasy_type),
        "\n",
        Button("Continue", "save_fantasy_type"),
        Button("Return Home", "index")
    ])


# route 4: save the world
@route
def save_fantasy_type(state: State, chosen_fantasy_type: str) -> Page:
    state.fantasy_type = chosen_fantasy_type
    return character_options(state)


# ---------------------------------------------------------------------------
# route 5: character options
# I show every class picture using a for loop. The loop builds a list called
# content first, then I add the rest of the page to it.
# ---------------------------------------------------------------------------
@route
def character_options(state: State) -> Page:
    content = [
        Header("Step 2: Choose Your Character"),
        "Here are the classes you can pick from:\n"
    ]

    class_list = ["Mage", "Ranger", "Healer", "Bard",
                  "Knight", "Scholar", "Rogue", "Paladin"]
    for a_class in class_list:
        content.append(Image(class_picture(a_class), width=90))

    content.append("\nCharacter name (leave blank for a random name):")
    content.append(TextBox("chosen_name", state.character_name,
                           placeholder="Example: Aria Stormwind"))
    content.append("\nCharacter gender:")
    content.append(SelectBox("chosen_gender", ["Woman", "Man", "Nonbinary"],
                             state.gender))
    content.append("\nCharacter race:")
    content.append(SelectBox("chosen_race",
                             ["Human", "Elf", "Dwarf", "Halfling", "Orc",
                              "Gnome"],
                             state.race))
    content.append("\nCharacter class:")
    content.append(SelectBox("chosen_class", class_list, state.character_class))
    content.append("\nMain ability:")
    content.append(SelectBox("chosen_ability",
                             ["Nature Magic", "Healing", "Illusion",
                              "Elemental Magic", "Ancient Knowledge",
                              "Light Magic", "Shadow Magic", "Sword Mastery"],
                             state.primary_ability))
    content.append("\n")
    content.append(CheckBox("wants_companion", state.include_companion))
    content.append(" Give my character a companion\n")
    content.append(Button("Save Character Choices", "save_character_options"))
    content.append(Button("Back to Fantasy Type", "fantasy_type"))
    return Page(state, content)


# route 6: save character options
@route
def save_character_options(state: State, chosen_name: str, chosen_gender: str,
                           chosen_race: str, chosen_class: str,
                           chosen_ability: str, wants_companion: bool) -> Page:
    state.character_name = chosen_name.strip()  # blank is handled in build_character
    state.gender = chosen_gender
    state.race = chosen_race
    state.character_class = chosen_class
    state.primary_ability = chosen_ability
    state.include_companion = wants_companion
    return character_looks(state)


# ---------------------------------------------------------------------------
# route 7: looks and personality (new page)
# "Surprise Me" in each dropdown means pick randomly later
# ---------------------------------------------------------------------------
@route
def character_looks(state: State) -> Page:
    return Page(state, [
        Header("Step 3: Looks and Personality"),
        Image(class_picture(state.character_class), width=200),
        "\nHair:",
        SelectBox("chosen_hair",
                  ["Surprise Me", "dark braided hair", "short silver hair",
                   "curly auburn hair", "long black hair", "wavy golden hair",
                   "a bright red mohawk"],
                  state.hair),
        "\nEyes:",
        SelectBox("chosen_eyes",
                  ["Surprise Me", "green eyes", "gray eyes", "brown eyes",
                   "blue eyes", "amber eyes", "violet eyes"],
                  state.eyes),
        "\nClothing:",
        SelectBox("chosen_clothing",
                  ["Surprise Me", "a traveling cloak", "scholar's robes",
                   "a forest-green coat", "a decorated tunic",
                   "simple clothes marked with family colors",
                   "dented plate armor"],
                  state.clothing),
        "\nPersonality:",
        SelectBox("chosen_personality",
                  ["Brave", "Curious", "Cunning", "Kind", "Stubborn", "Funny"],
                  state.personality),
        "\nWeapon or tool:",
        SelectBox("chosen_weapon",
                  ["Surprise Me", "a gnarled wooden staff", "a silver longbow",
                   "a worn leather spellbook", "a trusty sword",
                   "a pair of throwing daggers", "a battered lute"],
                  state.weapon),
        "\n",
        Button("Save Looks", "save_character_looks"),
        Button("Back to Character Options", "character_options")
    ])


# route 8: save looks
@route
def save_character_looks(state: State, chosen_hair: str, chosen_eyes: str,
                         chosen_clothing: str, chosen_personality: str,
                         chosen_weapon: str) -> Page:
    state.hair = chosen_hair
    state.eyes = chosen_eyes
    state.clothing = chosen_clothing
    state.personality = chosen_personality
    state.weapon = chosen_weapon
    return character_background(state)


# ---------------------------------------------------------------------------
# route 9: background
# ---------------------------------------------------------------------------
@route
def character_background(state: State) -> Page:
    return Page(state, [
        Header("Step 4: Build Your Character's Background"),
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
        Button("Back to Looks", "character_looks")
    ])


# route 10: save background
@route
def save_character_background(state: State, chosen_homeland: str,
                              chosen_family_background: str,
                              chosen_social_status: str,
                              wants_rival: bool) -> Page:
    if chosen_homeland.strip() == "":
        state.homeland = "the Uncharted Lands"
    else:
        state.homeland = chosen_homeland.strip()

    state.family_background = chosen_family_background.strip()
    state.social_status = chosen_social_status
    state.has_rival = wants_rival
    return generate_character(state)


# ---------------------------------------------------------------------------
# route 11: summary before generating
# ---------------------------------------------------------------------------
@route
def generate_character(state: State) -> Page:
    if state.character_name == "":
        shown_name = "(random name)"
    else:
        shown_name = state.character_name

    return Page(state, [
        Header("Step 5: Ready to Generate"),
        Image(world_picture(state.fantasy_type), width=200),
        Image(class_picture(state.character_class), width=200),
        "\nName: " + shown_name + "\n",
        "Fantasy world: " + state.fantasy_type + "\n",
        "Gender: " + state.gender + "\n",
        "Race: " + state.race + "\n",
        "Class: " + state.character_class + "\n",
        "Main ability: " + state.primary_ability + "\n",
        "Hair: " + state.hair + "\n",
        "Eyes: " + state.eyes + "\n",
        "Clothing: " + state.clothing + "\n",
        "Personality: " + state.personality + "\n",
        "Weapon or tool: " + state.weapon + "\n",
        "Homeland: " + state.homeland + "\n",
        "Social status: " + state.social_status + "\n",
        "Companion included: " + str(state.include_companion) + "\n",
        "Rival included: " + str(state.has_rival) + "\n",
        Button("Generate My Character", "build_character"),
        Button("Edit Background", "character_background")
    ])


# ---------------------------------------------------------------------------
# route 12: build the character (all the random stuff + the long story)
# ---------------------------------------------------------------------------
@route
def build_character(state: State) -> Page:
    # ----- name -----
    # use the name the user typed. if they left it blank pick a random one
    if state.character_name != "":
        name = state.character_name
    elif state.gender == "Woman":
        name = random.choice(["Elara", "Mira", "Rowan", "Lyra", "Seren"])
    elif state.gender == "Man":
        name = random.choice(["Alden", "Finn", "Cedric", "Orin", "Tarin"])
    else:
        name = random.choice(["Ash", "Sage", "River", "Ari", "Morgan"])

    # ----- appearance -----
    hair = pick_or_random(state.hair,
                          ["dark braided hair", "short silver hair",
                           "curly auburn hair", "long black hair",
                           "wavy golden hair", "a bright red mohawk"])
    eyes = pick_or_random(state.eyes,
                          ["green eyes", "gray eyes", "brown eyes",
                           "blue eyes", "amber eyes", "violet eyes"])
    clothing = pick_or_random(state.clothing,
                              ["a traveling cloak", "scholar's robes",
                               "a forest-green coat", "a decorated tunic",
                               "simple clothes marked with family colors",
                               "dented plate armor"])
    weapon = pick_or_random(state.weapon,
                            ["a gnarled wooden staff", "a silver longbow",
                             "a worn leather spellbook", "a trusty sword",
                             "a pair of throwing daggers", "a battered lute"])

    # the first part of the sentence is the same, only the ending changes
    # setting is a sentence used in the story later
    if state.fantasy_type == "Dark Fantasy":
        appearance = ("Their race is " + state.race + ", and they have " + hair + ", " + eyes +
                      ", and wear " + clothing +
                      ". Their look has a mysterious, weathered quality.")
        setting = "Their homeland is filled with old secrets and forgotten places."
    elif state.fantasy_type == "Fairy Tale Fantasy":
        appearance = ("Their race is " + state.race + ", and they have " + hair + ", " + eyes +
                      ", and wear " + clothing +
                      ". Their look is bright and storybook-charming.")
        setting = "Their homeland is full of whispering forests and cheerful talking animals."
    else:
        appearance = ("Their race is " + state.race + ", and they have " + hair + ", " + eyes +
                      ", and wear " + clothing +
                      ". Their look suggests a curious and determined traveler.")
        setting = "Their homeland is known for its colorful festivals and old legends."

    extra_ability = random.choice(["speaking with animals", "reading ancient maps",
                                   "creating clever illusions",
                                   "understanding forgotten languages",
                                   "finding hidden paths"])

    # ----- companion -----
    companion_kind = "none"
    if state.include_companion:
        companion_kind = random.choice(["owl", "fox", "dragon", "dog"])
        if companion_kind == "owl":
            companion = "a small owl named Pebble"
        elif companion_kind == "fox":
            companion = "a clever fox named Bramble"
        elif companion_kind == "dragon":
            companion = "a tiny dragon named Cinder"
        else:
            companion = "a loyal dog named Fern"
    else:
        companion = "No companion was selected."

    # ----- rival -----
    if state.has_rival:
        rival = random.choice(["a former friend who became a competitor",
                               "a mysterious traveler with the same goal",
                               "a noble who doubts the character's abilities",
                               "a rival scholar searching for the same secret"])
    else:
        rival = "No rival was selected."

    if state.family_background == "":
        family_story = "Their early life remains a mystery."
    else:
        family_story = state.family_background
        # add a period if the user didn't end their sentence with punctuation
        last_letter = family_story[-1]
        if last_letter != "." and last_letter != "!" and last_letter != "?":
            family_story = family_story + "."

    # ----- the quest, the trial, and the ending depend on the world -----
    if state.fantasy_type == "Dark Fantasy":
        quest = random.choice(["a cursed crown that whispers to anyone who touches it",
                               "a vanished village that appears only under a blood moon",
                               "a sealed tomb that is slowly cracking open"])
        trial = random.choice(["a pack of hollow-eyed wolves that followed them for three nights",
                               "a bargain with a smiling stranger who asked for a terrible price",
                               "a bridge of bones guarded by a silent ghost"])
        ending = random.choice(["The crown was destroyed, but the cost weighed on them for years.",
                                "The tomb was sealed again, though some doors should never be closed with a friend still inside.",
                                "They saved the land, but the land never fully knew what they gave up."])
    elif state.fantasy_type == "Fairy Tale Fantasy":
        quest = random.choice(["a stolen rainbow that the clouds have been missing",
                               "a lost glass slipper that can wake the sleeping forest",
                               "a giant's missing singing harp"])
        trial = random.choice(["a riddle-loving troll who guarded the only bridge",
                               "a maze of hedges that kept changing its shape",
                               "a very grumpy witch who only wanted someone to share tea with"])
        ending = random.choice(["The rainbow returned to the sky, and every village held a feast in their honor.",
                                "The forest woke up, and the animals sang their name until the sun set.",
                                "The harp sang again, and everyone lived happily, or at least very comfortably, ever after."])
    else:
        quest = random.choice(["a lost dragon egg that must be returned to the mountain",
                               "a map to a hidden city of light",
                               "a stolen star-gem that keeps the kingdom's magic alive"])
        trial = random.choice(["a storm that swallowed the mountain pass",
                               "a band of bandits wearing stolen royal banners",
                               "a puzzle door that had not been opened in a thousand years"])
        ending = random.choice(["The gem was returned and the kingdom threw a parade in their name.",
                                "The hidden city opened its gates, and the whole world looked a little brighter.",
                                "The egg hatched on the mountaintop, and the dragon bowed to its rescuer."])

    # ----- the story: one string per paragraph -----
    # I make an empty list and add one paragraph at a time with append
    story = []

    # paragraph 1: origins
    story.append(name + " the " + state.race + " was born in " + state.homeland +
                 ", a land with many stories. " + family_story + " " +
                 status_line(state.social_status) + " " + setting)

    # paragraph 2: training
    story.append(class_training(state.character_class) + " Over the years, " +
                 name + " grew into a skilled " + state.character_class +
                 " who was known for " + state.primary_ability + " and for " +
                 extra_ability + ".")

    # paragraph 3: personality and gear
    story.append(personality_line(state.personality) + " " + name + " never "
                 "goes anywhere without " + weapon + ", which has been "
                 "through more adventures than most people have heard of.")

    # paragraph 4: the call to adventure
    story.append("One evening, a messenger arrived with news about " + quest +
                 ". Everyone else said it was too dangerous. " + name +
                 " packed a bag, said goodbye to " + state.homeland +
                 ", and set out before sunrise.")

    # paragraph 5: companion (only if they picked one)
    if state.include_companion:
        story.append("Not long after leaving, " + name + " met " + companion +
                     ". The two became close friends, and the companion "
                     "turned out to be very good at finding trouble, and "
                     "sometimes good at finding the way out of it.")

    # paragraph 6: rival (only if they picked one)
    if state.has_rival:
        story.append("The journey was made harder by " + rival + ". Every "
                     "time " + name + " found a clue, the rival seemed to "
                     "be one step behind, or one step ahead.")

    # paragraph 7: the trial
    story.append("Deep into the journey, " + name + " faced " + trial +
                 ". It was the hardest moment so far. Using " +
                 state.primary_ability + " and " + weapon + ", " + name +
                 " pushed through and kept going.")

    # paragraph 8: the final challenge (uses the class again)
    if state.character_class == "Mage" or state.character_class == "Scholar":
        story.append("At the final gate, no sword could help, only knowledge. " +
                     name + " calmly spoke the old words and the gate "
                     "slowly opened.")
    elif state.character_class == "Knight" or state.character_class == "Paladin":
        story.append("At the final gate, a guardian stood in the way. " + name +
                     " raised a weapon, took a deep breath, and stood "
                     "firm until the guardian finally stepped aside.")
    else:
        story.append("At the final gate, " + name + " used quick thinking, "
                     "good timing, and a little bit of luck to slip past "
                     "every defense.")

    # paragraph 9: ending
    story.append(ending)

    # paragraph 10: epilogue
    story.append("Epilogue: Years later, people in " + state.homeland +
                 " still tell the tale of " + name + ", the " +
                 state.personality.lower() + " " + state.character_class +
                 ". And the story, as everyone knows, is not quite over yet.")

    # ----- make the Character object -----
    # order here has to match the order of the fields in the dataclass
    # the last value is the ending note, which starts empty
    new_character = Character(name, state.fantasy_type, state.gender, state.race,
                              state.character_class, state.primary_ability,
                              state.personality, weapon, state.homeland,
                              family_story, state.social_status, appearance,
                              companion, companion_kind, rival, story, "")

    state.current_character = new_character
    state.character_history.append(new_character)
    return character_results(state)


# ---------------------------------------------------------------------------
# route 13: results page (with pictures and the full story)
# the for loop at the bottom shows every paragraph in the story list
# ---------------------------------------------------------------------------
@route
def character_results(state: State) -> Page:
    character = state.current_character

    content = [
        Header("Your Character Has Been Created!"),
        Header(character.name),
        Image(class_picture(character.character_class), width=220),
        Image(world_picture(character.fantasy_type), width=220),
        Image("images/companion_" + character.companion_kind + ".png", width=220),
        "\nFantasy type: " + character.fantasy_type + "\n",
        "Gender: " + character.gender + "\n",
        "Race: " + character.race + "\n",
        "Class: " + character.character_class + "\n",
        "Main ability: " + character.primary_ability + "\n",
        "Personality: " + character.personality + "\n",
        "Weapon or tool: " + character.weapon + "\n",
        "Homeland: " + character.homeland + "\n",
        "Social status: " + character.social_status + "\n",
        Header("Appearance"),
        character.appearance + "\n",
        Header("Companion"),
        character.companion + "\n",
        Header("Rival"),
        character.rival + "\n",
        Header(character.name + "'s Story")
    ]

    for paragraph in character.story:
        content.append(paragraph + "\n")

    # show the user's own ending text if they already wrote one
    if character.ending_note != "":
        content.append(Header("Your Ending"))
        content.append(character.ending_note + "\n")

    content.append("Characters created so far: " +
                   str(len(state.character_history)) + "\n")
    content.append(Button("Write My Own Ending", "write_ending"))
    content.append(Button("Continue to Final Options", "final_options"))
    content.append(Button("Create Another Character", "new_character"))
    return Page(state, content)


# ---------------------------------------------------------------------------
# route 14: write your own text at the end of the story
# the TextArea name has to match the parameter in save_ending
# ---------------------------------------------------------------------------
@route
def write_ending(state: State) -> Page:
    return Page(state, [
        Header("Write Your Own Ending"),
        "The story so far ended with: \"" + state.current_character.story[-1] + "\"\n",
        "Add your own final words for " + state.current_character.name + ":",
        TextArea("ending_text", state.current_character.ending_note, rows=6),
        "\n",
        Button("Save Ending", "save_ending"),
        Button("Back to Story", "character_results")
    ])


# route 15: save the ending text onto the character
@route
def save_ending(state: State, ending_text: str) -> Page:
    state.current_character.ending_note = ending_text.strip()
    return character_results(state)


# ---------------------------------------------------------------------------
# route 16: final options
# loops through every Character and shows a picture and a summary
# ---------------------------------------------------------------------------
@route
def final_options(state: State) -> Page:
    content = [
        Header("Final Options"),
        "Thanks for playing, " + state.player_name + "!\n",
        "You have created " + str(len(state.character_history)) + " character(s).\n",
        "Your character collection:\n"
    ]

    for character in state.character_history:
        content.append(Image(class_picture(character.character_class), width=100))
        content.append(character.name + " - " + character.race + " " +
                       character.character_class + " (" +
                       character.fantasy_type + ")\n")
        if character.ending_note != "":
            content.append("Final words: " + character.ending_note + "\n")

    content.append(Button("Create Another Character", "new_character"))
    content.append(Button("Return to Home", "index"))
    return Page(state, content)


# ---------------------------------------------------------------------------
# route 17: reset choices for a new character (history stays)
# ---------------------------------------------------------------------------
@route
def new_character(state: State) -> Page:
    state.character_name = ""
    state.fantasy_type = "Classic Fantasy"
    state.gender = "Woman"
    state.race = "Human"
    state.character_class = "Ranger"
    state.primary_ability = "Nature Magic"
    state.hair = "Surprise Me"
    state.eyes = "Surprise Me"
    state.clothing = "Surprise Me"
    state.personality = "Brave"
    state.weapon = "Surprise Me"
    state.homeland = ""
    state.family_background = ""
    state.social_status = "Commoner"
    state.include_companion = False
    state.has_rival = False
    return fantasy_type(state)


# start the site (this has to be the last thing in the file)
# State(...) values are in the same order as the State dataclass fields
start_server(
    State("", "", "Classic Fantasy", "Woman", "Human", "Ranger", "Nature Magic",
          "Surprise Me", "Surprise Me", "Surprise Me", "Brave", "Surprise Me",
          "", "", "Commoner", False, False,
          Character("Not generated yet", "", "", "", "", "", "", "", "", "", "",
                    "", "", "none", "", [], ""),
          []),
    site_title="Fantasy Character Generator",
    theme="yorha"
)
