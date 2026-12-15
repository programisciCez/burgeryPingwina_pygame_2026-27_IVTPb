import pygame
import random
import sys
import asyncio

pygame.init()



WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Penguin's burgers")
pygame.mixer.init()
clock = pygame.time.Clock()

ASSET_PATH = "tex/"
SOUND_PATH = "sound/"

def load_image(name, size):
    image = pygame.image.load(ASSET_PATH + name).convert_alpha()

    return pygame.transform.smoothscale(image, size)


TEXTURES = {
    "lettuce": load_image("Lettuce.png", (100, 40)),
    "ketchup": load_image("ketchup.png", (100, 40)),
    "cheese": load_image("cheese.png", (100, 40)),
    "steak": load_image("steak.png", (100, 40)),
    "mustard": load_image("mustard.png", (100, 40)),
    "bacon": load_image("bacon.png", (100, 40)),
    "bottom_bun": load_image("bun_bottom.png", (120, 45)),
    "top_bun": load_image("bun_top.png", (120, 45)),
    "penguin": load_image("penguin.png", (620, 656)),
    "sad_penguin": load_image("sadPenguin.png", (620, 656)),
    "recipeBG": load_image("recipeBG.png", (600, 400)),
    "bg": load_image("bg.png", (WIDTH, HEIGHT)),
    "bin": load_image("bin.png", (128, 128)),
}


FONT = pygame.font.SysFont("arial", 25, bold=True)
SMALL = pygame.font.SysFont("arial", 18, bold=True)
BIG = pygame.font.SysFont("arial", 54, bold=True)

WHITE = (245, 245, 240)

RED = (220, 75, 65)

WIN = (80, 175, 95)

YELLOW = (245, 195, 55)

INGREDIENT_NAMES = [
    "lettuce",
    "ketchup",
    "cheese",
    "steak",
    "mustard",
    "bacon",
    "top_bun"
]

PLAYER_W = 180
PLAYER_H = 24
PLAYER_Y = HEIGHT - 125
player_x = WIDTH // 2

items = []
spawn_timer = 0
spawn_interval = 500
score = 100
target_money = 500
burger_number = 1
recipe = []
collected = []
message = ""
message_timer = 0
game_state = "playing"
last_result = ""

def loadSound(name):
    return pygame.mixer.Sound(SOUND_PATH+name)

ingredient_sound = loadSound("Boing.ogg")
win_sound = loadSound("Tada.ogg")
trash_sound = loadSound("Wobble.ogg")
lose_sound = loadSound("Bonk.ogg")
finish_sound = loadSound("success.wav")
fail_sound = loadSound("fail.wav")

pygame.mixer.music.load(SOUND_PATH+"bgMusic.mp3") 
pygame.mixer.music.play(-1,0.0)

def drawPenguin():
    image = TEXTURES["penguin"]
    scale = 0.25
    width = int(image.get_width() * scale)
    height = int(image.get_height()*1.1 * scale)

    image = pygame.transform.smoothscale(image, (width, height))
    
    x = player_x-100
    y = HEIGHT-120
    image = pygame.transform.rotate(image, (max(PLAYER_W//2, min(WIDTH-PLAYER_W//2, mouse_x)) - player_x)/15)
    rect = image.get_rect(center=(int(x), int(y)))
    screen.blit(image, rect)


def newRecipe():
    global recipe, collected, items, spawn_timer
    size = random.randint(2, 5)
    recipe=[]
    for i in range(size):
        recipe.append(random.choice(INGREDIENT_NAMES))
        while(recipe[i] == "top_bun"):
            recipe[i] = random.choice(INGREDIENT_NAMES)
    collected = []
    items = []
    spawn_timer = 0

def drawText(text, font, color, x, y, center=False):
    image = font.render(text, True, color)

    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)

def drawIngredient(surface, name, x, y, rot, scale=1.0):
    image = TEXTURES[name]

    if scale != 1.0:
        width = int(image.get_width() * scale)
        height = int(image.get_height() * scale)

        image = pygame.transform.smoothscale(

            image, (width, height)
        )
    image = pygame.transform.rotate(image, rot)
    rect = image.get_rect(center=(int(x), int(y)))
    surface.blit(image, rect)

def drawBun(x, y, top=False, scale=1.0):
    image = TEXTURES["top_bun" if top else "bottom_bun"]

    if scale != 1.0:
        width = int(image.get_width() * scale)
        height = int(image.get_height() * scale)

        image = pygame.transform.smoothscale(
            image, (width, height)
        )

    rect = image.get_rect(center=(int(x), int(y)))
    screen.blit(image, rect)

def spawnItem():

    name =  random.choice(INGREDIENT_NAMES)

    min_distance = 180
    x = random.randint(70, WIDTH - 70)

    for _ in range(15):
        candidate = random.randint(70, WIDTH - 70)

        if all(abs(candidate - item["x"]) > min_distance for item in items):
            x = candidate
            break

    items.append({
        "name": name,
        "x": random.randint(90, WIDTH-90),
        "y": -35,
        "rotMulti": random.choice([-1, 1]),
        "rot": 0,
        "speed": random.uniform(4, 5) + min(burger_number * 0.12, 1.5)
    })

burger_history = []

def finishBurger(reset=False):

    global score, message, message_timer, burger_number, game_state, last_result

    correct = collected == recipe and not reset

    if correct:
        reward = 50 + len(recipe) * 20
        score += reward

        last_result = f"POPRAWNY BURGER!!!!1111 +${reward}"
        message = last_result
        finish_sound.play()
    else:
        penalty = 45
        score -= penalty

        last_result = f"ZLY BURGER!!111 -${penalty}"
        message = last_result
        fail_sound.play()
    
    message_timer = 2200
    burger_number += 1
    if not reset:
        burger_history.append(collected)


    if score >= target_money:
        game_state = "won"
        win_sound.play()
    elif score < 0:
        game_state = "lost"
        lose_sound.play()
    else:
        newRecipe()

def drawRecipe():
    panel = pygame.Rect(WIDTH-200, -20, 200, 245)
    #pygame.draw.rect(screen, (155, 179, 224, 0), panel)

    recipeBG = TEXTURES["recipeBG"]
    scale = 1
    if scale != 1.0:
        width = int(recipeBG.get_width() * scale)
        height = int(recipeBG.get_height() * scale)

        recipeBG = pygame.transform.smoothscale(

            recipeBG, (width, height)
        )
    x = WIDTH+30
    y = 18
    rect = recipeBG.get_rect(center=(int(x), int(y)))
    screen.blit(recipeBG, rect)
    

    center_x = panel.centerx
    base_y = panel.bottom - 60



    drawBun(center_x, base_y, False, 0.95)
    for i, name in enumerate(recipe):
        y = base_y - 19 - i * 19
        drawIngredient(screen, name, center_x, y, 0.95)
    top_y = base_y - 19 - len(recipe) * 19
    drawBun(center_x, top_y, True, 0.95)

def drawBurgerEND(x, y, ig):
    base_y = y
    drawBun(x, base_y, False, 1.0)

    y2 = y
    for i, name in enumerate(ig):
        y2 = base_y - 15 - i*14
        drawIngredient(screen, name, x, y2, 1.25)

    drawBun(x, y2-20, True, 1.0)

def drawBurger():
    base_y = PLAYER_Y - 30
    drawPenguin()
    drawBun(int(player_x), base_y, False, 1.0)

    for i, name in enumerate(collected):
        y = base_y - 20 - i*14
        drawIngredient(screen, name, int(player_x), y, 1.25)
        
    pygame.draw.rect(screen, (221, 221, 221), (player_x-PLAYER_W//2, PLAYER_Y+7, PLAYER_W, 8), border_radius=3)
    pygame.draw.rect(screen, WHITE, (player_x-PLAYER_W//2, PLAYER_Y+7, PLAYER_W, 8), border_radius=3)


def drawEverything():
    bg = TEXTURES["bg"]

    rectBG = bg.get_rect(center=(WIDTH/2, HEIGHT/2))
    screen.blit(bg, rectBG)

    bin = TEXTURES["bin"]
    
    rectBin = bin.get_rect(center=(72, HEIGHT-72))
    screen.blit(bin, rectBin)

    re = pygame.Rect(0, 0, 177, 185)
    pygame.draw.rect(screen, (177, 189, 255, 0), re, border_bottom_right_radius=500)

    drawText(f"${score}", BIG, YELLOW, 24, 18)
    drawText(f"CEL: ${target_money}", SMALL, WHITE, 28, 78)
    drawText(f"Burger #{burger_number}", SMALL, WHITE, 28, 108)
    drawRecipe()


    for item in items:
        if item["name"] == "top_bun":
            drawBun(int(item["x"]), int(item["y"]), True, 0.85)
        else:
            drawIngredient(screen, item["name"], int(item["x"]), int(item["y"]), int(item["rot"]), 1.35)

    drawBurger()
    if message_timer > 0:
        drawText(message, SMALL, WHITE, WIDTH//2, 30, True)
    


def drawEndScreen():
    screen.fill((66, 66, 125))
    title = "Teraz pingwinek jest szczesliwy" if game_state == "won" else "Pingwinek jest w glebokim smutku..."

    if game_state == "won":
        image = TEXTURES["penguin"]
    else:
        image = TEXTURES["sad_penguin"]
    scale = 2
    width = int(image.get_width() * scale)
    height = int(image.get_height() * scale)
    
    image = pygame.transform.smoothscale(image, (width, height))
    rect = image.get_rect(center=(WIDTH/2+50, HEIGHT-75))
    screen.blit(image, rect)

    x_burger = 100
    burger_bg = pygame.Rect(0, HEIGHT - 200, WIDTH, 150)
    pygame.draw.rect(screen, (144, 144, 225), burger_bg)
    for i in range(len(burger_history)):
        finished_burger = burger_history[i]
        drawBurgerEND(x_burger, HEIGHT - 100, finished_burger)
        drawText(f"Burger #{i+1}", SMALL, WHITE, x_burger, HEIGHT-75, True)
        x_burger+=120

    color = WIN if game_state == "won" else RED
    drawText(title, BIG, WHITE, WIDTH//2, HEIGHT//2-79, True)
    drawText(title, BIG, color, WIDTH//2, HEIGHT//2-80, True)
    
    drawText(f"${score}", FONT, WHITE, WIDTH//2, HEIGHT//2, True)
    drawText("Nacisnij R by zagrac ponownie", SMALL, WHITE, WIDTH//2, HEIGHT//2+65, True)

    drawText("Autorzy: Piotr L, Iga L", SMALL, (200,200,222), WIDTH/2, HEIGHT-25, True)
    
    

newRecipe()

async def main():
    running = True
    global game_state, player_x, player_y, spawn_timer, spawn_interval, message_timer, mouse_x, items, burger_number, burger_history, score
    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r :
                    if game_state in ("won", "lost"):
                        score = 100
                        burger_number = 1
                        game_state = "playing"
                        burger_history = []
                        newRecipe()
                    else:
                        finishBurger(True)
                        trash_sound.play()

        if game_state == "playing":
            mouse_x = pygame.mouse.get_pos()[0]
            player_x += (max(PLAYER_W//2, min(WIDTH-PLAYER_W//2, mouse_x)) - player_x)/10

            spawn_timer += dt
            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                spawn_interval = random.uniform(300, 650)
                spawnItem()

            for item in items[:]:
                item["y"] += item["speed"]
                item["speed"] += 0.2
                item["rot"] += (item["speed"]/3)*item["rotMulti"]+1
                caught = (
                    PLAYER_Y-35-(15*(len(collected)+1)) <= item["y"] <= PLAYER_Y+18
                    and abs(item["x"] - player_x) < PLAYER_W//2 + 20
                )   
                if caught:
                    if item["name"] == "top_bun":
                        finishBurger()
                        break
                    else:
                        ingredient_sound.play()
                        collected.append(item["name"])
                        items.remove(item)
                elif item["y"] > HEIGHT + 40:
                    items.remove(item)

            if message_timer > 0:
                message_timer -= dt

            drawEverything()
        else:
            drawEndScreen()


        pygame.display.flip()
        await asyncio.sleep(0) 

asyncio.run(main())

pygame.quit()
sys.exit()
