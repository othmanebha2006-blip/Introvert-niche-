"""EP01 — THE MIDNIGHT MAN ("KEEP THE CANDLE LIT")
Original script in the reference format. One tuple = one caption chunk = one TTS take.
(text_on_screen, spoken_text or None, red?, shot_id, pause_after_s)
spoken_text lets the voice say "eleven fifty-eight P M" while the caption shows "11:58 P.M."
Consecutive captions with the same shot_id stay on one shot."""

BRAND = 'DREADLORE'          # your channel brand, shown in the lab sign (change freely)
HOOK_KIND = 'MONSTERS'       # or 'DICTATORS'
TITLE = ('THE MIDNIGHT', 'MAN')      # line 1 white, line 2 red
TAGLINE = 'KEEP THE CANDLE LIT'
# hook roster, left -> right. kind = monster builder in lib/hook.py, True = escaped (broken tube + red-eyed shadow)
ROSTER = [('WENDIGO', 'wendigo', False), ('BANSHEE', 'banshee', False), ('KRAMPUS', 'krampus', False),
          ('JERSEY DEVIL', 'shadow', True), ('LA LLORONA', 'llorona', False), ('BABA YAGA', 'babayaga', False),
          ('MOTHMAN', 'mothman', False), ('SKINWALKER', 'shadow', True), ('KUCHISAKE', 'kuchisake', False),
          ('NUCKELAVEE', 'shadow', True), ('BLACK SHUCK', 'shuck', False), ('THE MIDNIGHT MAN', 'midnight', False),
          ('EL CUCO', 'shadow', True), ('BLACK ANNIS', 'babayaga', False)]
CHOSEN = 'THE MIDNIGHT MAN'

HOOK = [
    ('ONE OF THESE', None, False, 'hook', 0.0),
    ('MONSTERS HAS', None, False, 'hook', 0.0),
    ('ESCAPED.', None, True, 'hook', 0.12),
    ("LET'S SEE", None, False, 'hook', 0.0),
    ('WHO VISITS YOU', None, False, 'hook', 0.0),
    ('TONIGHT!', None, True, 'hook', 0.0),
]

STORY = [
    ('OHIO.', None, False, 'ext_house', 0.15),
    ('11:58 P.M.', 'eleven fifty-eight P.M.', False, 'clock_1158', 0.15),
    ('EVERYONE ELSE', None, False, 'sister_sleep', 0.0),
    ('IS ASLEEP.', None, False, 'sister_sleep', 0.15),
    ('YOU WRITE YOUR NAME', None, False, 'write_name', 0.0),
    ('ON A SLIP OF PAPER.', None, False, 'write_name', 0.1),
    ('ONE DROP OF BLOOD.', None, False, 'blood_drop', 0.15),
    ('YOU PLACE IT', None, False, 'paper_door', 0.0),
    ('BY THE FRONT DOOR.', None, False, 'paper_door', 0.1),
    ('ONE CANDLE.', None, False, 'candle_floor', 0.15),
    ('THE CLOCK STRIKES', None, False, 'clock_1200', 0.0),
    ('MIDNIGHT.', None, False, 'clock_1200', 0.15),
    ('YOU KNOCK', None, False, 'knock', 0.0),
    ('TWENTY-TWO TIMES.', None, False, 'knock', 0.1),
    ('OPEN THE DOOR...', None, False, 'door_open', 0.0),
    ('BLOW OUT THE CANDLE...', None, False, 'blow_out', 0.0),
    ('...AND LIGHT IT AGAIN.', None, False, 'relight', 0.15),
    ('NOW', None, False, 'doorway_dark', 0.0),
    ("HE'S INSIDE.", None, True, 'doorway_dark', 0.15),
    ('THE RULES', None, False, 'face_rules', 0.0),
    ('ARE SIMPLE:', None, False, 'face_rules', 0.05),
    ('KEEP THE FLAME ALIVE', None, True, 'candle_close', 0.0),
    ('UNTIL 3:33.', 'until three thirty-three.', True, 'candle_close', 0.15),
    ('YOU WALK', None, False, 'hall_walk', 0.0),
    ('THE HALLWAY.', None, False, 'hall_walk', 0.1),
    ('YOUR BREATH', None, False, 'breath', 0.0),
    ('TURNS WHITE.', None, False, 'breath', 0.15),
    ('1:14 A.M.', 'one fourteen A.M.', False, 'clock_114', 0.15),
    ('A WHISPER...', None, False, 'whisper', 0.0),
    ('RIGHT BEHIND YOUR EAR.', None, False, 'whisper', 0.1),
    ("YOU DON'T", None, False, 'dont_turn', 0.0),
    ('TURN AROUND.', None, False, 'dont_turn', 0.1),
    ('THE CANDLE', None, False, 'flicker', 0.0),
    ('FLICKERS...', None, False, 'flicker', 0.0),
    ('...AND DIES.', None, False, 'dies', 0.2),
    ('TEN SECONDS.', None, True, 'dark_face', 0.1),
    ('YOUR HANDS', None, False, 'hands_match', 0.0),
    ('SHAKE.', None, False, 'hands_match', 0.05),
    ('THE MATCH', None, False, 'match_fail', 0.0),
    ("WON'T CATCH.", None, False, 'match_fail', 0.1),
    ('SEVEN.', None, False, 'dark_face', 0.0),
    ('SIX.', None, False, 'dark_face', 0.1),
    ('IT CATCHES.', None, False, 'match_lit', 0.15),
    ('AT THE END', None, False, 'hall_mm', 0.0),
    ('OF THE HALL...', None, False, 'hall_mm', 0.1),
    ('A TALL MAN IN A HAT.', None, False, 'mm_full', 0.1),
    ('NO FACE.', None, True, 'mm_face', 0.2),
    ("HE DOESN'T MOVE.", None, False, 'hall_mm', 0.1),
    ('NEITHER', None, False, 'face_scared', 0.0),
    ('DO YOU.', None, False, 'face_scared', 0.15),
    ('YOU POUR THE SALT.', None, False, 'salt_pour', 0.1),
    ('A PERFECT CIRCLE.', None, False, 'salt_top', 0.1),
    ('YOU SIT INSIDE.', None, False, 'salt_sit', 0.15),
    ('HE WALKS', None, False, 'mm_circle_low', 0.0),
    ('AROUND IT.', None, False, 'mm_circle_low', 0.05),
    ('AND AROUND IT.', None, False, 'mm_circle_top', 0.1),
    ('ALL NIGHT.', None, False, 'face_tired', 0.15),
    ('3:33.', 'three thirty-three.', False, 'clock_333', 0.15),
    ("HE'S GONE.", None, False, 'hall_empty', 0.15),
    ('THE SUN', None, False, 'morning', 0.0),
    ('COMES UP.', None, False, 'morning', 0.1),
    ('YOU MADE IT.', None, False, 'face_relief', 0.15),
    ('THE PAPER', None, False, 'door_morning', 0.0),
    ('IS BACK.', None, False, 'door_morning', 0.1),
    ('YOUR NAME', None, False, 'paper_cross', 0.0),
    ('IS CROSSED OUT.', None, False, 'paper_cross', 0.1),
    ('BELOW IT,', None, False, 'paper_new', 0.0),
    ('A NEW NAME...', None, False, 'paper_new', 0.25),
]

# after a white flash, red, slower and heavier
ENDING = [
    ("YOUR SISTER'S.", None, True, 'ending', 0.0),
]
