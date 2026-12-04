# Fantasy Character Generator
# pages go: home -> world -> character -> looks -> background -> summary
# -> story -> write your own ending -> final options

import random  # random.choice picks one thing out of a list
from dataclasses import dataclass
from drafter import *  # Page, Button, TextBox, TextArea, SelectBox, CheckBox...


# one Character = one finished character
# story is a list of strings, one per paragraph, so i can loop over it later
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
    rival: str
    story: list[str]
    ending_note: str  # the text the user types at the very end


# the website's memory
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


# if they picked "Surprise Me" choose randomly, otherwise keep their pick
def pick_or_random(choice: str, options: list[str]) -> str:
    if choice == "Surprise Me":
        return random.choice(options)
    else:
        return choice


# training sentence for each class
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


# sentence for social status
def status_line(social_status: str) -> str:
    if social_status == "Noble Family":
        return "Growing up in a noble house meant tutors, feasts, and a lot of expectations."
    elif social_status == "Merchant Family":
        return "Growing up around caravans and market stalls taught them how to haggle and how to read people."
    elif social_status == "Outcast":
        return "Being an outcast meant they learned early to depend on themselves and no one else."
    else:
        return "Growing up as a commoner meant long days of hard work, but also close friends."


# sentence for personality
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


# home page
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("The Fantasy Character Generator"),
        "\nWelcome to your own fantasy world!\n",
        "Pick some options and we'll mix them with random details to write "
        "your character's story.\n",
        "What should we call you?",
        TextBox("player_name", state.player_name, placeholder="Enter your name"),
        "\n",
        Button("Start Creating", "save_player_name")
    ])


# saves the player's name
@route
def save_player_name(state: State, player_name: str) -> Page:
    if player_name.strip() == "":
        state.player_name = "Adventurer"
    else:
        state.player_name = player_name.strip()
    return fantasy_type(state)


# pick the world
@route
def fantasy_type(state: State) -> Page:
    return Page(state, [
        Header("Step 1: Choose Your Fantasy World"),
        "Welcome, " + state.player_name + "!\n",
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


# saves the world
@route
def save_fantasy_type(state: State, chosen_fantasy_type: str) -> Page:
    state.fantasy_type = chosen_fantasy_type
    return character_options(state)


# character options page
@route
def character_options(state: State) -> Page:
    content = [
        Header("Step 2: Choose Your Character")
    ]

    class_list = ["Mage", "Ranger", "Healer", "Bard",
                  "Knight", "Scholar", "Rogue", "Paladin"]
    content.append("Character name (leave blank for a random name):")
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


# saves the character options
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


# looks and personality page
# "Surprise Me" just means pick randomly later in build_character
@route
def character_looks(state: State) -> Page:
    return Page(state, [
        Header("Step 3: Looks and Personality"),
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


# saves the looks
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


# background page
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


# saves the background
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


# summary page before generating
@route
def generate_character(state: State) -> Page:
    if state.character_name == "":
        shown_name = "(random name)"
    else:
        shown_name = state.character_name

    return Page(state, [
        Header("Step 5: Ready to Generate"),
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


# builds the character, all the random stuff and the story happens here
@route
def build_character(state: State) -> Page:
    # use the name they typed, or pick a random one if it's blank
    if state.character_name != "":
        name = state.character_name
    elif state.gender == "Woman":
        name = random.choice(["Elara", "Mira", "Rowan", "Lyra", "Seren"])
    elif state.gender == "Man":
        name = random.choice(["Alden", "Finn", "Cedric", "Orin", "Tarin"])
    else:
        name = random.choice(["Ash", "Sage", "River", "Ari", "Morgan"])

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

    # only the ending of each sentence changes between worlds
    # setting gets used in the story later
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

    # quest, trial, and ending change depending on the world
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

    # start with an empty list and append one paragraph at a time
    story = []

    # where they come from
    story.append(name + " the " + state.race + " was born in " + state.homeland +
                 ", a land with many stories. " + family_story + " " +
                 status_line(state.social_status) + " " + setting)

    # training
    story.append(class_training(state.character_class) + " Over the years, " +
                 name + " grew into a skilled " + state.character_class +
                 " who was known for " + state.primary_ability + " and for " +
                 extra_ability + ".")

    # personality and gear
    story.append(personality_line(state.personality) + " " + name + " never "
                 "goes anywhere without " + weapon + ", which has been "
                 "through more adventures than most people have heard of.")

    # the call to adventure
    story.append("One evening, a messenger arrived with news about " + quest +
                 ". Everyone else said it was too dangerous. " + name +
                 " packed a bag, said goodbye to " + state.homeland +
                 ", and set out before sunrise.")

    # companion, only if they picked one
    if state.include_companion:
        story.append("Not long after leaving, " + name + " met " + companion +
                     ". The two became close friends, and the companion "
                     "turned out to be very good at finding trouble, and "
                     "sometimes good at finding the way out of it.")

    # rival, only if they picked one
    if state.has_rival:
        story.append("The journey was made harder by " + rival + ". Every "
                     "time " + name + " found a clue, the rival seemed to "
                     "be one step behind, or one step ahead.")

    # the trial
    story.append("Deep into the journey, " + name + " faced " + trial +
                 ". It was the hardest moment so far. Using " +
                 state.primary_ability + " and " + weapon + ", " + name +
                 " pushed through and kept going.")

    # final challenge, changes with the class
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

    # ending
    story.append(ending)

    # epilogue
    story.append("Epilogue: Years later, people in " + state.homeland +
                 " still tell the tale of " + name + ", the " +
                 state.personality.lower() + " " + state.character_class +
                 ". And the story, as everyone knows, is not quite over yet.")

    # order has to match the Character fields, last one is the ending note
    # which starts out empty
    new_character = Character(name, state.fantasy_type, state.gender, state.race,
                              state.character_class, state.primary_ability,
                              state.personality, weapon, state.homeland,
                              family_story, state.social_status, appearance,
                              companion, rival, story, "")

    state.current_character = new_character
    state.character_history.append(new_character)
    return character_results(state)


# results page
# loops through the story list to show every paragraph
@route
def character_results(state: State) -> Page:
    character = state.current_character

    content = [
        Header("Your Character Has Been Created!"),
        Header(character.name),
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

    # only show this if they wrote an ending already
    if character.ending_note != "":
        content.append(Header("Your Ending"))
        content.append(character.ending_note + "\n")

    content.append("Characters created so far: " +
                   str(len(state.character_history)) + "\n")
    content.append(Button("Write My Own Ending", "write_ending"))
    content.append(Button("Continue to Final Options", "final_options"))
    content.append(Button("Create Another Character", "new_character"))
    return Page(state, content)


# lets the user type their own text at the end of the story
# TextArea name has to match the parameter in save_ending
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


# saves the ending text onto the character
@route
def save_ending(state: State, ending_text: str) -> Page:
    state.current_character.ending_note = ending_text.strip()
    return character_results(state)


# final options page, loops through every character made so far
@route
def final_options(state: State) -> Page:
    content = [
        Header("Final Options"),
        "Thanks for playing, " + state.player_name + "!\n",
        "You have created " + str(len(state.character_history)) + " character(s).\n",
        "Your character collection:\n"
    ]

    for character in state.character_history:
        content.append(character.name + " - " + character.race + " " +
                       character.character_class + " (" +
                       character.fantasy_type + ")\n")
        if character.ending_note != "":
            content.append("Final words: " + character.ending_note + "\n")

    content.append(Button("Create Another Character", "new_character"))
    content.append(Button("Return to Home", "index"))
    return Page(state, content)


# resets the choices for a new character, history stays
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


# has to be the last thing in the file
# State values are in the same order as the dataclass fields
start_server(
    State("", "", "Classic Fantasy", "Woman", "Human", "Ranger", "Nature Magic",
          "Surprise Me", "Surprise Me", "Surprise Me", "Brave", "Surprise Me",
          "", "", "Commoner", False, False,
          Character("Not generated yet", "", "", "", "", "", "", "", "", "", "",
                    "", "", "", [], ""),
          []),
    site_title="Fantasy Character Generator",
    theme="yorha"
)
