
import pygame
import sys
import random
import arabic_reshaper
from bidi.algorithm import get_display

# Initialize Pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
HOME_WIDTH = 1000
HOME_HEIGHT = 600
WORLD_WIDTH = 2000
WORLD_HEIGHT = 1000
HOPE_WIDTH = 1500
HOPE_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("كسر الضباب")

# Colors
GRAY = (100, 100, 100)
DARK_GREEN = (51, 77, 51)  # Forest background
SAND = (77, 77, 51)  # Hope village background
LIGHT_BROWN = (139, 69, 19)  # Home village background
YELLOW = (255, 255, 153)  # Player with pendant
RED = (255, 85, 85)  # NPCs (Omar, Yasser, Layla)
LIGHT_GREEN = (100, 255, 100)  # Obstacles (trees, bushes, houses)
WHITE = (255, 255, 255)
BLUE = (50, 50, 200)  # Well
BROWN = (92, 64, 51)  # Gate

# Load Arabic font
font_path = "./Noto_Sans_Arabic/NotoSansArabic-VariableFont_wdth,wght.ttf"
font = pygame.font.Font(font_path, 24)

# Player
player = {
    "x": 50,
    "y": 200,
    "width": 20,
    "height": 20,
    "speed": 5,
    "has_pendant": True,
    "truth_shards": 0,  # Start with 0 shards
    "pendant_flash": False
}

# Maps
maps = {
    "home": {
        "width": HOME_WIDTH,
        "height": HOME_HEIGHT,
        "background": LIGHT_BROWN,
        "npcs": [
            {
                "name": "عمر",
                "x": 400,
                "y": 300,
                "width": 20,
                "height": 20,
                "dialog": [
                    "نوّار: عمر، هل سمعت عن شائعات الظلال؟",
                    "عمر: نعم، يا نوّار. القرية تعاني من أكاذيبهم!",
                    "نوّار: ماذا أفعل؟",
                    "عمر: خذ القلادة وغادر إلى الغابة عبر البوابة. ابحث عن الحقيقة!"
                ],
                "dialog_index": 0,
                "gives_shard": False
            }
        ],
        "objects": [
            {"type": "gate", "x": 800, "y": 200, "width": 30, "height": 50, "destination": "forest"}
        ],
        "obstacles": [
            {"x": 200, "y": 150, "width": 50, "height": 50},  # House
            {"x": 300, "y": 300, "width": 50, "height": 50}
        ]
    },
    "forest": {
        "width": WORLD_WIDTH,
        "height": WORLD_HEIGHT,
        "background": DARK_GREEN,
        "npcs": [
            {
                "name": "ياسر",
                "x": 600,
                "y": 300,
                "width": 20,
                "height": 20,
                "dialog": [
                    "نوّار: من أنت؟ هل الغابة حقًا ملعونة؟",
                    "ياسر: أنا ياسر، هربت من قرية الأمل. الظلال ينشرون الأكاذيب.",
                    "نوّار: لكن المنشورات تقول إن الخارج خطر!",
                    "ياسر: ابحث عن الضوء في الغابة لتجد شظية الحقيقة، ثم اتجه إلى بوابة قرية الأمل."
                ],
                "dialog_index": 0,
                "gives_shard": False
            }
        ],
        "objects": [
            {"type": "light", "x": 1200, "y": 600, "width": 30, "height": 30, "gives_shard": True},
            {"type": "gate", "x": 1800, "y": 200, "width": 30, "height": 50, "destination": "hope"}
        ],
        "obstacles": [
            {"x": 200, "y": 150, "width": 30, "height": 50},  # Trees
            {"x": 300, "y": 400, "width": 30, "height": 50},
            {"x": 800, "y": 200, "width": 30, "height": 50},
            {"x": 1000, "y": 600, "width": 30, "height": 50},
            {"x": 1500, "y": 300, "width": 30, "height": 50},
            {"x": 500, "y": 500, "width": 200, "height": 30},  # Bush wall
            {"x": 900, "y": 400, "width": 30, "height": 200}
        ]
    },
    "hope": {
        "width": HOPE_WIDTH,
        "height": HOPE_HEIGHT,
        "background": SAND,
        "npcs": [
            {
                "name": "ليلى",
                "x": 400,
                "y": 300,
                "width": 20,
                "height": 20,
                "dialog": [
                    "نوّار: هل أنتِ من هذه القرية؟",
                    "ليلى: أنا ليلى. نحن نحاول مقاومة الظلال سرًا.",
                    "نوّار: لكن الظلال تحمينا، أليس كذلك؟",
                    "ليلى: لا، إنهم يكذبون! ابحث في البئر للحصول على شظية الحقيقة."
                ],
                "dialog_index": 0,
                "gives_shard": False
            },
            {
                "name": "الظل المزيف",
                "x": 700,
                "y": 200,
                "width": 20,
                "height": 20,
                "dialog": [
                    "نوّار: من أنت؟",
                    "الظل المزيف: أنا صديق، الظلال تحميكم. ارجع إلى قريتك!",
                    "نوّار: لكن القلادة لا تتوهج... أنت تكذب!",
                    {"text": "اتهم الظل بالكذب", "action": lambda: set_shadow_dialog()},
                    {"text": "صدّقه", "action": lambda: set_shadow_mislead()}
                ],
                "dialog_index": 0,
                "gives_shard": False
            }
        ],
        "objects": [
            {"type": "well", "x": 600, "y": 400, "width": 30, "height": 30, "gives_shard": True}
        ],
        "obstacles": [
            {"x": 300, "y": 200, "width": 50, "height": 50},  # Ruined house
            {"x": 500, "y": 300, "width": 50, "height": 50}
        ]
    }
}

# Game state
current_map = "home"  # Start in Home Village
truth_shards = player["truth_shards"]
fog_alpha = 120 - (truth_shards * 40)  # Reduced fog for better visibility
dialog_active = False
dialog_text = ""
dialog_options = []
shadow_timer = 0
shadow_message = ""
guide_message = "استكشف قريتك، تحدث إلى عمر، ثم اتجه إلى البوابة لدخول الغابة."
guide_timer = pygame.time.get_ticks()

# Functions
def render_arabic_text(text):
    reshaped_text = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped_text)
    return font.render(bidi_text, True, WHITE)

def set_shadow_dialog():
    global dialog_active, dialog_text, dialog_options
    dialog_text = "نوّار: أنت كاذب! القلادة تكشف الحقيقة!"
    dialog_options = [("التالي", lambda: end_dialog())]
    dialog_active = True

def set_shadow_mislead():
    global dialog_active, dialog_text, dialog_options
    dialog_text = "نوّار: ربما أنت محق... لكن شيء ما غريب."
    dialog_options = [("التالي", lambda: end_dialog())]
    dialog_active = True

def end_dialog():
    global dialog_active
    dialog_active = False

def handle_dialog(npc):
    global dialog_active, dialog_text, dialog_options
    npc["dialog_index"] += 1
    if npc["dialog_index"] < len(npc["dialog"]):
        dialog_item = npc["dialog"][npc["dialog_index"]]
        if isinstance(dialog_item, dict):
            dialog_text = dialog_item["text"]
            dialog_options = [(dialog_item["text"], dialog_item["action"])]
        else:
            dialog_text = dialog_item
            dialog_options = [("التالي", lambda n=npc: handle_dialog(n))]
        dialog_active = True
    else:
        npc["dialog_index"] = 0
        dialog_active = False

def handle_light(obj):
    global dialog_active, dialog_text, dialog_options, truth_shards, fog_alpha
    if obj["gives_shard"]:
        dialog_text = "منشورات الظلال: أي من هذه الحقيقة؟"
        dialog_options = [
            ("الغابة ملعونة", lambda: wrong_answer()),
            ("الحقيقة في الضوء", lambda: correct_answer(obj)),
            ("ابقَ في قريتك", lambda: wrong_answer())
        ]
        dialog_active = True
    else:
        dialog_text = "لقد جمعت الشظية من هذا الضوء بالفعل!"
        dialog_options = [("التالي", lambda: end_dialog())]
        dialog_active = True

def handle_well(obj):
    global dialog_active, dialog_text, dialog_options, truth_shards, fog_alpha
    if obj["gives_shard"]:
        dialog_text = "ليلى: اختر الحقيقة بعناية!\nمنشورات الظلال: أي من هذه صحيح؟"
        dialog_options = [
            ("الظلال تحميكم", lambda: wrong_answer()),
            ("قرية الأمل حرة", lambda: correct_answer(obj)),
            ("لا أحد يقاوم", lambda: wrong_answer())
        ]
        dialog_active = True
    else:
        dialog_text = "لقد جمعت الشظية من هذا البئر بالفعل!"
        dialog_options = [("التالي", lambda: end_dialog())]
        dialog_active = True

def correct_answer(obj):
    global dialog_active, truth_shards, fog_alpha
    if obj["gives_shard"]:
        truth_shards += 1
        obj["gives_shard"] = False
        fog_alpha = max(30, fog_alpha - 40)
        dialog_text = "نوّار: لقد حصلت على شظية الحقيقة!"
        dialog_options = [("التالي", lambda: end_dialog())]
        dialog_active = True
    else:
        dialog_active = False

def wrong_answer():
    global dialog_active, shadow_message
    shadow_message = "همسات الظل: أنت مخطئ! حاول مجددًا."
    dialog_active = False

def handle_gate(obj):
    global dialog_active, dialog_text, dialog_options
    if obj.get("requires_shard", False) and truth_shards < 1:
        dialog_text = f"نوّار: أحتاج إلى شظية الحقيقة من {'البئر في قرية الأمل' if current_map == 'forest' else 'الضوء في الغابة' if current_map == 'hope' else 'قريتي'} أولاً!"
        dialog_options = [("التالي", lambda: end_dialog())]
        dialog_active = True
    else:
        dialog_text = "همسات الظل: لا تعبر! الخارج موت!\nنوّار: القلادة تتوهج..."
        dialog_options = [
            ("أعبر البوابة", lambda: transition_map(obj["destination"])),
            ("أعود", lambda: end_dialog())
        ]
        dialog_active = True

def transition_map(destination):
    global dialog_active, current_map, player
    dialog_active = False
    transition_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    transition_surface.fill((0, 0, 0))
    if destination == "forest":
        text = render_arabic_text("غادر نوّار قريته، متجهًا إلى الغابة بحثًا عن الحقيقة...")
    elif destination == "hope":
        text = render_arabic_text("اقترب نوّار من قرية الأمل، والقلادة توهجت بنور أقوى...")
    else:
        text = render_arabic_text("عاد نوّار إلى قريته، لكنه مصمم على كشف الحقيقة...")
    transition_surface.blit(text, (100, 200))
    screen.blit(transition_surface, (0, 0))
    pygame.display.flip()
    pygame.time.wait(3000)
    current_map = destination
    player["x"] = 50
    player["y"] = 200

# Game loop
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and dialog_active:
            mouse_pos = pygame.mouse.get_pos()
            for i, (option_text, action) in enumerate(dialog_options):
                if 100 + i * 120 <= mouse_pos[0] <= 200 + i * 120 and 340 <= mouse_pos[1] <= 370:
                    action()
                    break

    # Player movement
    keys = pygame.key.get_pressed()
    new_x, new_y = player["x"], player["y"]
    if keys[pygame.K_UP] and player["y"] > 0:
        new_y -= player["speed"]
    if keys[pygame.K_DOWN] and player["y"] < maps[current_map]["height"] - player["height"]:
        new_y += player["speed"]
    if keys[pygame.K_LEFT] and player["x"] > 0:
        new_x -= player["speed"]
    if keys[pygame.K_RIGHT] and player["x"] < maps[current_map]["width"] - player["width"]:
        new_x += player["speed"]

    # Collision check with obstacles
    player_rect = pygame.Rect(new_x, new_y, player["width"], player["height"])
    collision = False
    for obstacle in maps[current_map]["obstacles"]:
        if player_rect.colliderect(pygame.Rect(obstacle["x"], obstacle["y"], obstacle["width"], obstacle["height"])):
            collision = True
            break
    if not collision:
        player["x"], player["y"] = new_x, new_y

    # Update camera
    camera_x = max(0, min(player["x"] - SCREEN_WIDTH // 2, maps[current_map]["width"] - SCREEN_WIDTH))
    camera_y = max(0, min(player["y"] - SCREEN_HEIGHT // 2, maps[current_map]["height"] - SCREEN_HEIGHT))

    # Pendant flash effect
    player["pendant_flash"] = not player["pendant_flash"] if pygame.time.get_ticks() % 500 < 250 else player["pendant_flash"]

    # Shadow whispers
    if random.random() < 0.01 and not dialog_active:
        if current_map == "home":
            shadow_message = "همسات الظل: ابقَ في قريتك، لا تغادر!"
        elif current_map == "forest":
            shadow_message = "همسات الظل: ارجع! الغابة ملعونة!"
        else:  # hope
            shadow_message = "همسات الظل: لا أمل هنا!"
        shadow_timer = pygame.time.get_ticks()

    # Draw
    screen.fill(maps[current_map]["background"])
    # Draw obstacles
    for obstacle in maps[current_map]["obstacles"]:
        if (obstacle["x"] + obstacle["width"] > camera_x and obstacle["x"] < camera_x + SCREEN_WIDTH and
            obstacle["y"] + obstacle["height"] > camera_y and obstacle["y"] < camera_y + SCREEN_HEIGHT):
            pygame.draw.rect(screen, LIGHT_GREEN, (obstacle["x"] - camera_x, obstacle["y"] - camera_y, obstacle["width"], obstacle["height"]))
    # Draw objects
    for obj in maps[current_map]["objects"]:
        if (obj["x"] + obj["width"] > camera_x and obj["x"] < camera_x + SCREEN_WIDTH and
            obj["y"] + obj["height"] > camera_y and obj["y"] < camera_y + SCREEN_HEIGHT):
            color = YELLOW if obj["type"] == "light" else BROWN if obj["type"] == "gate" else BLUE
            pygame.draw.rect(screen, color, (obj["x"] - camera_x, obj["y"] - camera_y, obj["width"], obj["height"]))
            text = render_arabic_text("الضوء" if obj["type"] == "light" else "البوابة" if obj["type"] == "gate" else "البئر")
            screen.blit(text, (obj["x"] - camera_x, obj["y"] - camera_y - 20))
    # Draw NPCs
    for npc in maps[current_map]["npcs"]:
        if (npc["x"] + npc["width"] > camera_x and npc["x"] < camera_x + SCREEN_WIDTH and
            npc["y"] + npc["height"] > camera_y and npc["y"] < camera_y + SCREEN_HEIGHT):
            pygame.draw.rect(screen, RED, (npc["x"] - camera_x, npc["y"] - camera_y, npc["width"], npc["height"]))
            text = render_arabic_text(npc["name"])
            screen.blit(text, (npc["x"] - camera_x, npc["y"] - camera_y - 20))
    # Draw player
    color = YELLOW if player["has_pendant"] and player["pendant_flash"] else GRAY
    pygame.draw.rect(screen, color, (player["x"] - camera_x, player["y"] - camera_y, player["width"], player["height"]))
    # Draw fog
    fog_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    fog_surface.fill((0, 0, 0, fog_alpha))
    screen.blit(fog_surface, (0, 0))
    # Draw HUD
    text = render_arabic_text(f"شظايا الحقيقة: {truth_shards}")
    screen.blit(text, (10, 10))
    # Draw shadow message
    if shadow_timer > 0 and pygame.time.get_ticks() - shadow_timer < 3000:
        text = render_arabic_text(shadow_message)
        screen.blit(text, (SCREEN_WIDTH // 2 - 100, 50))
    # Draw guide message (for first 10 seconds)
    if pygame.time.get_ticks() - guide_timer < 10000:
        text = render_arabic_text(guide_message)
        screen.blit(text, (SCREEN_WIDTH // 2 - 200, 100))
    # Draw dialog
    if dialog_active:
        dialog_surface = pygame.Surface((600, 120), pygame.SRCALPHA)
        dialog_surface.fill((0, 0, 0, 200))
        screen.blit(dialog_surface, (100, 280))
        if isinstance(dialog_text, str):  # Ensure dialog_text is a string
            text_lines = dialog_text.split("\n")
            for i, line in enumerate(text_lines):
                text = render_arabic_text(line)
                screen.blit(text, (110, 290 + i * 30))
        for i, (option_text, _) in enumerate(dialog_options):
            option_surface = pygame.Surface((100, 30), pygame.SRCALPHA)
            option_surface.fill((0, 100, 0, 200))
            screen.blit(option_surface, (100 + i * 120, 340))
            text = render_arabic_text(option_text)
            screen.blit(text, (110 + i * 120, 346))

    # Check interactions
    if not dialog_active:
        player_rect = pygame.Rect(player["x"], player["y"], player["width"], player["height"])
        for npc in maps[current_map]["npcs"]:
            if player_rect.colliderect(pygame.Rect(npc["x"], npc["y"], npc["width"], npc["height"])):
                dialog_active = True
                dialog_text = npc["dialog"][npc["dialog_index"]]
                dialog_options = [("التالي", lambda n=npc: handle_dialog(n))]
                break
        for obj in maps[current_map]["objects"]:
            if player_rect.colliderect(pygame.Rect(obj["x"], obj["y"], obj["width"], obj["height"])):
                if obj["type"] == "light" and player["has_pendant"]:
                    handle_light(obj)
                elif obj["type"] == "gate" and player["has_pendant"]:
                    handle_gate(obj)
                elif obj["type"] == "well" and player["has_pendant"]:
                    handle_well(obj)
                break

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
