"""EP03 — CEAUSESCU ("SMILE FOR THE LEADER")   [script ready; shots.py still to build]
Dictator format (like refs R2/R3): HOOK_KIND 'DICTATORS'. NOTE: lib/hook.py has monster figures
only, so the dictator roster needs caricature builders (suit/uniform toon figures) before rendering.
History used (Romania, 1980s): food exported to pay foreign debt -> rationing and queues; heating and
power cuts; state TV cut to about two hours a day, much of it about the leader; typewriters had to be
registered with the police (1983 decree); the Securitate's informer network. 21 Dec 1989: a staged
rally in Bucharest turns on him live on TV (booing, the broadcast is cut). 22 Dec: he flees by
helicopter from the Central Committee roof. 25 Dec: he and Elena are tried and shot in Targoviste.
Protesters cut the communist emblem out of the flag (the flag with a hole)."""

BRAND = 'DREADLORE'
HOOK_KIND = 'DICTATORS'
TITLE = ('NICOLAE', 'CEAUSESCU')
TAGLINE = 'SMILE FOR THE LEADER'
ROSTER = [('IDI AMIN', 'shadow', False), ('POL POT', 'shadow', False), ('MUSSOLINI', 'shadow', False),
          ('ENVER HOXHA', 'shadow', True), ('PINOCHET', 'shadow', False), ('CEAUSESCU', 'shadow', False),
          ('FRANCO', 'shadow', True), ('MOBUTU', 'shadow', False), ('DUVALIER', 'shadow', True)]
CHOSEN = 'CEAUSESCU'

HOOK = [
    ('ONE OF THESE', None, False, 'hook', 0.0),
    ('DICTATORS HAS', None, False, 'hook', 0.0),
    ('ESCAPED.', None, True, 'hook', 0.12),
    ('NOW YOU', None, False, 'hook', 0.0),
    ('LIVE UNDER', None, False, 'hook', 0.0),
    ('HIM!', None, True, 'hook', 0.0),
]

STORY = [
    ('ROMANIA.', None, False, 'ext_blocks', 0.15),
    ('1989.', 'nineteen eighty-nine.', False, 'ext_blocks', 0.15),
    ('BUCHAREST.', None, False, 'ext_street', 0.1),
    ('DECEMBER.', None, False, 'ext_street', 0.15),
    ('THE RADIATOR', None, False, 'radiator', 0.0),
    ('IS COLD', None, False, 'radiator', 0.0),
    ('AGAIN.', None, False, 'radiator', 0.15),
    ('YOU SLEEP', None, False, 'bed_coat', 0.0),
    ('IN YOUR COAT.', None, False, 'bed_coat', 0.15),
    ('5 A.M.', 'five A.M.', False, 'clock_500', 0.1),
    ('THE BREAD LINE.', None, False, 'queue', 0.1),
    ('THREE HOURS.', None, False, 'queue_wait', 0.1),
    ('ONE LOAF.', None, False, 'loaf', 0.15),
    ('THE MEAT,', None, False, 'meat_crates', 0.0),
    ('THE EGGS,', None, False, 'meat_crates', 0.0),
    ('THE OIL...', None, False, 'meat_crates', 0.1),
    ('ALL SHIPPED ABROAD', None, False, 'train_export', 0.0),
    ('TO PAY HIS DEBTS.', None, False, 'train_export', 0.15),
    ('AT HOME,', None, False, 'tv_on', 0.0),
    ('THE TV PLAYS', None, False, 'tv_on', 0.0),
    ('TWO HOURS A DAY.', None, False, 'tv_on', 0.1),
    ('ALL OF IT', None, False, 'tv_leader', 0.0),
    ('IS HIM.', None, True, 'tv_leader', 0.2),
    ('YOUR FATHER', None, False, 'father_type', 0.0),
    ('OWNS A TYPEWRITER.', None, False, 'father_type', 0.1),
    ('THE POLICE', None, False, 'typewriter_close', 0.0),
    ('HAVE A SAMPLE', None, False, 'typewriter_close', 0.0),
    ('OF EVERY LETTER', None, False, 'typewriter_close', 0.0),
    ('IT MAKES.', None, False, 'typewriter_close', 0.15),
    ('THE RULE:', None, False, 'face_rules', 0.1),
    ('SAY NOTHING.', None, False, 'face_rules', 0.1),
    ('TRUST NO ONE.', None, False, 'face_rules', 0.2),
    ('THE NEIGHBOUR', None, False, 'neighbour_door', 0.0),
    ('ALWAYS SMILES.', None, False, 'neighbour_door', 0.1),
    ('ONE NIGHT,', None, False, 'kitchen_night', 0.0),
    ('YOUR FATHER', None, False, 'kitchen_night', 0.0),
    ('TELLS A JOKE', None, False, 'kitchen_joke', 0.0),
    ('ABOUT HIM.', None, False, 'kitchen_joke', 0.15),
    ('YOU LAUGH.', None, False, 'face_laugh', 0.2),
    ('THE WALL', None, False, 'wall_thin', 0.0),
    ('IS THIN.', None, False, 'wall_thin', 0.25),
    ('THREE DAYS LATER,', None, False, 'stairwell', 0.0),
    ('TWO MEN', None, False, 'stairwell', 0.0),
    ('IN GREY COATS.', None, False, 'stairwell', 0.15),
    ('YOUR FATHER', None, False, 'father_taken', 0.0),
    ('GOES WITH THEM.', None, False, 'father_taken', 0.15),
    ('HE COMES BACK', None, False, 'father_back', 0.0),
    ('A WEEK LATER.', None, False, 'father_back', 0.1),
    ('HE NEVER', None, False, 'father_silent', 0.0),
    ('TELLS A JOKE AGAIN.', None, False, 'father_silent', 0.25),
    ('DECEMBER 21ST.', 'December twenty-first.', False, 'calendar', 0.15),
    ('THE FACTORY', None, False, 'bus_rally', 0.0),
    ('SENDS YOU', None, False, 'bus_rally', 0.0),
    ('TO HIS RALLY.', None, False, 'bus_rally', 0.1),
    ('A HUNDRED THOUSAND', 'a hundred thousand', False, 'crowd_wide', 0.0),
    ('PEOPLE.', None, False, 'crowd_wide', 0.1),
    ('PORTRAITS.', None, False, 'crowd_portraits', 0.05),
    ('FLAGS.', None, False, 'crowd_flags', 0.15),
    ('HE STEPS', None, False, 'balcony', 0.0),
    ('ONTO THE BALCONY.', None, False, 'balcony', 0.15),
    ('HE PROMISES', None, False, 'leader_speech', 0.0),
    ('MORE MONEY.', None, False, 'leader_speech', 0.2),
    ('THEN...', None, False, 'crowd_back', 0.1),
    ('AT THE BACK,', None, False, 'crowd_back', 0.0),
    ('SOMEONE BOOS.', None, True, 'crowd_back', 0.2),
    ('THEN TEN PEOPLE.', None, False, 'crowd_turn', 0.05),
    ('THEN A THOUSAND.', None, False, 'crowd_turn', 0.15),
    ('HE RAISES', None, False, 'leader_hand', 0.0),
    ('HIS HAND.', None, False, 'leader_hand', 0.1),
    ('"HELLO? HELLO?"', 'Hello? Hello?', False, 'leader_confused', 0.2),
    ('THE TV', None, False, 'tv_cut', 0.0),
    ('CUTS TO BLACK.', None, True, 'tv_cut', 0.25),
    ('NEXT DAY,', None, False, 'helicopter', 0.0),
    ('HE FLEES', None, False, 'helicopter', 0.0),
    ('BY HELICOPTER.', None, False, 'helicopter', 0.15),
    ('CHRISTMAS DAY.', None, False, 'tv_trial', 0.1),
    ('A QUICK TRIAL.', None, False, 'tv_trial', 0.1),
    ('A WALL.', None, False, 'wall_yard', 0.1),
    ('IT IS OVER.', None, False, 'face_relief', 0.2),
    ('IN THE STREET,', None, False, 'street_flags', 0.0),
    ('FLAGS', None, False, 'flag_hole', 0.0),
    ('WITH A HOLE', None, False, 'flag_hole', 0.0),
    ('IN THE MIDDLE.', None, False, 'flag_hole', 0.15),
    ('THE LOUDEST ONE', None, False, 'neighbour_wave', 0.0),
    ('WAVING IT...', None, False, 'neighbour_wave', 0.15),
    ('IS YOUR NEIGHBOUR.', None, False, 'neighbour_smile', 0.25),
]

ENDING = [
    ('WHO WROTE', None, True, 'ending', 0.0),
    ('THE REPORT', None, True, 'ending', 0.0),
    ('ON YOUR FATHER?', None, True, 'ending', 0.0),
]
