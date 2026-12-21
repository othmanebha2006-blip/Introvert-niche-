"""EP04 — POL POT ("YEAR ZERO")   dictator format, built on the user's own finished soundtrack.
VOICE_TRACK: captions are timed from work/ep04_pol_pot/words.json (tools/align.py on the user's mp3);
each caption = the next N words of the track, where N = words in `spoken` (or the caption text).
`spoken` is only used to match Whisper's spelling (e.g. 'Polepot', 'Ankar').
History (Cambodia): 17 Apr 1975 the Khmer Rouge take Phnom Penh; the city is emptied within days
("three days, the Americans will bomb"), hospitals included; the National Bank is blown up and money
abolished; "Year Zero"; schools, temples, markets closed; forced labour on rice fields, communal
eating (thin rice gruel); the regime ruled as "Angkar" (the Organisation), Pol Pot named in 1977;
intellectuals, teachers, doctors, people with glasses targeted; slogan "To keep you is no gain,
to lose you is no loss"; "re-education"; Jan 1979 Vietnamese army takes Phnom Penh; ~1.5-2 million
dead (about a quarter of the population); Pol Pot died in 1998 in the jungle, never tried."""

BRAND = 'DREADLORE'
HOOK_KIND = 'DICTATORS'
VOICE_TRACK = True          # work/<ep>/track.wav + words.json (tools/align.py)
END_FLASH = 70.167          # the track's ending hit (frame 2105)
TITLE = ('POL', 'POT')
TAGLINE = 'YEAR ZERO'
STORY_GAIN = 0.85         # daylight episode: pull story exposure down towards the refs' luma
# (NAME, kind, escaped) — kind = dictator look in lib/hook.py DICTATORS
ROSTER = [('MUSSOLINI', 'mussolini', False), ('IDI AMIN', 'amin', True), ('STALIN', 'stalin', False),
          ('MAO', 'mao', False), ('FRANCO', 'franco', True), ('CEAUSESCU', 'ceausescu', False), ('KIM JONG-IL', 'kim', False),
          ('PINOCHET', 'pinochet', True), ('HOXHA', 'hoxha', False), ('GADDAFI', 'gaddafi', False), ('MOBUTU', 'mobutu', False),
          ('DUVALIER', 'duvalier', True), ('POL POT', 'polpot', False), ('BATISTA', 'batista', False), ('TRUJILLO', 'batista', False)]
CHOSEN = 'POL POT'

HOOK = [
    ('ONE OF THESE', None, False, 'hook', 0.0),
    ('DICTATORS HAS', None, False, 'hook', 0.0),
    ('ESCAPED.', None, True, 'hook', 0.0),
    ('NOW YOU', None, False, 'hook', 0.0),
    ('LIVE UNDER', None, False, 'hook', 0.0),
    ('HIM!', None, True, 'hook', 0.0),
]

STORY = [
    ('YOU PUT ON', None, False, 'glasses_on', 0),
    ('YOUR GLASSES.', None, False, 'glasses_on', 0),
    ('PHNOM PENH,', None, False, 'city', 0),
    ('1975.', '1975.', False, 'city', 0),
    ('YOU ARE', None, False, 'student', 0),
    ('A STUDENT.', None, False, 'student', 0),
    ('THE WAR', None, False, 'flags', 0),
    ('IS OVER.', None, False, 'flags', 0),
    ('YOUNG FIGHTERS', None, False, 'fighters', 0),
    ('IN BLACK.', None, False, 'fighters', 0),
    ('THE CITY', None, False, 'cheer', 0),
    ('CHEERS.', None, False, 'cheer', 0),
    ('BY NOON,', None, False, 'megaphone', 0),
    ('AN ORDER.', None, False, 'megaphone', 0),
    ('LEAVE THE CITY', None, False, 'order_face', 0),
    ('FOR THREE DAYS.', None, False, 'order_face', 0),
    ('THE AMERICANS', None, False, 'sky_lie', 0),
    ('WILL BOMB.', None, False, 'sky_lie', 0),
    ('EVERYONE.', None, False, 'exodus', 0),
    ('TWO MILLION.', None, True, 'exodus_wide', 0),
    ('EVEN THE', None, False, 'hospital', 0),
    ('HOSPITALS.', None, False, 'hospital', 0),
    ('EMPTY STREETS.', None, False, 'city_empty', 0),
    ('THEY BLOW UP', None, False, 'bank', 0),
    ('THE BANK.', None, False, 'bank', 0),
    ('MONEY', None, False, 'money', 0),
    ('IN THE WIND.', None, False, 'money', 0),
    ('YEAR ZERO.', None, True, 'year_zero', 0),
    ('NO SCHOOLS.', None, False, 'school', 0),
    ('NO TEMPLES.', None, False, 'temple', 0),
    ('YOU ARE SENT', None, False, 'truck', 0),
    ('TO A VILLAGE.', None, False, 'village', 0),
    ('RICE FIELDS.', None, False, 'rice_fields', 0),
    ('12 HOURS', None, False, 'you_paddy', 0),
    ('A DAY.', None, False, 'you_paddy', 0),
    ('EVERYONE', None, False, 'commune', 0),
    ('EATS TOGETHER.', None, False, 'commune', 0),
    ('WATERY', None, False, 'soup', 0),
    ('RICE SOUP.', None, False, 'soup', 0),
    ('PICKING FRUIT', None, False, 'fruit', 0),
    ('FOR YOURSELF', None, False, 'fruit', 0),
    ('IS A CRIME.', None, True, 'fruit_caught', 0),
    ('WHO RULES?', None, False, 'face_who', 0),
    ('ANGKAR.', 'Ankar.', True, 'loudspeaker', 0),
    ('THE ORGANIZATION.', None, False, 'loudspeaker', 0),
    ('NO FACE.', None, False, 'no_face', 0),
    ('NO NAME.', None, False, 'no_face', 0),
    ('TWO YEARS LATER,', None, False, 'radio', 0),
    ('A NAME.', None, False, 'radio', 0),
    ('POL POT.', 'Polepot.', True, 'polpot', 0),
    ('THE ENEMIES?', None, False, 'cadre_list', 0),
    ('DOCTORS,', None, False, 'doctor', 0),
    ('TEACHERS,', None, False, 'teacher', 0),
    ('STUDENTS.', None, False, 'student2', 0),
    ('ANYONE', None, False, 'glasses_close', 0),
    ('WITH GLASSES.', None, True, 'glasses_close', 0),
    ('YOU HIDE', None, False, 'hide_glasses', 0),
    ('YOUR GLASSES.', None, False, 'hide_glasses', 0),
    ('"I WAS', 'I was', False, 'farmer', 0),
    ('A FARMER."', 'a farmer', False, 'farmer', 0),
    ('THE WORLD', None, False, 'blurry', 0),
    ('TURNS BLURRY.', None, False, 'blurry', 0),
    ('TO KEEP YOU', None, False, 'slogan', 0),
    ('IS NO GAIN.', None, False, 'slogan', 0),
    ('TO LOSE YOU', None, False, 'slogan_close', 0),
    ('IS NO LOSS.', None, True, 'slogan_close', 0),
    ('AT NIGHT,', None, False, 'night_hut', 0),
    ('A NEIGHBOR', None, False, 'led_away', 0),
    ('IS LED AWAY.', None, False, 'led_away', 0),
    ('"RE-EDUCATION,"', 'Re -education,', False, 'reeducation', 0),
    ('THEY SAY.', None, False, 'reeducation', 0),
    ('NEXT MORNING,', None, False, 'empty_mat', 0),
    ('AN EMPTY MAT.', None, False, 'empty_mat', 0),
    ('NOBODY', None, False, 'road_empty', 0),
    ('COMES BACK.', None, False, 'road_empty', 0),
    ('THREE DAYS', None, False, 'tally', 0),
    ('BECOME', None, False, 'tally', 0),
    ('ALMOST FOUR YEARS.', None, False, 'tally', 0),
    ('JANUARY', None, False, 'tanks', 0),
    ('1979.', None, False, 'tanks', 0),
    ('ANGKAR FALLS.', 'Ankar falls.', False, 'speaker_falls', 0),
    ('ALMOST', None, False, 'sandals', 0),
    ('ONE IN FOUR', None, False, 'sandals', 0),
    ('IS DEAD.', None, True, 'sandals', 0),
    ('POL POT', 'Polepot', False, 'jungle', 0),
    ('DIES IN THE JUNGLE.', None, False, 'jungle', 0),
    ('NEVER', None, False, 'trial_chair', 0),
    ('ON TRIAL.', None, False, 'trial_chair', 0),
    ('YOU PUT', None, False, 'glasses_back', 0),
    ('YOUR GLASSES', None, False, 'glasses_back', 0),
    ('BACK ON.', None, False, 'glasses_back', 0),
    ('THE WORLD', None, False, 'sharp', 0),
    ('IS SHARP AGAIN.', None, False, 'sharp', 0),
    ('AND EMPTY.', None, True, 'empty_end', 0),
]

ENDING = [
    ('WOULD YOU HAVE', None, True, 'ending', 0),
    ('HIDDEN YOUR GLASSES?', None, True, 'ending', 0),
]
