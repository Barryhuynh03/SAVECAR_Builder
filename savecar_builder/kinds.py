# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The kinds of build within one style, as data. A random build is one kind, so two street cars are two different ideas and
not the same idea with other bolts.

id: dict(name, themes, and only what differs from the style)
  rims     rim names, all equally good; the style's own list comes after them
  rules    changes to style_rules.RULES (body_kit, susp, susp_prob, carbon, panel, trim, tip, cloth, plate, tyres, boost)
  cfg      changes to random_builder.STYLES (ride, camber, rim inches, tyres, spacing)
  skip     lists this kind leaves at the factory part
  wants    parts it would borrow, as in borrow.WANTS (put before the style's own)
Keep to what is really built: a kind is worth adding only when someone who knows cars would name it.
"""
CLEAN = ('body kit', 'splitter', 'canard', 'skirt_splitter', 'skirt splitter')

KINDS = {
    'street': {
        'oem': dict(name='OEM Plus', themes=['white_blue', 'chrome_vip', 'stealth_black'], rims=['multispoke', 'telephone', 'high-end', 'mesh', 'sport multispoke'],
                    rules=dict(carbon=(), susp=['lowered suspension kit'], susp_prob=0.3), cfg=dict(ride_f=(-0.03, -0.01), ride_r=(-0.03, -0.01)), skip=CLEAN + ('spoiler',),
                    wants={'spoiler': ['small ducktail', 'lipped wing'], 'diffuser': ['simple diffuser', 'flat diffuser'], 'exhaust': ['oval exhaust', 'dual exit oval', 'street small bore']}),
        'jdm': dict(name='JDM', themes=['gold_bronze', 'white_blue', 'midnight_purple'], rims=['endo', 'saisoku', 'cup hero', 'street masters', 'dinka', 'fangs', 'uzers'],
                    wants={'spoiler': ['ducktail', 'street spoiler', 'small wing'], 'exhaust': ['tuner exhaust', 'large bore'], 'splitter': ['street splitter', 'simple splitter']}),
        'euro': dict(name='Euro', themes=['chrome_vip', 'gold_bronze', 'emerald_carbon'], rims=['split', 'gruppe z', 'mesh meister', 'super meshes', 'germanic', 'cut dished'],
                     rules=dict(body_kit=None, susp=['lowered suspension kit', 'dropped stance'], susp_prob=0.5), cfg=dict(ride_f=(-0.05, -0.03), ride_r=(-0.05, -0.03)), skip=('body kit',),
                     wants={'spoiler': ['lipped wing', 'small ducktail'], 'skirt_splitter': ['curved skirt', 'small skirts'], 'roof_attachments': ['modern roof box', 'modern roof bars', 'sporty roof box']}),
        'racer': dict(name='Street Racer', themes=['carbon_red', 'stealth_black', 'midnight_purple'], rims=['street freaks', 'street champs', 's racers', 'street demons', 'lightweight', 'open fives'],
                      rules=dict(body_kit='street racing build', susp=['street racing setup', 'lowered suspension kit'], susp_prob=0.5),
                      wants={'spoiler': ['street spoiler', 'custom wing', 'angled wing'], 'splitter': ['street splitter', 'custom splitter'], 'skirt_splitter': ['street skirts', 'custom skirts']}),
    },
    'drift': {
        'pro': dict(name='Pro Drift', themes=['carbon_red', 'white_blue', 'midnight_purple'], rims=['driftmeister', 'slideways', 'chonki-dori', 'ruff weld', 'track masters'],
                    rules=dict(susp=['drift setup'], susp_prob=0.7),
                    wants={'spoiler': ['gt wing', 'top mounted wing', 'aggressive top mounted'], 'skirt_splitter': ['dual winged skirts', 'aggressive winged'], 'splitter': ['aggressive splitter', 'custom splitter w/ winglets']}),
        'touge': dict(name='Touge', themes=['gold_bronze', 'white_blue', 'stealth_black'], rims=['endo', 'saisoku', 'cup hero', 'split', 'hairpin'],
                      rules=dict(body_kit=None, carbon=('hood', 'bonnet'), susp=['lowered suspension kit', 'drift setup']), skip=('body kit',),
                      cfg=dict(ride_f=(-0.05, -0.03), ride_r=(-0.05, -0.03)),
                      wants={'spoiler': ['ducktail', 'small wing', 'custom wing'], 'splitter': ['street splitter', 'simple splitter'], 'skirt_splitter': ['small skirts', 'street skirts']}),
        'missile': dict(name='Missile Car', themes=['stealth_black', 'emerald_carbon', 'carbon_red'], rims=['hairpin', 'deep fives', 'split fives', 'flat fives', 'bolted fives'],
                        rules=dict(body_kit=None, carbon=(), susp=['drift setup'], susp_prob=0.7, plate=['bolted']), skip=('body kit', 'splitter', 'canard', 'skirt', 'neon'),
                        wants={'spoiler': ['drag spoiler', 'flat spoiler', 'ducktail'], 'exhaust': ['downfacing', 'stadium', 'side facing']}),
        'show': dict(name='Style Drift', themes=['midnight_purple', 'candy_gold', 'white_blue'], rims=['deep multispokes', 'dished', 'stanced', 'concave'],
                     rules=dict(susp=['dropped stance', 'drift setup'], susp_prob=0.7),
                     wants={'spoiler': ['modern tall wing', 'large ducktail', 'custom wing'], 'skirt_splitter': ['extruded skirts', 'custom skirts'], 'diffuser': ['finned diffuser', 'custom diffuser']}),
    },
    'track': {
        'gt': dict(name='GT Race', themes=['carbon_red', 'white_blue', 'emerald_carbon'], rims=['endurance', 'race rims', 'spoke race', 'multispoke race', 'bolted race'],
                   rules=dict(body_kit='racing build', susp=['track racing setup', 'lowered suspension kit'], susp_prob=0.6),
                   wants={'spoiler': ['race wing', 'gt wing', 'top mounted race'], 'diffuser': ['race diffuser', 'multi-part adjustable'], 'splitter': ['race splitter', 'competition splitter'], 'skirt_splitter': ['race skirts']}),
        'attack': dict(name='Time Attack', themes=['stealth_black', 'gold_bronze', 'midnight_purple'], rims=['weight savers', 'low-weight', 'lightweight', 'cup hero', 'speed feelers'],
                       cfg=dict(ride_f=(-0.05, -0.04), ride_r=(-0.05, -0.04)),
                       wants={'spoiler': ['modern tall wing', 'track wing', 'aggressive wing'], 'splitter': ['splitter w/ bolted winglets', 'aggressive splitter w/ bolt-on fins', 'finned splitter'], 'skirt_splitter': ['winged skirts', 'square winged'], 'diffuser': ['diffuser w/ bolted strakes', 'performance diffuser']}),
        'club': dict(name='Club Sport', themes=['white_blue', 'emerald_carbon', 'carbon_red'], rims=['track master', 'forged', 'split', 'turbofan', 'modern snowflake'],
                     rules=dict(carbon=('hood', 'bonnet', 'roof', 'splitter', 'spoiler', 'diffuser', 'mirror'), panel=['carbon', 'painted', 'body color', 'body colour'], body_kit=None, susp=['lowered suspension kit', 'track racing setup']), skip=('body kit', 'canard'),
                     wants={'spoiler': ['performance wing', 'small wing', 'ducktail'], 'splitter': ['performance splitter', 'standard splitter'], 'diffuser': ['performance diffuser', 'angular diffuser']}),
    },
    'drag': {
        'strip': dict(name='Strip Car', themes=['carbon_red', 'stealth_black', 'white_blue'], rims=['drag spl', 'v8 killers', 'weld', 'deep fives'], wants={'spoiler': ['drag wing', 'aggressive drag wing', 'cut drag spoiler']}),
        'street': dict(name='Pro Street', themes=['chrome_vip', 'carbon_red', 'midnight_purple'], rims=['bolted muscle', 'muscle fives', 'five star muscle', 'deep fives', 'mercenary'],
                       rules=dict(carbon=(), trim=['chrome', 'black plastic'], susp=['raked drag stance']), wants={'spoiler': ['drag spoiler', 'flat drag spoiler', 'ducktail'], 'exhaust': ['side pipe', 'dual exit muscle', 'muscle pipe']}),
        'gasser': dict(name='Old School', themes=['chrome_vip', 'candy_gold', 'rust_patina'], rims=['classic muscle', 'domed muscle', 'hot rod', 'star five', 'steelie'],
                       rules=dict(carbon=(), trim=['chrome'], tip=['chrome'], susp=['raked drag stance'], susp_prob=0.85, rims_no=['donk', 'off-road', 'laced up', 'davis', 'suv', 'police', 'snowflake', '10s']), skip=('spoiler', 'splitter', 'diffuser'),
                       wants={'exhaust': ['side pipe', 'perforated muscle', 'angled pipe']}),
    },
    'offroad': {
        'overland': dict(name='Overland', themes=['emerald_carbon', 'gold_bronze'], rims=['rugged off-road', 'mil-spec', 'cairngorn', 'nevis', 'challenger off-road'],
                         rules=dict(tyres=['off-road', 'mud'], susp=['moderate lift kit', 'all-terrain lift kit']),
                         wants={'roof_attachments': ['rugged roof rack', 'meshed roof rack', 'bolted roof rack', 'modern roof box'], 'truckbed_accessories': ['cage w/ rack', 'cage w/ luggage', 'camper shell'], 'towing': ['winch', 'tow hitch']}),
        'crawler': dict(name='Rock Crawler', themes=['stealth_black', 'emerald_carbon', 'carbon_red'], rims=['beaded', 'crawler', 'heavy duty steelie', 'devil dirt', 'webbed off-road'],
                        rules=dict(tyres=['mud', 'off-road'], susp=['all-terrain lift kit'], susp_prob=0.85), cfg=dict(rim_sizing=(17, 19)),
                        wants={'bullbars': ['cutout bull bar', 'uniformly cutout', 'custom bull bar'], 'skidplate': ['rugged', 'heavy duty', 'off-road skid', 'trail skid'], 'towing': ['winch', 'tow hook']}),
        'desert': dict(name='Desert Runner', themes=['gold_bronze', 'carbon_red', 'white_blue'], rims=['two-tone off-road', 'star off-road', 'edgeline off-road', 'five off-road', 'hero off-road', 'avalanche'],
                       rules=dict(susp=['moderate lift kit', 'raised suspension kit']),
                       wants={'lights_roof': ['sport roof light', 'spotlight', 'roof lights'], 'truckbed_accessories': ['slanted bed cage', 'stepped bed cage', 'bed wall mounted cage'], 'exhaust': ['perforated off-road', 'rugged'], 'bullbars': ['bull bar']}),
    },
    'rally': {
        'gravel': dict(name='Gravel', themes=['white_blue', 'gold_bronze', 'emerald_carbon'], rims=['gravel', 'rally master', 'multispoke', 'lightweight'], rules=dict(susp=['raised suspension kit', 'all-terrain setup'], susp_prob=0.7),
                       wants={'skidplate': ['short skid plate', 'angled skid', 'rugged short'], 'lights_roof': ['sport roof light', 'spotlight'], 'spoiler': ['race wing', 'performance wing']}),
        'tarmac': dict(name='Tarmac', themes=['carbon_red', 'white_blue', 'stealth_black'], rims=['turbofan', 'cup hero', 'spoke race', 'lightweight'], rules=dict(susp=[], susp_prob=0), cfg=dict(ride_f=(-0.02, 0.0), ride_r=(-0.02, 0.0), rim_sizing=(17, 18)),
                       wants={'spoiler': ['race wing', 'performance wing', 'aggressive wing'], 'splitter': ['flat splitter', 'simple splitter', 'race splitter']}),
        'classic': dict(name='Classic Rally', themes=['white_blue', 'carbon_red', 'gold_bronze'], rims=['classic', 'mesh snowflake', 'minimal', 'telephone', 'steelie', 'split'], rules=dict(carbon=(), body_kit=None, trim=['black plastic', 'black']), skip=('body kit', 'splitter', 'diffuser', 'canard'),
                        wants={'spoiler': ['retro race wing', 'ducktail', 'retro wing'], 'lights_roof': ['spotlight', 'roof lights'], 'roof_attachments': ['retro roof rack', 'retro rack']}),
    },
    'luxury': {
        'vip': dict(name='VIP', themes=['chrome_vip', 'stealth_black', 'midnight_purple'], rims=['vip', 'dished', 'deep multispokes', 'mesh'], rules=dict(susp=['dropped stance', 'lowered suspension kit'], susp_prob=0.6), cfg=dict(ride_f=(-0.06, -0.04), ride_r=(-0.06, -0.04)),
                    wants={'diffuser': ['simple diffuser', 'curved diffuser'], 'skirt_splitter': ['small skirts', 'curved skirt', 'large profile'], 'spoiler': ['lipped wing', 'small ducktail']}),
        'chauffeur': dict(name='Chauffeur', themes=['chrome_vip', 'stealth_black'], rims=['multispoke', 'high-end', 'diamond', 'telephone', 'dundreary'], rules=dict(susp=[], susp_prob=0, trim=['chrome', 'satin chrome']), cfg=dict(ride_f=(-0.02, 0.0), ride_r=(-0.02, 0.0)), skip=('spoiler', 'splitter', 'skirt', 'canard')),
        'tourer': dict(name='Grand Tourer', themes=['emerald_carbon', 'gold_bronze', 'chrome_vip'], rims=['forged', 'split spoke', 'inset classic five', 'modern snowflake', 'concave'], rules=dict(trim=['shiny black plastic', 'satin chrome']),
                       wants={'spoiler': ['small ducktail', 'lipped wing'], 'exhaust': ['oval exhaust', 'dual exit oval', 'dual square'], 'diffuser': ['angular diffuser', 'simple diffuser']}),
    },
    'lowrider': {
        'traditional': dict(name='Traditional', themes=['candy_gold', 'midnight_purple'], rims=['laced up', 'davis'], rules=dict(susp=['slammed lowrider setup'])),
        'bomb': dict(name='Bomb', themes=['chrome_vip', 'emerald_carbon'], rims=['wire', 'spoked', '80s wire'], rules=dict(cloth=['cloth', 'velvet'], tyres=['vintage', 'lowrider']), skip=('neon', 'spoiler')),
        'cruiser': dict(name='Boulevard Cruiser', themes=['chrome_vip', 'candy_gold', 'gold_bronze'], rims=['laced up straight', 'davis straight', 'laced up snowflake', 'davis spoked', 'davis crossed']),
    },
    'donk': {
        'candy': dict(name='Candy Donk', themes=['candy_gold', 'midnight_purple'], rims=['twisted donk', 'fractal twisted', 'flower donk', 'spiralled donk', 'donk double fractals', 'snowflake donk', 'donk twisted']),
        'gold': dict(name='Gold Donk', themes=['candy_gold', 'chrome_vip'], rims=['upper class donk', 'multispoke donk', 'brigante', 'etched'], rules=dict(trim=['gold', 'chrome'], tip=['gold', 'chrome'], cloth=['gilded', 'velvet'])),
        'clean': dict(name='Clean Hi-Riser', themes=['white_blue', 'stealth_black', 'chrome_vip'], rims=['classic donk', '10 spoke donk', 'spoke donk', 'star donk', 'bolted donk'], rules=dict(susp=['subtle donk setup', 'medium donk setup'], cloth=['donk', 'velvet']), skip=('neon',)),
    },
    'retro': {
        'eighties': dict(name="'80s", themes=['carbon_red', 'white_blue', 'gold_bronze'], rims=['80s', 'retro', 'snowflake', 'turbine'], wants={'spoiler': ['retro wing', 'ducktail', 'flat wing'], 'splitter': ['retro splitter', 'retro street splitter']}),
        'nineties': dict(name="'90s", themes=['white_blue', 'midnight_purple', 'gold_bronze'], rims=['90s', 'telephone', 'aero rims'], rules=dict(tyres=['car 1', 'sport']), wants={'spoiler': ['ducktail', 'small wing', 'retro race wing'], 'exhaust': ['small bore', 'oval exhaust']}),
        'classic': dict(name='Period Classic', themes=['chrome_vip', 'emerald_carbon', 'gold_bronze'], rims=['classics', 'classic fives', 'wired classics', 'classic snowflake', 'steelie'], rules=dict(body_kit=None, trim=['chrome']), skip=('body kit', 'spoiler', 'splitter', 'diffuser', 'skirt'),
                        wants={'roof_attachments': ['classic roof rack', 'retro roof rack', 'retro rack', 'retro roof bar']}),
    },
    'showcar': {
        'stance': dict(name='Stance', themes=['white_blue', 'midnight_purple', 'gold_bronze'], rims=['stanced', 'deep multispokes', 'dished', 'chonki-dori'], rules=dict(carbon=(), panel=['painted', 'body color', 'body colour'], susp=['cambered stance'], susp_prob=0.9),
                       wants={'spoiler': ['large ducktail', 'ducktail', 'custom wing'], 'skirt_splitter': ['large profile', 'curved skirt', 'extruded skirts']}),
        'carbon': dict(name='Full Carbon', themes=['carbon_red', 'stealth_black', 'midnight_purple'], rims=['forged', 'fractal', 'turbines', 'concave', 'inset'],
                       wants={'spoiler': ['gt wing', 'modern tall wing'], 'diffuser': ['bolted strakes', 'bolted winglets', 'multi-part'], 'splitter': ['splitter w/ bolted winglets', 'curved winged splitter']}),
        'wide': dict(name='Wide Body', themes=['gold_bronze', 'carbon_red', 'white_blue'], rims=['megamasters', 'mega deeps', 'deep fives', 'large track turbofan', 'split'], rules=dict(body_kit='street racing build', susp=['dropped stance']),
                     cfg=dict(spacing_f=(0.03, 0.05), spacing_r=(0.03, 0.05)), wants={'spoiler': ['aggressive top mounted', 'top mounted wing', 'gt wing'], 'splitter': ['aggressive splitter', 'custom splitter'], 'skirt_splitter': ['extruded skirts', 'custom skirts', 'aggressive winged']}),
        'candy': dict(name='Candy Show', themes=['candy_gold', 'midnight_purple'], rims=['snowflake', 'fractal', 'ice kids', 'high-end', 'dash vip'], rules=dict(carbon=('interior trim', 'interior main inlay'), panel=['painted', 'body color', 'body colour'], trim=['anodized', 'chrome'], cloth=['velvet', 'fade'])),
    },
    'murdered': {
        'matte': dict(name='Matte', themes=['stealth_black'], rims=['forged', 'concave', 'multispoke', 'mesh'], rules=dict(carbon=(), panel=['black plastic', 'painted'], trim=['black plastic', 'anodized black'])),
        'carbon': dict(name='Black Carbon', themes=['stealth_black'], rims=['open fives', 'inset', 'split fives', 'flat fives', 'turbines'],
                       wants={'spoiler': ['flat wing', 'angled wing', 'ducktail'], 'splitter': ['standard splitter', 'curved splitter'], 'diffuser': ['angular diffuser', 'custom diffuser']}),
        'stock': dict(name='Blacked-Out Stock', themes=['stealth_black'], rims=['steelie', '10s sport', '10s suv', 'telephone', 'cutout'], rules=dict(rims_no=['donk', 'off-road', 'laced up', 'davis', 'wire', 'police'], carbon=(), body_kit=None, susp=[], susp_prob=0, trim=['black plastic', 'anodized black'], panel=['painted', 'black plastic']),
                      cfg=dict(ride_f=(-0.03, -0.01), ride_r=(-0.03, -0.01)), skip=('body kit', 'spoiler', 'splitter', 'skirt', 'canard', 'diffuser')),
    },
    'police': {        # patrol and pursuit start from the game's own police car when there is one (server.py, police_look)
        'patrol': dict(name='Patrol', themes=['police_bw'], rims=['police', 'steelie'], look=True),
        'pursuit': dict(name='Pursuit', themes=['police_bw', 'stealth_black'], rims=['police', 'steelie'], look=True, wants={'bullbars': ['bull bar', 'custom bull bar'], 'lights_roof': ['triple emergency', 'five emergency']}),
        'undercover': dict(name='Undercover', themes=['stealth_black', 'chrome_vip'], rims=['steelie', '10s rims', '10s standard', 'standard 10s'], skip=('livery', 'siren', 'lightbar', 'roof_lights', 'lights_roof', 'emergency', 'spotlight')),
    },
    'ratrod': {
        'rust': dict(name='Rust Bucket', themes=['rust_patina'], rims=['steelie', 'bolted steelies', 'classics', 'punched']),
        'hotrod': dict(name='Hot Rod', themes=['carbon_red', 'chrome_vip', 'candy_gold'], rims=['hot rod', 'classic muscle', 'wire', 'deep classic', 'classic fives'], rules=dict(trim=['chrome'], tip=['chrome', 'plain steel'], susp=['raked drag stance'], susp_prob=0.7)),
        'primer': dict(name='Primer Black', themes=['stealth_black', 'rust_patina'], rims=['steelie', 'retro steelies', 'domed', 'capped classics'], rules=dict(trim=['black plastic'], tip=['black steel', 'plain steel'])),
    },
}
