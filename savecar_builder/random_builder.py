#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Random builds: picks the parts of one car for a style, a theme and a seed (randomize_build).

What a style looks like is in style_rules.py, one set of materials per car in palette.py, parts of other cars in borrow.py.
Wheel size, camber, ride height, tyres and track follow what such cars have in real life, front and rear apart.
"""
import random
import re
import zlib

import borrow as lending
import colours
import data
import kinds as variants
import learn
import restraint
import taste
import paint
import palette
import style_rules as rules

PART_TAGS = data.ALL['part_tags']
PART_SOFT_TAGS = data.ALL['part_soft_tags']

# ---------------------------------------------------------------------------
# 14 Specialized Build Styles — Grounded in Real-World Automotive Fitment
# Note on Save Garage numeric conventions:
#   - Camber: 0 = upright (0°); +0.03 ≈ -1.7° inward tilt (negative camber in real life);
#             +0.06 ≈ -3.4°; +0.09 ≈ -5.2°; +0.12 ≈ -6.9°
#   - Ride height: negative = lowered (-0.01..-0.10); positive = lifted (+0.01..+0.12)
#   - Rim sizing: 'Sizing: 12..27' or 'Rim scale · 0.50..0.79×' (Donk Mod Shop: 1.15..1.65×)
#   - Tyre radius: 'Tyre radius · -0.05..+0.10×'
#   - Tyre width: 'Tyre width · -0.05..+0.09'
#   - Spacing (Spacer): negative = tucked inward; positive = pushed outward (flush/wide)
#   - Rim center offset: +0.02..+0.06 = deeper dish
# ---------------------------------------------------------------------------

STYLES = {
    'street': {
        'label': 'Street / JDM Clean',
        'desc': 'Chuẩn JDM đi phố: bánh trước nghiêng nhẹ, hạ gầm vừa, mâm 16–18" flush mép vè, lốp thể thao hơi bè, màu JDM gọn sạch.',
        'plate_prefixes': ['JDM', 'STR', 'CLN', 'RUN', 'VCE', 'LEO', 'GT'],
        'primary_tags': ['street'],
        'compat_tags': ['retro', 'murdered'],
        'conflict_tags': ['offroad', 'donk', 'lowrider', 'drag', 'rally', 'ratrod'],
        'ride_f': (-0.04, -0.02),
        'ride_r': (-0.04, -0.02),
        'camber_f': (0.0, 0.0),       # Real JDM Street Clean: upright 0° (no stance tilt!)
        'camber_r': (0.0, 0.0),
        'rim_sizing': (16, 18),
        'rim_scale': (0.68, 0.74),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.01, 0.03),
        'tyre_width_r': (0.01, 0.03),
        'spacing_f': (0.01, 0.02),    # Clean flush fitment
        'spacing_r': (0.01, 0.02),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': False,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['sport', 'street', 'tuner', 'performance', 'radial'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'swamp', 'mud', 'rally', 'tractor', 'dump', 'bicycle', 'bmx', 'slick', 'whitewall'],
        'prefer_wheels': ['tuner', 'jdm', 'mesh', 'te37', '5 spoke', '6 spoke', 'split', 'sport'],
        'bumper_prefer': ['painted', 'street', 'sport', 'modern', 'custom', 'gt', 'clean', 'standard'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'bullbar', 'plate bumper', 'welded', 'tall', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.85,
        'skip_slots': ['roll_cage', 'cage', 'roof_lights', 'lightbar', 'tow', 'bullbars', 'snorkel', 'wheelie', 'canard', 'race_prep'],
        'prefer_words': ['street', 'sport', 'clean', 'painted', 'ducktail', 'lip', 'simple', 'tuner', 'stage', 'full', 'turbo', 'carbon', 'vented'],
        'forbid_words': ['off-road', 'offroad', 'extreme', 'lift', 'drag wing', 'big wing', 'wheelie', 'derby', 'donk', 'lowrider', 'hydraulics', 'chrome', '18k gold'],
    },
    'drift': {
        'label': 'Drift (Thực Chiến)',
        'desc': 'Chuẩn xe Drift thực tế: bánh TRƯỚC camber âm mạnh (-3.5°..-5.2°) + spacer rộng để bám góc lái, bánh SAU gần 0° giữ độ bám ga, hạ gầm sâu.',
        'plate_prefixes': ['DRFT', 'SLDE', 'TOUG', 'SKID', 'ANG', 'SIDE', 'D1GP'],
        'primary_tags': ['drift'],
        'compat_tags': ['street', 'track'],
        'conflict_tags': ['offroad', 'donk', 'lowrider', 'luxury', 'rally'],
        'ride_f': (-0.06, -0.04),     # Slightly lower nose for sharp turn-in
        'ride_r': (-0.05, -0.03),
        'camber_f': (0.06, 0.09),     # Real Drift: -3.4° to -5.2° front
        'camber_r': (0.0, 0.03),      # Real Drift: 0° to -1.7° rear for traction!
        'rim_sizing': (17, 19),
        'rim_scale': (0.70, 0.76),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.02, 0.04),
        'tyre_width_r': (0.03, 0.05),
        'spacing_f': (0.03, 0.05),    # Wider front track for angle kit clearance
        'spacing_r': (0.02, 0.04),
        'rim_offset': (0.02, 0.04),
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['drift', 'tuner', 'street', 'sport'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'swamp', 'mud', 'tractor', 'dump', 'bicycle', 'bmx', 'whitewall'],
        'prefer_wheels': ['deep dish', 'drift', 'mesh', 'tuner', '5 spoke', 'split', 'wide', 'snowflake'],
        'bumper_prefer': ['custom', 'drift', 'aggressive', 'street', 'sport', 'painted', 'modern'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'bullbar', 'plate bumper', 'welded', 'tall', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.90,
        'skip_slots': ['roof_lights', 'lightbar', 'bullbars', 'snorkel', 'race_prep'],
        'prefer_words': ['drift', 'aggressive', 'winged', 'canard', 'splitter', 'diffuser', 'quick release', 'tow strap', 'cage', 'carbon', 'tuner', 'turbo', 'stage', 'full', 'slanted'],
        'forbid_words': ['off-road', 'offroad', 'lift', 'derby', 'donk', 'lowrider', 'hydraulics'],
    },
    'track': {
        'label': 'Track / Time Attack (GT3)',
        'desc': 'Chuẩn đua trường GT3: camber trước -2°..-3.4°, sau -1.7°, hạ gầm khí động học (-0.03..-0.05), mâm 17–18" nhẹ + lốp cực bè bám cua, full Carbon aero.',
        'plate_prefixes': ['TRK', 'APEX', 'TIME', 'GT3', 'RACE', 'PRO', 'AERO'],
        'primary_tags': ['track'],
        'compat_tags': ['drift', 'street'],
        'conflict_tags': ['offroad', 'donk', 'lowrider', 'luxury', 'retro', 'ratrod'],
        'ride_f': (-0.05, -0.03),
        'ride_r': (-0.05, -0.03),
        'camber_f': (0.03, 0.06),     # Real Track: -1.7° to -3.4° front
        'camber_r': (0.03, 0.03),     # Real Track: -1.7° rear
        'rim_sizing': (17, 18),       # Meaty sidewall + clears 6Pot brakes
        'rim_scale': (0.68, 0.73),
        'tyre_radius_f': (0.013, 0.025),
        'tyre_radius_r': (0.013, 0.025),
        'tyre_width_f': (0.03, 0.05),
        'tyre_width_r': (0.04, 0.06), # Wide rear grip
        'spacing_f': (0.02, 0.03),
        'spacing_r': (0.02, 0.04),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['track', 'slick', 'race', 'sport', 'performance'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'swamp', 'mud', 'tractor', 'dump', 'bicycle', 'bmx', 'whitewall'],
        'prefer_wheels': ['track', 'race', 'centerlock', 'forged', 'lightweight', 'carbon', 'cup', 'aero'],
        'bumper_prefer': ['race', 'track', 'carbon', 'aero', 'custom', 'sport', 'painted'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'bullbar', 'plate bumper', 'welded', 'tall', 'derby', 'damaged', 'bash bar', 'chrome'],
        'mod_prob': 0.92,
        'skip_slots': ['neon', 'roof_lights', 'lightbar', 'props', 'bullbars', 'snorkel', 'race_prep'],
        'prefer_words': ['track', 'race', 'gt', 'carbon', 'twill', 'forged', 'aggressive', 'splitter', 'diffuser', 'canard', '6pot', '4pot', 'cage', 'turbo', 'stage 3', 'full', 'pro', 'top mounted'],
        'forbid_words': ['off-road', 'offroad', 'lift', 'chrome', '18k gold', 'derby', 'donk', 'lowrider', 'hydraulics'],
    },
    'drag': {
        'label': 'Drag / Muscle Strip',
        'desc': 'Chuẩn đua 1/4 dặm (Bigs & Littles): camber 0° tuyệt đối, dáng chúi mũi (Raked), mâm nhỏ 13–15", bánh trước HẸP — bánh sau TO & CỰC BÈ bám đường.',
        'plate_prefixes': ['DRAG', '9SEC', 'NITR', 'BLWR', 'HEMI', 'STRP', 'V8'],
        'primary_tags': ['drag'],
        'compat_tags': ['track', 'street', 'retro'],
        'conflict_tags': ['offroad', 'donk', 'lowrider', 'luxury', 'rally'],
        'ride_f': (-0.05, -0.03),     # Raked stance: nose lower than rear
        'ride_r': (-0.01, 0.01),
        'camber_f': (0.0, 0.0),       # 0° flat contact patch
        'camber_r': (0.0, 0.0),
        'rim_sizing': (13, 15),       # Small rim for thick sidewall flex
        'rim_scale': (0.54, 0.62),
        'tyre_radius_f': (-0.025, 0.0),    # Front runners (smaller)
        'tyre_radius_r': (0.038, 0.075),   # Tall rear drag slicks!
        'tyre_width_f': (-0.04, -0.02),    # Skinny front runners!
        'tyre_width_r': (0.05, 0.09),      # Massive rear drag rubber!
        'spacing_f': (-0.01, 0.0),
        'spacing_r': (0.01, 0.03),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['drag', 'slick', 'race', 'muscle', 'sport'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'swamp', 'mud', 'tractor', 'dump', 'bicycle', 'bmx', 'whitewall'],
        'prefer_wheels': ['drag', 'muscle', 'weld', 'beadlock', 'deep dish', 'star', 'classic'],
        'bumper_prefer': ['painted', 'custom', 'modern', 'chrome', 'overriders', 'clean'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'plate bumper', 'welded', 'tall', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.90,
        'skip_slots': ['roof_lights', 'lightbar', 'bullbars', 'snorkel', 'canard', 'race_prep'],
        'prefer_words': ['drag', 'wheelie', 'blower', 'bug catcher', 'supercharger', 'scoop', 'muscle', 'side pipe', 'cage', 'hood pin', 'air filter', 'induction', 'turbo', 'stage', 'full'],
        'forbid_words': ['off-road', 'offroad', 'lift', 'derby', 'donk', 'lowrider', 'hydraulics'],
    },
    'offroad': {
        'label': 'Off-Road / Overland 4x4',
        'desc': 'Chuẩn địa hình 4x4: nâng gầm cao (+0.05..+0.10), camber 0°, mâm nhỏ 14–16", lốp gai RẤT TO & BÈ (+0.05..+0.10×), spacer rộng chống lật, cản Off-Road & ống thở.',
        'plate_prefixes': ['MUD', '4X4', 'TRAIL', 'DIRT', 'OVER', 'BAJA', 'WILD'],
        'primary_tags': ['offroad'],
        'compat_tags': ['rally'],
        'conflict_tags': ['track', 'drift', 'lowrider', 'donk', 'luxury', 'drag'],
        'ride_f': (0.05, 0.10),
        'ride_r': (0.05, 0.10),
        'camber_f': (0.0, 0.0),       # 0° upright for uneven terrain
        'camber_r': (0.0, 0.0),
        'rim_sizing': (17, 19),       # Small rim, huge sidewall
        'rim_scale': (0.56, 0.64),
        'tyre_radius_f': (0.05, 0.10),
        'tyre_radius_r': (0.05, 0.10),
        'tyre_width_f': (0.04, 0.06),
        'tyre_width_r': (0.04, 0.06),
        'spacing_f': (0.03, 0.05),    # Wide stable stance
        'spacing_r': (0.03, 0.05),
        'rim_offset': (0.02, 0.04),
        'allow_lift': True,
        'allow_aero_extras': False,
        'allow_livery': False,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['off-road', 'offroad', 'truck', 'all-terrain', 'mud', 'rally', 'swamp', 'crawler'],
        'forbid_tyres': ['slick', 'bicycle', 'bmx', 'drift', 'low profile', 'whitewall'],
        'prefer_wheels': ['off-road', 'offroad', 'beadlock', 'steelie', 'truck', 'baja', 'rugged'],
        'bumper_prefer': ['off-road', 'offroad', 'bull bar', 'plate bumper', 'welded', 'tall', 'aggressive off-road', 'modern off-road', 'custom'],
        'bumper_forbid': ['splitter', 'canard', 'diffuser', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.88,
        'skip_slots': ['splitter', 'canard', 'diffuser', 'skirt', 'spoiler', 'wing', 'boot_lip', 'neon', 'wheelie', 'race_prep'],
        'prefer_words': ['off-road', 'offroad', 'lift', 'all-terrain', 'rally', 'bull bar', 'snorkel', 'lightbar', 'roof light', 'roof rack', 'tow hitch', 'skid plate', 'side step', 'matte', 'black', 'bronze', 'full', 'turbo'],
        'forbid_words': ['race wing', 'gt wing', 'splitter', 'canard', 'diffuser', 'chrome', '18k gold', 'derby', 'donk', 'lowrider', 'hydraulics'],
    },
    'rally': {
        'label': 'Rally / Baja Spec',
        'desc': 'Chuẩn WRC đường đất/sỏi: nâng gầm nhẹ (+0.02..+0.05), camber trước 0..-1.7°, mâm nhỏ 15–16", lốp dày nhưng KHÔNG quá bè để cắt sỏi, đèn trợ sáng & hốc gió nóc.',
        'plate_prefixes': ['WRC', 'RLLY', 'BAJA', 'GRVL', 'DIRT', 'STG', '4WD'],
        'primary_tags': ['rally'],
        'compat_tags': ['offroad', 'track'],
        'conflict_tags': ['donk', 'lowrider', 'luxury', 'drag'],
        'ride_f': (0.02, 0.05),
        'ride_r': (0.02, 0.05),
        'camber_f': (0.0, 0.03),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (14, 16),       # Classic 15"-16" gravel rally rims
        'rim_scale': (0.58, 0.66),
        'tyre_radius_f': (0.025, 0.05),
        'tyre_radius_r': (0.025, 0.05),
        'tyre_width_f': (-0.01, 0.02), # Rally tires stay narrow-medium to cut loose gravel
        'tyre_width_r': (-0.01, 0.02),
        'spacing_f': (0.02, 0.03),
        'spacing_r': (0.02, 0.03),
        'rim_offset': (0.0, 0.02),
        'allow_lift': True,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['rally', 'all-terrain', 'off-road', 'offroad', 'gravel', 'sport'],
        'forbid_tyres': ['slick', 'whitewall', 'bicycle', 'bmx', 'low profile'],
        'prefer_wheels': ['rally', 'turbofan', 'multispoke', 'steelie', 'mesh', 'oz', 'gravel'],
        'bumper_prefer': ['rally', 'off-road', 'custom', 'modern', 'painted', 'sport'],
        'bumper_forbid': ['derby', 'damaged', 'bash bar', 'chrome'],
        'mod_prob': 0.90,
        'skip_slots': ['neon', 'wheelie', 'race_prep'],
        'prefer_words': ['rally', 'baja', 'mudflap', 'fog', 'roof scoop', 'roof light', 'roof rack', 'all-terrain', 'cage', 'tow strap', 'turbo', 'stage', 'full'],
        'forbid_words': ['donk', 'lowrider', 'hydraulics', 'chrome', '18k gold', 'derby'],
    },
    'luxury': {
        'label': 'Luxury / VIP Sleeper',
        'desc': 'Chuẩn VIP sang trọng: hạ gầm nhẹ tinh tế (-0.02..-0.03), bánh thẳng 0° (gọn gàng), mâm lớn 19–21" flush mép vè, lốp mỏng gọn, màu sơn trầm lịch lãm.',
        'plate_prefixes': ['VIP', 'LUX', 'BOSS', 'EXEC', 'GOLD', 'VICE', 'RICH'],
        'primary_tags': ['luxury'],
        'compat_tags': ['street', 'murdered'],
        'conflict_tags': ['offroad', 'rally', 'track', 'drift', 'drag', 'donk', 'showcar', 'ratrod'],
        'ride_f': (-0.03, -0.02),
        'ride_r': (-0.03, -0.02),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (19, 21),
        'rim_scale': (0.74, 0.79),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.01, 0.03),
        'tyre_width_r': (0.01, 0.03),
        'spacing_f': (0.01, 0.02),
        'spacing_r': (0.01, 0.02),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': False,
        'allow_livery': False,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['street', 'sport', 'luxury', 'touring'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'swamp', 'mud', 'rally', 'tractor', 'dump', 'bicycle', 'bmx', 'drift', 'slick'],
        'prefer_wheels': ['vip', 'luxury', 'chrome', 'multi spoke', 'mesh', 'snowflake', 'diamond', 'dish'],
        'bumper_prefer': ['painted', 'modern', 'clean', 'standard', 'chrome', 'overriders'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'splitter', 'canard', 'diffuser', 'race', 'aggressive', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.72,
        'skip_slots': ['spoiler', 'wing', 'canard', 'splitter', 'diffuser', 'tow', 'roll_cage', 'cage', 'roof_scoop', 'roof_lights', 'sunstrip', 'bullbars', 'snorkel', 'wheelie', 'hood_catches', 'race_prep'],
        'prefer_words': ['painted', 'gloss', 'metallic', 'chrome', 'silver', 'leather', 'black', 'full', 'stage', 'turbo', 'tint'],
        'forbid_words': ['race', 'aggressive', 'drift', 'off-road', 'lift', 'tow', 'canard', 'derby', 'drag', 'donk'],
    },
    'lowrider': {
        'label': 'Lowrider / Classic Custom',
        'desc': 'Chuẩn Lowrider Mỹ: hạ gầm sát đất (-0.06..-0.09), bánh thẳng 0°, mâm NHỎ 13–14" (Snowflake/Wire), lốp nhỏ HẸP (Whitewall) & spacer THỤT VÀO (-0.02..0) chui gọn hốc vè.',
        'plate_prefixes': ['LOW', 'LO64', 'CRUZ', 'VICE', 'OG', 'CHRM', 'WEST'],
        'primary_tags': ['lowrider'],
        'compat_tags': ['retro', 'luxury'],
        'conflict_tags': ['offroad', 'rally', 'track', 'drift', 'drag', 'donk'],
        'ride_f': (-0.09, -0.06),     # Slammed on hydraulics / air
        'ride_r': (-0.09, -0.06),
        'camber_f': (0.0, 0.0),       # Upright 0°
        'camber_r': (0.0, 0.0),
        'rim_sizing': (12, 14),       # Classic 13"-14" Lowrider wire/snowflake
        'rim_scale': (0.52, 0.60),
        'tyre_radius_f': (-0.05, -0.025),  # Small diameter to clear fenders when slammed
        'tyre_radius_r': (-0.05, -0.025),
        'tyre_width_f': (-0.04, -0.02),    # Narrow tucked tires
        'tyre_width_r': (-0.04, -0.02),
        'spacing_f': (-0.02, 0.0),    # TUCKED INWARD — authentic Lowrider fitment!
        'spacing_r': (-0.02, 0.0),
        'rim_offset': (-0.02, 0.0),
        'allow_lift': False,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['whitewall', 'classic', 'vintage', 'street', 'touring'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'mud', 'rally', 'slick', 'track'],
        'prefer_wheels': ['snowflake', 'wire', 'spoked', 'lowrider', 'chrome', 'gold', 'deep dish', 'classic'],
        'bumper_prefer': ['overriders', 'chrome', 'painted', 'classic', 'custom'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'splitter', 'canard', 'diffuser', 'race', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.85,
        'skip_slots': ['spoiler', 'wing', 'canard', 'splitter', 'diffuser', 'roll_cage', 'cage', 'bullbars', 'snorkel', 'wheelie', 'hood_catches', 'race_prep'],
        'prefer_words': ['lowrider', 'snowflake', 'whitewall', 'wire', 'spoked', 'chrome', 'gold', '18k gold', 'overrider', 'pinstripe', 'classic', 'velvet', 'hydraulics', 'leather'],
        'forbid_words': ['carbon', 'twill', 'race', 'track', 'drift', 'off-road', 'lift', 'derby', 'donk'],
    },
    'donk': {
        'label': 'Donk / Hi-Riser',
        'desc': 'Chuẩn Donk Miami: nâng gầm cao (+0.05..+0.10), bánh thẳng 0°, mâm SIÊU TO 23–27" (Snowflake Spokes/Chrome/18K Gold) + bánh lớn vừa vè, sơn Candy rực rỡ.',
        'plate_prefixes': ['DONK', 'BIG', 'RIMS', '30IN', 'MIAM', 'GOLD', 'HIGH'],
        'primary_tags': ['donk'],
        'compat_tags': ['luxury', 'showcar', 'lowrider'],
        'conflict_tags': ['track', 'drift', 'offroad', 'rally', 'drag'],
        'ride_f': (0.05, 0.10),
        'ride_r': (0.05, 0.10),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (23, 27),       # Huge 24"-30" Donk wheels!
        'rim_scale': (0.76, 0.79),
        'tyre_radius_f': (0.05, 0.087),
        'tyre_radius_r': (0.05, 0.087),
        'tyre_width_f': (0.0, 0.02),
        'tyre_width_r': (0.0, 0.02),
        'spacing_f': (0.01, 0.02),
        'spacing_r': (0.01, 0.02),
        'rim_offset': (0.0, 0.02),
        'allow_lift': True,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': True,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['street', 'sport', 'low profile', 'touring'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'mud', 'rally', 'slick', 'swamp'],
        'prefer_wheels': ['donk', 'snowflake', 'chrome', '18k gold', 'gold', 'deep dish', 'spinner', 'spokes'],
        'bumper_prefer': ['painted', 'chrome', 'modern', 'custom', 'clean'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'splitter', 'canard', 'diffuser', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.85,
        'skip_slots': ['spoiler', 'wing', 'canard', 'splitter', 'diffuser', 'roll_cage', 'cage', 'bullbars', 'snorkel', 'wheelie'],
        'prefer_words': ['donk', 'snowflake', 'chrome', '18k gold', 'gold', 'candy', 'anodized', 'gloss', 'metallic', 'deep dish', 'big', 'lift', 'painted'],
        'forbid_words': ['carbon', 'matte', 'race', 'track', 'drift', 'off-road', 'mud', 'derby'],
    },
    'retro': {
        'label': 'Retro / Classic 80s–90s',
        'desc': 'Chuẩn cổ điển thập niên 80–90: hạ nhẹ (-0.02..-0.03), bánh thẳng 0°, mâm nhỏ-vừa 15–16" (Snowflake/Mesh/Steelie/Turbofan) + thành lốp dày dặn, louvre & ducktail.',
        'plate_prefixes': ['80S', '90S', 'RETR', 'CLSC', 'VNTG', 'OLD', 'VICE'],
        'primary_tags': ['retro'],
        'compat_tags': ['street', 'lowrider'],
        'conflict_tags': ['donk', 'offroad', 'showcar'],
        'ride_f': (-0.03, -0.02),
        'ride_r': (-0.03, -0.02),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (14, 16),       # Period-correct 15"-16" rims
        'rim_scale': (0.58, 0.66),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.0, 0.02),
        'tyre_width_r': (0.0, 0.02),
        'spacing_f': (0.01, 0.02),
        'spacing_r': (0.01, 0.02),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['classic', 'vintage', 'street', 'tuner', 'sport'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'mud', 'slick'],
        'prefer_wheels': ['snowflake', 'retro', 'classic', 'mesh', 'steelie', 'turbofan', '90s', '80s'],
        'bumper_prefer': ['overriders', 'classic', 'painted', 'chrome', 'custom', 'standard'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.84,
        'skip_slots': ['neon', 'roof_lights', 'lightbar', 'bullbars', 'snorkel', 'canard', 'race_prep'],
        'prefer_words': ['retro', 'classic', 'snowflake', '80s', '90s', '70s', 'vintage', 'overrider', 'louvre', 'louver', 'mesh', 'steelie', 'turbofan', 'ducktail', 'stripe', 'painted', 'chrome'],
        'forbid_words': ['donk', 'forged carbon', 'extreme', 'off-road', 'lift', 'derby', 'neon'],
    },
    'showcar': {
        'label': 'Showcar / Stance (Full Kit)',
        'desc': 'Chuẩn Stance / SEMA biểu diễn: hạ gầm sát đất (-0.05..-0.08), camber âm sâu đều 4 bánh (-3.4°..-6.9°), mâm lớn 18–21" cực bè + spacer đẩy sát mép vè & full tem.',
        'plate_prefixes': ['SHOW', 'SEMA', 'STNC', 'STAR', 'HYPE', 'FLEX', 'VCE'],
        'primary_tags': ['showcar'],
        'compat_tags': ['drift', 'track', 'street'],
        'conflict_tags': ['offroad', 'luxury', 'murdered', 'ratrod'],
        'ride_f': (-0.08, -0.05),
        'ride_r': (-0.08, -0.05),
        'camber_f': (0.06, 0.12),     # Showcar / Stance: deep matched camber all 4 corners!
        'camber_r': (0.06, 0.12),
        'rim_sizing': (18, 21),
        'rim_scale': (0.72, 0.79),
        'tyre_radius_f': (-0.025, 0.0),
        'tyre_radius_r': (-0.025, 0.0),
        'tyre_width_f': (0.03, 0.06),
        'tyre_width_r': (0.03, 0.06),
        'spacing_f': (0.03, 0.05),
        'spacing_r': (0.03, 0.05),
        'rim_offset': (0.01, 0.02),   # a deep lip; more pushes the rim out of the tyre
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['sport', 'tuner', 'street', 'performance', 'track'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'mud', 'tractor', 'dump', 'bicycle', 'bmx'],
        'prefer_wheels': ['deep dish', 'snowflake', 'forged', 'anodized', 'custom', 'chrome', 'gold', 'mesh'],
        'bumper_prefer': ['custom', 'aggressive', 'sport', 'carbon', 'modern', 'painted'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.94,
        'skip_slots': ['bullbars', 'snorkel', 'race_prep'],
        'prefer_words': ['livery', 'stripe', 'custom', 'elite', 'pro', 'carbon', 'aggressive', 'splitter', 'diffuser', 'canard', 'neon', 'anodized', 'gloss', 'turbo', 'stage', 'full'],
        'forbid_words': ['off-road', 'offroad', 'lift', 'derby', 'donk', 'rust'],
    },
    'murdered': {
        'label': 'Stealth / Murdered-Out Black',
        'desc': 'Chuẩn Full Đen Stealth: hạ gầm vừa (-0.02..-0.04), bánh thẳng 0°, mâm đen 18–20" flush mép vè, 100% đơn sắc đen mờ/bóng/carbon từ thân đến phanh.',
        'plate_prefixes': ['DARK', 'BLK', 'SHDW', 'GHOST', 'NGHT', 'BAT', 'ZERO'],
        'primary_tags': ['murdered'],
        'compat_tags': ['street', 'luxury', 'track'],
        'conflict_tags': ['offroad', 'donk', 'lowrider', 'showcar', 'rally', 'ratrod'],
        'ride_f': (-0.04, -0.02),
        'ride_r': (-0.04, -0.02),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (18, 20),
        'rim_scale': (0.72, 0.78),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.02, 0.04),
        'tyre_width_r': (0.02, 0.04),
        'spacing_f': (0.01, 0.02),
        'spacing_r': (0.01, 0.02),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': True,
        'allow_livery': False,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': False,
        'prefer_tyres': ['sport', 'street', 'tuner', 'performance'],
        'forbid_tyres': ['off-road', 'offroad', 'truck', 'mud', 'rally', 'whitewall'],
        'prefer_wheels': ['black', 'matte', 'forged', 'carbon', 'mesh', '5 spoke', 'stealth'],
        'bumper_prefer': ['painted', 'carbon', 'modern', 'custom', 'sport', 'clean'],
        'bumper_forbid': ['off-road', 'offroad', 'bull bar', 'chrome', 'derby', 'damaged', 'bash bar'],
        'mod_prob': 0.86,
        'skip_slots': ['neon', 'roof_lights', 'lightbar', 'bullbars', 'snorkel', 'wheelie', 'race_prep'],
        'prefer_words': ['black', 'matte', 'satin', 'onyx', 'obsidian', 'anthracite', 'gunmetal', 'smoke', 'tinted', 'carbon', 'stealth', 'full', 'turbo'],
        'forbid_words': ['chrome', '18k gold', 'gold', 'white', 'pink', 'off-road', 'lift', 'derby', 'donk', 'lowrider', 'whitewall'],
    },
    'police': {
        'label': 'Police / Emergency / Undercover',
        'desc': 'Chuẩn xe tuần tra công vụ: gầm tiêu chuẩn (-0.01..0) còn leo vỉa hè, bánh thẳng 0°, mâm thép 16–17" chuẩn Interceptor, tem Police/Sheriff, Pushbar & đèn còi.',
        'plate_prefixes': ['VCPD', 'LSPD', 'COP', '911', 'PATR', 'SWAT', 'VCSO'],
        'primary_tags': ['police'],
        'compat_tags': ['street', 'murdered'],
        'conflict_tags': ['donk', 'ratrod'],
        'ride_f': (-0.01, 0.0),       # Practical pursuit ride height
        'ride_r': (-0.01, 0.0),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (16, 17),
        'rim_scale': (0.64, 0.70),
        'tyre_radius_f': (0.0, 0.013),
        'tyre_radius_r': (0.0, 0.013),
        'tyre_width_f': (0.01, 0.02),
        'tyre_width_r': (0.01, 0.02),
        'spacing_f': (0.0, 0.01),
        'spacing_r': (0.0, 0.01),
        'rim_offset': (0.0, 0.0),
        'allow_lift': False,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': True,
        'allow_rust': False,
        'prefer_tyres': ['street', 'sport', 'performance', 'all-terrain'],
        'forbid_tyres': ['whitewall', 'bicycle', 'bmx', 'slick'],
        'prefer_wheels': ['steelie', 'interceptor', 'police', 'black', '5 spoke', 'mesh'],
        'bumper_prefer': ['pushbar', 'push bar', 'ram', 'police', 'painted', 'modern', 'custom', 'standard'],
        'bumper_forbid': ['derby', 'damaged', 'bash bar'],
        'mod_prob': 0.90,
        'skip_slots': ['neon', 'wheelie', 'canard', 'race_prep'],
        'prefer_words': ['police', 'sheriff', 'siren', 'lightbar', 'emergency', 'pushbar', 'push bar', 'ram bar', 'platereader', 'spotlight', 'patrol', 'interceptor', 'tactical', 'black', 'white', 'full', 'turbo'],
        'forbid_words': ['derby', 'rust', 'donk'],
    },
    'ratrod': {
        'label': 'Rat Rod / Beater / Rust',
        'desc': 'Chuẩn Rat Rod cổ điển: dáng chúi mũi (Raked), bánh thẳng 0°, mâm thép nhỏ 13–15", bánh sau to & bè hơn bánh trước, sơn gỉ sét Patina & tháo capo lộ máy.',
        'plate_prefixes': ['RUST', 'RAT', 'JUNK', 'OLD', 'SCRP', 'BEAT', 'RAW'],
        'primary_tags': ['ratrod'],
        'compat_tags': ['drag', 'retro'],
        'conflict_tags': ['luxury', 'showcar', 'track', 'donk'],
        'ride_f': (-0.06, -0.04),     # Classic raked hot-rod stance
        'ride_r': (-0.02, -0.01),
        'camber_f': (0.0, 0.0),
        'camber_r': (0.0, 0.0),
        'rim_sizing': (13, 15),
        'rim_scale': (0.54, 0.62),
        'tyre_radius_f': (-0.025, 0.0),
        'tyre_radius_r': (0.025, 0.062),
        'tyre_width_f': (-0.03, -0.01),
        'tyre_width_r': (0.04, 0.06),
        'spacing_f': (0.0, 0.01),
        'spacing_r': (0.02, 0.03),
        'rim_offset': (0.0, 0.02),
        'allow_lift': False,
        'allow_aero_extras': False,
        'allow_livery': True,
        'allow_donk_rim': False,
        'allow_police': False,
        'allow_rust': True,
        'prefer_tyres': ['classic', 'vintage', 'drag', 'whitewall', 'street'],
        'forbid_tyres': ['bicycle', 'bmx'],
        'prefer_wheels': ['steelie', 'rust', 'classic', 'wire', 'snowflake', 'mesh'],
        'bumper_prefer': ['overriders', 'classic', 'custom', 'welded', 'painted'],
        'bumper_forbid': ['carbon', 'splitter', 'canard', 'diffuser', 'bash bar'],
        'mod_prob': 0.88,
        'skip_slots': ['neon', 'canard', 'splitter', 'diffuser', 'race_prep'],
        'prefer_words': ['rust', 'rusty', 'patina', 'tarnished', 'wear', 'stripped', 'exposed', 'blower', 'bug catcher', 'steelie', 'air filter', 'side pipe', 'worn', 'primer', 'turbo', 'full'],
        'forbid_words': ['forged carbon', 'twill', 'neon', '18k gold', 'donk'],
    },
}

SIGNATURE_MIXES = [
    ('lowrider', 'police'),    # Lowrider hạ gầm + mâm Snowflake/Wire + Livery & Đèn Cảnh Sát
    ('donk', 'track'),         # Donk mâm siêu to + cánh gió GT3 & aero
    ('drift', 'police'),       # Drift camber trước sâu + đèn còi & tem cảnh sát
    ('lowrider', 'showcar'),   # Lowrider cổ điển + full tem rực rỡ & neon
    ('ratrod', 'showcar'),     # Rat Rod gỉ sét + mâm/đèn showcar cực dị
    ('retro', 'murdered'),     # Retro 80s-90s + full đen stealth
    ('offroad', 'luxury'),     # Off-road nâng gầm + cản địa hình + phong cách VIP chrome
    ('drag', 'lowrider'),      # Drag blower lộ máy + mâm wire/snowflake & whitewall
    ('street', 'police'),      # JDM Street gọn gàng + undercover police lights
    ('rally', 'drift'),        # Rally đèn nóc/lốp gai + widebody & cánh gió drift
    ('track', 'ratrod'),       # Aero GT3 + vỏ gỉ sét patina cực độc
    ('donk', 'police'),        # Donk nâng gầm mâm đại + tem & còi cảnh sát
]

THEMES = {
    'carbon_red': {
        'label': 'Carbon & Đỏ (Track/Sport)',
        'paint_colors': ['red', 'torino red', 'formula red', 'crimson', 'black', 'graphite', 'dark grey'],
        'wheel_colors': ['black', 'anthracite', 'gunmetal', 'carbon', 'onyx', 'graphite'],
        'wheel_finish': ['matte', 'satin', 'gloss', 'carbon'],
        'accent_colors': ['red', 'torino red', 'formula red', 'candy red', 'anodized red'],
        'trim_finish': ['twill weave gloss carbon', 'twill weave matte carbon', 'forged carbon', 'carbon'],
        'interior_colors': ['black', 'red', 'anthracite', 'charcoal'],
    },
    'stealth_black': {
        'label': 'Đen Full Stealth',
        'paint_colors': ['black', 'pure black', 'matte black', 'onyx', 'obsidian', 'graphite', 'metallic black'],
        'wheel_colors': ['black', 'pure black', 'onyx', 'obsidian', 'graphite', 'matte black'],
        'wheel_finish': ['matte', 'satin', 'gloss'],
        'accent_colors': ['black', 'anodized black', 'gunmetal', 'dark silver', 'smoke'],
        'trim_finish': ['twill weave matte carbon', 'black plastic', 'shiny black', 'anodized black'],
        'interior_colors': ['black', 'onyx', 'charcoal', 'graphite'],
    },
    'gold_bronze': {
        'label': 'Đen & Vàng Đồng (JDM)',
        'paint_colors': ['black', 'midnight blue', 'dark green', 'pearl white', 'frost white', 'gunmetal', 'red'],
        'wheel_colors': ['bronze', 'gold', 'classic gold', 'yellow bronze', 'champagne'],
        'wheel_finish': ['metallic', 'satin', 'gloss'],
        'accent_colors': ['gold', 'bronze', 'red', 'anodized black', 'amber'],
        'trim_finish': ['twill weave gloss carbon', 'carbon', 'black plastic'],
        'interior_colors': ['black', 'brown', 'beige', 'tan'],
    },
    'white_blue': {
        'label': 'Trắng & Xanh (Clean JDM/Street)',
        'paint_colors': ['white', 'frost white', 'ice white', 'blue', 'ultra blue', 'racing blue', 'silver'],
        'wheel_colors': ['white', 'pure white', 'frost white', 'silver', 'brilliant silver', 'gunmetal'],
        'wheel_finish': ['gloss', 'metallic', 'satin'],
        'accent_colors': ['blue', 'anodized blue', 'ultra blue', 'electric blue', 'lightning blue'],
        'trim_finish': ['painted', 'twill weave gloss carbon', 'gloss'],
        'interior_colors': ['black', 'blue', 'grey', 'white'],
    },
    'chrome_vip': {
        'label': 'Bạc / Chrome VIP',
        'paint_colors': ['black', 'silver', 'brilliant silver', 'pearl white', 'navy', 'dark grey', 'champagne'],
        'wheel_colors': ['chrome', 'silver', 'brilliant silver', 'diamond silver', 'steel'],
        'wheel_finish': ['chrome', 'metallic', 'gloss', 'stainless'],
        'accent_colors': ['chrome', 'silver', 'black', 'gold'],
        'trim_finish': ['painted', 'chrome', 'gloss', 'shiny black'],
        'interior_colors': ['cream', 'beige', 'white', 'black', 'brown'],
    },
    'candy_gold': {
        'label': 'Vàng 18K & Candy (Donk/Lowrider)',
        'paint_colors': ['candy', 'wine red', 'purple', 'gold', 'magenta', 'teal', 'metallic red', 'pink'],
        'wheel_colors': ['18k gold', 'gold', 'chrome', 'champagne', 'anodized gold'],
        'wheel_finish': ['chrome', 'gloss', 'metallic'],
        'accent_colors': ['gold', 'candy', 'red', 'purple', 'chrome'],
        'trim_finish': ['chrome', 'painted', 'gloss'],
        'interior_colors': ['cream', 'beige', 'red', 'tan', 'white'],
    },
    'midnight_purple': {
        'label': 'Tím Đêm & Carbon (Showcar)',
        'paint_colors': ['purple', 'midnight purple', 'violet', 'indigo', 'chameleon', 'magenta', 'blue'],
        'wheel_colors': ['silver', 'white', 'bronze', 'anodized purple', 'black'],
        'wheel_finish': ['gloss', 'metallic', 'satin'],
        'accent_colors': ['purple', 'anodized purple', 'pink', 'blue', 'gold'],
        'trim_finish': ['forged carbon', 'twill weave gloss carbon', 'gloss'],
        'interior_colors': ['black', 'purple', 'white', 'grey'],
    },
    'emerald_carbon': {
        'label': 'Xanh Rêu / Overland & Đồng (Off-Road/Rally)',
        'paint_colors': ['olive', 'tan', 'sand', 'desert', 'green', 'racing green', 'emerald', 'dark green', 'grey'],
        'wheel_colors': ['bronze', 'black', 'gunmetal', 'anthracite', 'matte black'],
        'wheel_finish': ['matte', 'satin'],
        'accent_colors': ['bronze', 'amber', 'gold', 'green', 'black'],
        'trim_finish': ['black plastic', 'twill weave matte carbon', 'matte'],
        'interior_colors': ['black', 'tan', 'brown', 'charcoal'],
    },
    'police_bw': {
        'label': 'Đen & Trắng Cảnh Sát (Interceptor)',
        'paint_colors': ['black', 'white', 'ice white', 'navy', 'dark blue', 'silver'],
        'wheel_colors': ['black', 'steel', 'silver', 'chrome', 'gunmetal'],
        'wheel_finish': ['matte', 'gloss', 'steel', 'chrome'],
        'accent_colors': ['blue', 'red', 'white', 'black', 'amber'],
        'trim_finish': ['black plastic', 'shiny black', 'painted'],
        'interior_colors': ['black', 'grey', 'charcoal'],
    },
    'rust_patina': {
        'label': 'Gỉ Sét & Thép Thô (Rat Rod)',
        'paint_colors': ['brown', 'rust', 'copper', 'matte', 'olive', 'primer', 'grey', 'red', 'tan'],
        'wheel_colors': ['rust', 'steel', 'red', 'black', 'chrome', 'bronze'],
        'wheel_finish': ['matte', 'raw', 'steel', 'satin'],
        'accent_colors': ['red', 'copper', 'rust', 'brass', 'black'],
        'trim_finish': ['black plastic', 'matte', 'raw', 'chrome'],
        'interior_colors': ['brown', 'tan', 'black', 'red'],
    },
}

GLOBAL_FORBID = [
    'single bash bar', 'double bash bar', 'single rear bash bar', 'double rear bash bars', 'bash bar',
    'damaged', 'hide bumper', 'bumper delete', 'derby', 'mudguard remove', 'deliverybag',
    'bicycle', 'bmx', 'mobility', 'dump', 'tractor', 'forklift',
    'doors off', 'door off', 'heavy interior grime', 'no component overrides',
    'used paper napkin', 'rolling papers', 'cigarettes', 'sunscreen', 'clutter',
    "freddie's dubsta", 'mojito tempesta', 'big cat furia', 'seaspray emerus', 'chameleon elegy',
    'black moth kamacho', 'venturas blvd elegy', 'diy chavos', 'rocket slamvan',
]

RUST_WORDS = ('rust', 'grime', 'patina', 'tarnished', 'wear ', 'worn')

# Truly broken / metadata-only slots (all fitment slots are now explicitly controlled by real-world physics!)
NEVER_RANDOM_SLOTS = (
    'dirt', 'damage', 'taxi', 'rental', 'flag', 'animscript', 'spec_level',
    'tracker', 'cargo', 'props', 'clutter',
    'paint_4', 'paint_5', 'premix', 'manufacturer_', 'plaque', 'aerial',
    'wiper', 'plate_text', 'badge', 'indicator', 'exhaust_vfx',
    'wheel_suspension_spacing',
)

CRASH_WARN_MODELS = {'sandkingxl', 'sandking_4dr', 'ganado', 'coquette', 'buffalo', 'buffalo6', 'akane'}
BUMPER_FAMILIES = ('off-road', 'offroad', 'carbon', 'race', 'track', 'street', 'sport', 'modern', 'custom', 'overriders', 'painted', 'chrome', 'pushbar')

MIX_OWNED_KEYWORDS = (
    'livery', 'tem', 'stripe', 'decal',
    'roof', 'siren', 'lightbar', 'emergency', 'spotlight', 'beacon', 'neon', 'headlight', 'taillight', 'fog', 'lights',
    'spoiler', 'wing', 'boot_lip', 'trunk',
    'hood', 'bonnet', 'blower', 'intake', 'filter',
    'horn', 'exhaust',
)

WHEEL_KEYWORDS = ('wheel', 'rim', 'mâm', 'tyre', 'tire', 'lốp')


def _contains_any(text, keywords):
    """Whole-word match, so 'old' does not hit 'gold' and 'rim' does not hit 'trim'."""
    return rules.has(text, keywords)


def _part_tags(opt):
    w = (opt.get('w') or '').lower().replace('0x', '')
    return PART_TAGS.get(w) or ()


def _part_soft_tags(opt):
    w = (opt.get('w') or '').lower().replace('0x', '')
    return PART_SOFT_TAGS.get(w) or ()


# colours and materials the data has no value of: nobody can say what the car would look like
BLANK = re.compile(r'^(indexed (palette colour|paint) \d+|default|textile palette assignment|palette (varies|unavailable)|paint source varies|surface mode \d+)( \(mẫu \d+\))?$')


def _is_globally_safe(opt, allow_rust=False):
    tags = _part_tags(opt)
    if 'banned' in tags:    # 'non_car' is ignored: it is wrong on many car parts (see style_rules.py)
        return False
    name = (opt.get('name') or '').lower()
    was = name + ' | ' + (opt.get('was') or '').lower()        # "Paint Wear 141" is a red now, and still wear
    if _contains_any(was, GLOBAL_FORBID) or BLANK.match(name):
        return False
    if not allow_rust and _contains_any(was, RUST_WORDS):
        return False
    return True


def _extract_float(text):
    m = re.search(r'[-+]?\d+(?:\.\d+)?', text or '')
    return float(m.group(0)) if m else None


def _pick_by_numeric_range(opts, lo, hi, rng, prefer_exact_zero=False):
    """Pick an option whose numeric value falls within [lo, hi] (inclusive, with tiny epsilon).
    If exact match fails, pick the closest option within reasonable tolerance so styles stay realistic."""
    eps = 1e-6
    matched = []
    all_num = []
    for o in opts:
        v = _extract_float(o['name'])
        if v is None:
            continue
        # Guard against glitched 0x / 1x / 1.2x huge multipliers when picking subtle tyre/rim scales
        if 'rim scale' in o['name'].lower() and v == 0.0:
            continue
        if re.search(r'spacing \+0\.0[1-9].*offset -', o['name']):     # pushes the wheel out and its rim in
            continue
        all_num.append((v, o))
        if (lo - eps) <= v <= (hi + eps):
            matched.append((v, o))
    if matched:
        if prefer_exact_zero:
            zeros = [o for v, o in matched if abs(v) < 1e-6]
            if zeros:
                return rng.choice(zeros)
        return rng.choice(matched)[1]
    if not all_num:
        return None
    target = (lo + hi) / 2.0
    all_num.sort(key=lambda x: abs(x[0] - target))
    # Only snap to closest if it is reasonably near the target (avoid snapping 0.0 to +0.20)
    best_v, best_o = all_num[0]
    if abs(best_v - target) <= max(0.03, abs(hi - lo) * 1.2):
        return best_o
    return None


def _pick_rim_size(opts, style_cfg, rng):
    """Pick authentic rim size: supports both 'Sizing: N' (integer inches) and 'Rim scale · X×'."""
    sz_lo, sz_hi = style_cfg['rim_sizing']
    sc_lo, sc_hi = style_cfg['rim_scale']
    sizing_opts = [o for o in opts if 'sizing:' in o['name'].lower()]
    scale_opts = [o for o in opts if 'rim scale' in o['name'].lower()]
    if sizing_opts:
        chosen = _pick_by_numeric_range(sizing_opts, sz_lo, sz_hi, rng)
        if chosen:
            return chosen
    if scale_opts:
        chosen = _pick_by_numeric_range(scale_opts, sc_lo, sc_hi, rng)
        if chosen:
            return chosen
    return None


def _bumper_family(name):
    l = (name or '').lower()
    for fam in BUMPER_FAMILIES:
        if fam in l:
            return 'off-road' if fam == 'offroad' else fam
    return ''


def _score_bumper(opt, style_cfg, mix_cfg=None, target_family='', allow_rust=False):
    if not _is_globally_safe(opt, allow_rust=allow_rust):
        return -1000
    name = (opt.get('name') or '').lower()
    if _contains_any(name, style_cfg['bumper_forbid']):
        if not (mix_cfg and mix_cfg.get('allow_police') and _contains_any(name, ('police', 'pushbar', 'push bar', 'ram'))):
            return -900
    tags = _part_tags(opt)
    soft = _part_soft_tags(opt)
    active_primary = set(style_cfg['primary_tags'])
    if mix_cfg:
        active_primary.update(mix_cfg['primary_tags'])
    if any(t in style_cfg['conflict_tags'] for t in tags) and not any(t in active_primary for t in tags):
        return -700
    score = 10
    if any(t in style_cfg['primary_tags'] for t in tags):
        score += 110
    elif mix_cfg and any(t in mix_cfg['primary_tags'] for t in tags):
        score += 85
    elif any(t in style_cfg['primary_tags'] for t in soft):
        score += 30
    if _contains_any(name, style_cfg['bumper_prefer']):
        score += 60
    if mix_cfg and _contains_any(name, mix_cfg['bumper_prefer']):
        score += 35
    if target_family and target_family in name:
        score += 150
    if name.startswith('mẫu #') or name.startswith('option '):
        score -= 40
    return score


def _score_option(opt, style_cfg, theme_cfg, cat_label='', cat_group='', locked_trim='', mix_cfg=None, is_wild=False, real=None, worn=False):
    """worn: players of this style wear this very part (taste.py), which says more than a doubtful tag against it."""
    allow_rust = style_cfg.get('allow_rust') or (mix_cfg and mix_cfg.get('allow_rust'))
    if not _is_globally_safe(opt, allow_rust=allow_rust):
        return -1000

    name = (opt.get('name') or '').lower()
    cl = (cat_label or '').lower()
    cg = (cat_group or '').lower()

    use_mix = bool(mix_cfg) and _contains_any(cl + ' ' + cg, MIX_OWNED_KEYWORDS)
    is_wheel_slot = _contains_any(cl + ' ' + cg, WHEEL_KEYWORDS) and 'colour' not in cl and 'color' not in cl and 'paint' not in cl
    owner_cfg = mix_cfg if use_mix else style_cfg

    if not mix_cfg:
        if _contains_any(name, owner_cfg['forbid_words']):
            return -500
    else:
        if _contains_any(name, style_cfg['forbid_words']) and _contains_any(name, mix_cfg['forbid_words']):
            return -500

    # What this style looks like in real life (style_rules.py). In a mix, either style may allow a part.
    real_pts = 0
    if real:
        first, second, prof = real
        if use_mix:
            first, second = second, first
        real_pts = rules.score(first, prof, cl, cg, name)
        if real_pts is None and second:
            alt = rules.score(second, prof, cl, cg, name)
            real_pts = None if alt is None else alt // 2
        if real_pts is None:
            return -650
        if rules.is_tyre(cl) or (rules.is_rim(cl, cg) and real_pts):
            return real_pts     # the name decides; tags would always favour the same rim

    tags = _part_tags(opt)
    soft = _part_soft_tags(opt)
    has_owner = any(t in owner_cfg['primary_tags'] for t in tags)
    has_other = bool(mix_cfg) and any(t in (style_cfg if use_mix else mix_cfg)['primary_tags'] for t in tags)
    has_compat = any(t in owner_cfg['compat_tags'] for t in tags)
    has_soft = any(t in owner_cfg['primary_tags'] for t in soft) or (bool(mix_cfg) and any(t in mix_cfg['primary_tags'] for t in soft))
    has_conflict = any(t in owner_cfg['conflict_tags'] for t in tags)

    if has_conflict and not has_owner and not has_other and real_pts < 100 and not worn:
        return -600     # a clear name beats a doubtful tag

    if 'tyre' in cl or 'tire' in cl or 'lốp' in cg or 'sidewall' in cl or 'tread' in cl:
        forbid_t = style_cfg['forbid_tyres']
        if mix_cfg:
            forbid_t = [w for w in forbid_t if w not in mix_cfg['prefer_tyres']]
        if _contains_any(name, forbid_t):
            return -800
        if _contains_any(name, style_cfg['prefer_tyres']) or (mix_cfg and _contains_any(name, mix_cfg['prefer_tyres'])):
            return 120 + (40 if has_owner else 0)
        return 15

    score = 12 + real_pts
    if has_conflict and not worn:
        score -= 20
    if has_owner:
        score += 130
    elif has_other:
        score += 95
    elif has_compat:
        score += 45
    elif has_soft:
        score += 30
    elif 'universal' in tags:
        score += 15

    if is_wheel_slot:
        pw = list(style_cfg.get('prefer_wheels') or [])
        if mix_cfg:
            pw.extend(mix_cfg.get('prefer_wheels') or [])
        if _contains_any(name, pw):
            score += 95
        if 'snowflake' in name:
            score += 65 if (is_wild or mix_cfg or style_cfg['primary_tags'][0] in ('lowrider', 'donk', 'retro', 'drift')) else 20

    if name.startswith('mẫu #') or name.startswith('option '):
        score -= 15
    if _contains_any(name, owner_cfg['prefer_words']):
        score += 45
    if mix_cfg and _contains_any(name, style_cfg['prefer_words']):
        score += 25

    if 'paint_primary' in cl or 'paint1_colour' in cl or 'paint_secondary' in cl or 'paint_pearl' in cl or cl in ('primary', 'secondary', 'pearlescent', 'paint'):
        if _contains_any(name, theme_cfg.get('paint_colors') or []):
            score += 120
    elif any(k in cl for k in ('rim 1 colour', 'rim 2 colour', 'rim 3 colour', 'wheel rim', 'rim colour')) or 'wheels.colour' in cg:
        if _contains_any(name, theme_cfg['wheel_colors']):
            score += 115
        if _contains_any(name, theme_cfg['wheel_finish']):
            score += 45
    elif any(k in cl for k in ('caliper', 'tow hook', 'valve cap', 'bolts', 'stitching', 'engine dressings', 'pullies', 'damper', 'neon')):
        if _contains_any(name, theme_cfg['accent_colors']):
            score += 110
    elif any(k in cl for k in ('respray', 'grill', 'mirror', 'roof', 'strutbrace', 'spoiler blade')):
        if locked_trim and locked_trim in name:
            score += 160
        elif _contains_any(name, theme_cfg['trim_finish']):
            score += 85
    elif 'interior' in cl or 'seat' in cl or 'interior' in cg:
        if _contains_any(name, theme_cfg['interior_colors']) or 'leather' in name:
            score += 75

    if real and rules.is_rim(cl, cg):
        return min(score, 200)      # a rim the style does not name never beats one it does (240+)
    return score


def _weighted_pick(opts, style_cfg, theme_cfg, rng, cat_label='', cat_group='', locked_trim='', min_score=10, mix_cfg=None, is_wild=False, real=None, like=None):
    scored = []
    want = (like or {}).get(cat_label) or (like or {}).get(cat_group) or ''
    rims, tyre = want and rules.is_rim((cat_label or '').lower(), (cat_group or '').lower()), rules.is_tyre((cat_label or '').lower())
    for o in opts:
        same = bool(want) and learn.plain(o['name']) == want
        sc = _score_option(o, style_cfg, theme_cfg, cat_label, cat_group, locked_trim, mix_cfg=mix_cfg, is_wild=is_wild, real=real, worn=same)
        if want and sc > 0:         # the example's part, as long as the style has nothing against it
            sc += 400 if rims and learn.rim_family(o['name']) == learn.rim_family(want) or tyre and same else 200 if same else 0
        if sc >= min_score:
            scored.append((sc, o))
    if not scored:
        return None
    scored.sort(key=lambda x: x[0], reverse=True)
    top_sc = scored[0][0]
    band = 30 if is_wild else 20
    limit = 24 if rules.is_rim((cat_label or '').lower(), (cat_group or '').lower()) else 5 if is_wild else 4
    pool = [o for sc, o in scored if sc >= max(top_sc - band, min_score)][:limit]
    return rng.choice(pool)


def make_plate(model_name, style_key, rng, mix_key=''):
    cfg = STYLES.get(style_key, STYLES['street'])
    if mix_key and mix_key in STYLES and rng.random() < 0.45:
        prefix = rng.choice(STYLES[mix_key]['plate_prefixes'])
    else:
        prefix = rng.choice(cfg['plate_prefixes'])
    digits = ''.join(rng.choices('0123456789', k=2))
    mtag = re.sub(r'[^A-Z0-9]', '', model_name.upper())[:2] or 'VI'
    raw = f'{prefix} {digits}{mtag}'
    if len(raw) > 8:
        raw = f'{prefix[:4]}{digits}{mtag[:2]}'
    return raw[:8].strip()


def _seat_signature(name):
    return re.sub(r'\b(left|right)\b', '', (name or '').lower()).strip()


# how often a random build changes the size of the rims. Players leave it on 4 of 5 drag cars and 6 of 8 street cars
SIZED = {'drag': 0, 'street': 0.35}


def _pick_auto_mix(primary_style, rng, prof):
    cands = []
    for a, b in SIGNATURE_MIXES:
        if a == primary_style:
            cands.append(b)
        elif b == primary_style:
            cands.append(a)
    cands = [k for k in cands if rules.suits(k, prof)]      # none that looks odd on this car
    if cands and rng.random() < 0.78:
        return rng.choice(cands)
    others = [k for k in STYLES if k != primary_style]
    return rng.choice([k for k in others if rules.suits(k, prof)] or others)


# what the 'skip_slots' of the styles call a slot -> its name
SLOT_NAMED = {'roof_lights': 'lights_roof', 'lightbar': 'lights_roof', 'hood_catches': 'bonnet_catches'}
KIT = '8a4a3454'
# a list for both axles and the two for one axle: camber, spacing, tyre width, tyre radius, ride height
PAIRS = [('22102152', ('f75a745a', '96c92330')), ('2709d15c', ('45331854', '7c20a488')), ('aff34718', ('5b3d6626', '3e67c803')),
         ('70cc453c', ('011a656d', 'f58f0e57')), ('e6de018f', ('5dabd1fe', 'd2ba6a19'))]


def _give_way(extra, pick, fit, swap, keep, have):
    """The page puts the locked parts back on this build: what can't be on a car together with one of them is left out."""
    def off(ids, *bags):
        for i in set(ids) - keep:
            for b in bags:
                b.pop(i, None)
    for both, axles in PAIRS:
        if both in keep:
            off(axles, fit)
        elif keep & set(axles):
            off([both], fit)
    set_by_kit = {i for both, axles in PAIRS[:2] for i in (both, *axles)}
    if KIT in have:
        off(set_by_kit, fit)
    elif set_by_kit & set(have):
        off([KIT], fit)
    for c in extra:
        o = next((o for o in c['options'] if o['w'] == have.get(c['id'])), None)
        slot = o and ('livery' if o.get('whole') else o.get('of'))
        if slot:
            off([slot], pick, swap)
    for slot, other in lending.NEEDS_STOCK.items():
        if slot in keep and slot not in have:           # a lent part: it needs the car's own bumper
            off([other], pick, swap)


def _drop_what_the_kit_sets(kit, slots, extra, pick, fit):
    """A suspension kit replaces hand-set camber and track width; a tyre package also its rims' size and tyres.
    The ride height stays: the game keeps it as a part of its own beside the kit, which only names it."""
    package = 'sizing' in kit['name'].lower()

    def owned(label, w, options):
        l = label.lower()
        if l == 'suspension kits':
            return False
        if 'camber' in l or 'spacing' in l:
            return True
        return package and ('rim size' in l or l == 'wheel size' or rules.is_tyre(l))

    for x in slots:
        if x['slot'] in pick and owned(x['slot'].replace('_', ' ') + ' ', pick[x['slot']], x['options']):
            del pick[x['slot']]
    for x in extra:
        if x['id'] in fit and owned(x['label'], fit[x['id']], x['options']):
            del fit[x['id']]


# A real wide body (wide arches, wings and the skirts with them) sits in the Body Kit list of a few cars, beside the "... Build" kits.
# How often a style wears it on a car that has one; the kinds that leave the body kit off never do.
WIDE = re.compile(r'widearch|dre bodywork', re.I)
WIDE_CHANCE = {'drift': 0.85, 'showcar': 0.85, 'track': 0.7, 'street': 0.6, 'murdered': 0.55, 'rally': 0.35, 'drag': 0.35, 'offroad': 0.5, 'luxury': 0.3}
WIDE_SITS_ON = ('skirt', 'canard', 'wings', 'fender')       # what the kit already is: the game never adds these to it


def wide_body(extra, style, kind, seed, borrow='none'):
    """(list id, part word, the car that lends it or '') of the wide body this build wears, or None. Its own, else, when parts may be borrowed, another car's (wide.py)."""
    var = (variants.KINDS.get(style) or {}).get(kind) or {}
    if 'body kit' in (var.get('skip') or ()):
        return None
    own = [(x['id'], o['w'], o.get('from') or '') for x in extra or [] if x['label'].lower() == 'body kit' for o in x['options'] if WIDE.search(o['name'])]
    own = [k for k in own if not k[2]] or (own if borrow in lending.LIMIT else [])
    chance = 1 if (style, kind) == ('showcar', 'wide') else WIDE_CHANCE.get(style, 0)
    dice = random.Random('wide/%s' % seed)
    return dice.choice(own) if dice.random() < chance and own else None


def _wear(wide, slots, extra, pick, fit, swap, keep):
    """Puts the wide body on and takes off what would sit on it; parts the owner keeps stay."""
    off = WIDE_SITS_ON + (('splitter', 'diffuser') if wide[1] == '6840fec1' else ())       # its kit has bumper pieces too
    for bag, names in ((pick, {x['slot']: x['slot'] for x in slots}), (swap, {x['slot']: x['slot'] for x in slots}), (fit, {x['id']: x['label'].lower() for x in extra})):
        for i in [i for i in bag if i not in keep]:
            name = i if i.startswith('json_') else names.get(i, i)
            if any(k in name for k in off) and 'respray' not in name:
                del bag[i]
    fit[wide[0]] = wide[1]


def kind_of(style, seed):
    """The kind of build a seed gives when none is asked for."""
    kinds = list(variants.KINDS.get(style) or ())
    return random.Random('%s/%s' % (style, seed)).choice(kinds) if kinds else ''


def text_seed(x):
    """A seed typed in as words: the same car at every start (hash() is not)."""
    return zlib.crc32(str(x).encode('utf-8', 'replace')) % 1000000


def randomize_build(model_name, slots, extra, style='street', mode='full', theme='auto', seed=None, mix_style='none',
                    borrow='none', lender=None, keep=(), have=None, kind='', examples=()):
    """Generate a real-world-accurate, deep, optionally style-mixed build dict."""
    if seed is None or str(seed).strip() == '':
        seed = random.randint(100000, 999999)
    else:
        try:
            seed = int(seed)
        except ValueError:
            seed = text_seed(seed)

    rng = random.Random(seed)
    is_wild = (mode == 'wild')
    is_deep = mode in ('full', 'wild')

    prof = rules.profile(model_name)
    # parts Save Garage's shop doesn't list ('x') and lists such as wear, cargo or unnamed surfaces are for picking by hand
    chute = next((x for x in extra or [] if x['label'] == 'Drag Chute'), None)
    slots = [dict(x, options=[o for o in x['options'] if not o.get('x')]) for x in slots]
    extra = [dict(x, options=[o for o in x['options'] if not o.get('x')]) for x in (extra or []) if not x.get('manual')]
    slots = [dict(x, options=[o for o in rules.upgrades(x['options'], x.get('stock') or []) if rules.usable(o['name'], prof)]) for x in slots]
    every = extra or []
    extra = [dict(x, options=[o for o in rules.upgrades(x['options'], [x.get('factory')]) if not o.get('owned') and rules.usable(o['name'], prof)]) for x in (extra or [])]

    # Resolve primary style
    if style == 'random' or style not in STYLES:
        if mix_style == 'auto' and rng.random() < 0.65:
            pairs = [p for p in SIGNATURE_MIXES if rules.suits(p[0], prof) == 2]
            style, chosen_mix = rng.choice(pairs or SIGNATURE_MIXES)
        else:
            style = rng.choice([k for k in STYLES if rules.suits(k, prof) == 2] or
                               [k for k in STYLES if rules.suits(k, prof)] or list(STYLES))
            chosen_mix = None
    else:
        chosen_mix = None

    # Resolve mix style (default is 'none' = authentic pure style unless user chooses auto/mix or wild!)
    mix = ''
    if mix_style == 'auto':
        mix = chosen_mix or _pick_auto_mix(style, rng, prof)
    elif mix_style in STYLES and mix_style != style:
        mix = mix_style
    elif is_wild and mix_style in ('none', ''):
        mix = _pick_auto_mix(style, rng, prof)

    style_cfg = STYLES[style]
    mix_cfg = STYLES[mix] if mix else None
    kinds = variants.KINDS.get(style) or {}
    led, like = learn.choose(examples, style, kind if kind in kinds else '', prof, seed) if examples and not mix else (None, {})
    if kind not in kinds:
        kind = led and led.get('kind') or kind_of(style, seed)
    var = kinds.get(kind) or {}
    ruled = style + ':' + kind if var else style
    style_cfg = dict(style_cfg, **var.get('cfg') or {})
    # what players do with this style (taste.py); only in a pure style
    known = taste.of(style, kind, [x for x in examples if x['style'] == style]) if not mix else taste.empty()
    liked, left_off = taste.likes(known, seed) if known['n'] else ({}, set())
    like = {**liked, **like}
    style_cfg.update(taste.tune(style_cfg, known))
    if led:
        style_cfg.update(learn.stance(led))
    real = (ruled, mix, prof)
    inches = rules.rim_inches(style, prof, *style_cfg['rim_sizing'])
    if led and 'rim' in led['stance']:      # as near to the example as this style goes on this car
        inches = (max(inches[0], min(inches[1], led['stance']['rim'] - 1)), min(inches[1] + 1, max(inches[0], led['stance']['rim'] + 1)))
    style_cfg = dict(style_cfg, rim_sizing=inches)

    colour_dice, had = random.Random('colours/%s' % seed), (have or {}).get(paint.COLOUR)
    coloured = style != 'police' and mix != 'police'
    asked, pool_t = theme != 'auto' and theme in THEMES, [theme]
    # Resolve authentic real-world theme for the style
    if theme == 'auto' or theme not in THEMES:
        style_theme_map = {
            'street': ['gold_bronze', 'white_blue', 'carbon_red', 'stealth_black'],
            'drift': ['gold_bronze', 'midnight_purple', 'carbon_red', 'white_blue'],
            'track': ['carbon_red', 'stealth_black', 'emerald_carbon', 'white_blue'],
            'drag': ['carbon_red', 'stealth_black', 'chrome_vip'],
            'offroad': ['emerald_carbon', 'stealth_black', 'gold_bronze'],
            'rally': ['white_blue', 'emerald_carbon', 'gold_bronze', 'carbon_red'],
            'luxury': ['chrome_vip', 'stealth_black'],
            'lowrider': ['candy_gold', 'chrome_vip', 'midnight_purple'],
            'donk': ['candy_gold', 'chrome_vip', 'midnight_purple'],
            'retro': ['gold_bronze', 'chrome_vip', 'white_blue', 'carbon_red'],
            'showcar': ['midnight_purple', 'candy_gold', 'white_blue', 'carbon_red'],
            'murdered': ['stealth_black'],
            'police': ['police_bw', 'stealth_black'],
            'ratrod': ['rust_patina', 'stealth_black'],
        }
        pool_t = list(var.get('themes') or style_theme_map.get(style, list(THEMES.keys())))
        if mix and mix in style_theme_map:
            pool_t.extend(style_theme_map[mix])
        theme = ''
    shade = ''
    if coloured:            # the body's colour first (colours.py); the theme is one that has it
        if had in paint.WHERE:
            tint = paint.WHERE[had][1]
        elif is_deep and paint.COLOUR not in keep:
            shade, tint = colours.body(colour_dice, style, pool_t, known.get('body'), asked)
        else:               # a build that doesn't paint: the colour the car comes in
            zin = next((x.get('factory') for x in extra if x['id'] == paint.COLOUR), None)
            tint = paint.WHERE[zin][1] if zin in paint.WHERE else None
        shade = shade or (paint.FAMILY[tint] if tint is not None else 'grey')
        suits_it = [t for t in pool_t if shade in colours.THEME.get(t, ())]
    theme = theme or rng.choice(coloured and suits_it or pool_t)

    theme_cfg = THEMES[theme]
    extra = [x for x in extra if x['id'] not in paint.LABEL]
    if style not in paint.LOUD:
        extra = [dict(x, options=[o for o in x['options'] if not paint.glaring(o['name'])]) if paint.RIM[0].match(x['label'].lower()) or paint.RIM[1].match(x['label'].lower())
                 or paint.RIM[2].match(x['label'].lower()) else x for x in extra]
        slots = [dict(x, options=[o for o in x['options'] if re.search(r'no tint|black tint', o['name'], re.I)]) if x['slot'] == 'light_tint_front' else x for x in slots]
    painted = {}
    if coloured:
        slots, extra = ([dict(x, options=[o for o in x['options'] if not colours.wrap(o['name'])]) if x['label'].lower() == 'livery' else x for x in l] for l in (slots, extra))
        look = colours.scheme(colour_dice, shade, theme, style, taste.pairs(), asked, 'gold' if (style, kind) == ('donk', 'gold') else '')
        theme_cfg = colours.tune(theme_cfg, look)
        if is_deep and paint.COLOUR not in keep:
            painted = paint.choose(random.Random('paint/%s' % seed), style, theme_cfg, known, {}, tint)[0]
    locked_trim = theme_cfg['trim_finish'][0]

    # Combined capability flags
    allow_lift = style_cfg['allow_lift']
    allow_donk_rim = style_cfg['allow_donk_rim'] or (bool(mix_cfg) and mix_cfg['allow_donk_rim'])
    allow_livery = style_cfg['allow_livery'] or (bool(mix_cfg) and mix_cfg['allow_livery']) or is_wild
    allow_aero = style_cfg['allow_aero_extras'] or (bool(mix_cfg) and mix_cfg['allow_aero_extras'])
    allow_police = style_cfg.get('allow_police') or (bool(mix_cfg) and mix_cfg.get('allow_police'))
    allow_rust = style_cfg.get('allow_rust') or (bool(mix_cfg) and mix_cfg.get('allow_rust'))

    if not allow_police:            # a department's livery only on a police build
        civil = lambda o: not o.get('police') and not re.search(r'\bpol(ice)?\b', o['name'], re.I)
        slots, extra = ([dict(x, options=[o for o in x['options'] if civil(o)]) for x in l] for l in (slots, extra))
    if mix_cfg:
        eff_skip = set(style_cfg['skip_slots']) & set(mix_cfg['skip_slots'])
    else:
        eff_skip = set(style_cfg['skip_slots'])
    if allow_police:
        eff_skip -= {'roof_lights', 'lightbar', 'siren', 'bullbars', 'livery'}
    if allow_livery:
        eff_skip -= {'livery', 'sticker'}
    if allow_aero:
        eff_skip -= {'spoiler', 'wing', 'splitter', 'diffuser', 'skirt'}

    if not mix_cfg:
        eff_skip |= set(var.get('skip') or ())
    eff_skip |= set(led['bare']) if led else left_off
    eff_skip |= {SLOT_NAMED[k] for k in eff_skip if k in SLOT_NAMED}
    skipped = lambda *names: any(re.search(r'(?<![a-z])' + re.escape(sk), n) for sk in eff_skip for n in names)       # 'wing' is not in 'towing'

    pick = {}
    fit = {}
    notes = []

    # Pre-check if this style needs staggered front/rear height, camber, radius, width, or spacing
    kit = None
    is_staggered_ride = style_cfg['ride_f'] != style_cfg['ride_r']
    is_staggered_camber = style_cfg['camber_f'] != style_cfg['camber_r']
    is_staggered_radius = style_cfg['tyre_radius_f'] != style_cfg['tyre_radius_r']
    is_staggered_width = style_cfg['tyre_width_f'] != style_cfg['tyre_width_r']
    is_staggered_spacing = style_cfg['spacing_f'] != style_cfg['spacing_r']

    # ------------------------------------------------------------------
    # 1. Cohesive Front & Rear Bumper pairing (tag-driven, zero bash bars)
    # ------------------------------------------------------------------
    slot_by_id = {s['slot'].lower(): s for s in slots}
    bumper_family = ''
    for b_slot_id in ('bumper_f', 'bumper_r'):
        s = slot_by_id.get(b_slot_id)
        if not s:
            continue
        cands = [o for o in s['options'] if o['w'] not in (s.get('stock') or [])]
        scored = []
        for o in cands:
            sc = _score_bumper(o, style_cfg, mix_cfg=mix_cfg, target_family=bumper_family, allow_rust=allow_rust)
            if sc > 0:
                scored.append((sc, o))
        if scored:
            scored.sort(key=lambda x: x[0], reverse=True)
            top_sc = scored[0][0]
            pool = [o for sc, o in scored if sc >= top_sc - 20][:4]
            chosen = rng.choice(pool)
            pick[s['slot']] = chosen['w']
            if not bumper_family:
                bumper_family = _bumper_family(chosen['name'])

    # ------------------------------------------------------------------
    # 2. All Mod Shop Slots — Strict Real-World Fitment Rules
    # ------------------------------------------------------------------
    base_prob = 0.96 if is_wild else (min(0.95, style_cfg['mod_prob'] + 0.08) if is_deep else style_cfg['mod_prob'])
    for s in slots:
        slot_id = s['slot'].lower()
        label = (s.get('label') or slot_id).lower()
        if slot_id in ('bumper_f', 'bumper_r'):
            continue

        if any(sk in slot_id or sk in label for sk in NEVER_RANDOM_SLOTS):
            continue
        if ('siren' in slot_id or 'siren' in label) and not allow_police:
            continue
        if ('wear' in slot_id or 'wear' in label) and not allow_rust:
            continue
        if skipped(slot_id, label):
            continue
        if (slot_id == 'livery' or 'livery' in slot_id) and not allow_livery:
            continue

        opts = [o for o in s['options'] if o['w'] not in (s.get('stock') or []) and _is_globally_safe(o, allow_rust)]
        if not opts:
            continue

        # --- Explicit Real-World Fitment Slots in Mod Shop ---
        # A. Camber (Front / Rear / Combined)
        if 'camber' in slot_id or 'camber' in label:
            if 'front' in slot_id or 'front' in label:
                lo, hi = style_cfg['camber_f']
            elif 'rear' in slot_id or 'rear' in label:
                lo, hi = style_cfg['camber_r']
            else:
                if is_staggered_camber:
                    continue  # Let front/rear handle staggered drift/track camber!
                lo, hi = style_cfg['camber_f']
            if hi > 0:
                chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                if chosen:
                    pick[s['slot']] = chosen['w']
            continue  # When camber is 0° (e.g. JDM Street, Drag, Off-Road, Lowrider), keep 0° stock!

        # B. Suspension / Ride Height (Front / Rear / Combined)
        if 'suspension' in slot_id or 'ride height' in label:
            if 'front' in slot_id or 'front' in label:
                if not is_staggered_ride:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['ride_f'], rng)
            elif 'rear' in slot_id or 'rear' in label:
                if not is_staggered_ride:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['ride_r'], rng)
            else:
                if allow_lift:
                    lift_opts = [o for o in opts if 'lift' in o['name'].lower() or 'off-road' in o['name'].lower() or 'donk' in o['name'].lower()]
                    chosen = rng.choice(lift_opts) if lift_opts else _pick_by_numeric_range(opts, *style_cfg['ride_f'], rng)
                else:
                    chosen = _pick_by_numeric_range(opts, *style_cfg['ride_f'], rng)
                    if not chosen:
                        low_opts = [o for o in opts if 'lift' not in o['name'].lower() and 'off-road' not in o['name'].lower()]
                        chosen = _weighted_pick(low_opts, style_cfg, theme_cfg, rng, label, 'performance', locked_trim, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
            if chosen:
                pick[s['slot']] = chosen['w']
            continue

        # C. Rim Size (Mod Shop wheel_rim_size)
        if 'wheel_rim_size' in slot_id and rng.random() > SIZED.get(style, 1):
            continue
        if 'wheel_rim_size' in slot_id:
            if slot_id == 'wheel_rim_size':
                if allow_donk_rim:
                    # inches first; the 1.15-1.65x range is only for rims sold by scale
                    chosen = _pick_rim_size([o for o in opts if 'sizing:' in o['name'].lower()], style_cfg, rng) or \
                        _pick_by_numeric_range([o for o in opts if 'sizing:' not in o['name'].lower()], 1.15, 1.65, rng)
                else:
                    chosen = _pick_rim_size(opts, style_cfg, rng)
                if chosen:
                    pick[s['slot']] = chosen['w']
            continue

        # D. Wheel Size / Tyre Radius (Mod Shop wheel_size)
        if 'wheel_size' in slot_id:
            if slot_id == 'wheel_size_front':
                if not is_staggered_radius:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_radius_f'], rng)
            elif slot_id == 'wheel_size_rear':
                if not is_staggered_radius:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_radius_r'], rng)
            elif slot_id == 'wheel_size':
                if is_staggered_radius:
                    continue
                lo, hi = style_cfg['tyre_radius_f']
                if abs(lo) > 1e-4 or abs(hi) > 1e-4:
                    chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                else:
                    chosen = None
            else:
                chosen = None
            if chosen:
                pick[s['slot']] = chosen['w']
            continue

        # E. Wheel Width (Mod Shop wheel_width)
        if 'wheel_width' in slot_id:
            if slot_id == 'wheel_width_front':
                if not is_staggered_width:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_width_f'], rng)
            elif slot_id == 'wheel_width_rear':
                if not is_staggered_width:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_width_r'], rng)
            elif slot_id == 'wheel_width':
                if is_staggered_width:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_width_f'], rng)
            else:
                chosen = None
            if chosen:
                pick[s['slot']] = chosen['w']
            continue

        # F. Track Width / Spacer (Mod Shop wheel_spacing)
        if 'wheel_spacing' in slot_id:
            if slot_id == 'wheel_spacing_front':
                if not is_staggered_spacing:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_f'], rng)
            elif slot_id == 'wheel_spacing_rear':
                if not is_staggered_spacing:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_r'], rng)
            elif slot_id == 'wheel_spacing':
                if is_staggered_spacing:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_f'], rng)
            else:
                chosen = None
            if chosen:
                pick[s['slot']] = chosen['w']
            continue

        # G. Rim Offset (Mod Shop wheel_rim_offset)
        if 'wheel_rim_offset' in slot_id:
            if slot_id == 'wheel_rim_offset':
                lo, hi = style_cfg['rim_offset']
                if abs(lo) > 1e-4 or abs(hi) > 1e-4:
                    chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                    if chosen:
                        pick[s['slot']] = chosen['w']
            continue

        # H. Race Prep (Donk Setup)
        if slot_id == 'race_prep':
            if allow_donk_rim:
                donk_opts = [o for o in opts if 'donk' in o['name'].lower()]
                if donk_opts:
                    pick[s['slot']] = rng.choice(donk_opts)['w']
            continue

        # --- General Mod Shop Parts ---
        is_key = any(k in slot_id or k in label for k in (
            'engine', 'turbo', 'trans', 'brake', 'exhaust', 'intake', 'armour', 'armor',
            'wheel', 'rim', 'tyre', 'tire', 'paint', 'livery', 'spoiler', 'hood', 'skirt', 'grille', 'light', 'siren',
        ))
        prob = 0.97 if is_key else base_prob
        if rng.random() > prob:
            continue

        if slot_id in lending.ON_ROOF:
            continue
        chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, label, slot_id, locked_trim, min_score=8, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
        if chosen:
            pick[s['slot']] = chosen['w']

    # ------------------------------------------------------------------
    # 3. Deep Details (details/*.json) + JSON Model Parts (mode in full/wild)
    # ------------------------------------------------------------------
    if is_deep and extra:
        detail_only = [c for c in extra if c.get('source') != 'json']
        json_only = [c for c in extra if c.get('source') == 'json']
        by_label = {c['label'].lower(): c for c in detail_only}
        has_front_rear_susp = ('suspension front' in by_label and 'suspension rear' in by_label)
        has_front_rear_rad = ('for front wheel radius adjustments' in by_label and 'for rear wheel radius adjustments' in by_label)
        has_front_rear_wid = ('for front wheel width adjustments' in by_label and 'for rear wheel width adjustments' in by_label)
        has_front_rear_spc = ('for front wheel spacing adjustment' in by_label and 'for rear wheel spacing adjustment' in by_label)

        for c in detail_only:
            cl = c['label'].lower()
            rg = (c.get('raw_group') or '').lower()
            if any(sk in cl for sk in NEVER_RANDOM_SLOTS):
                continue
            if ('siren' in cl or 'emergency' in cl) and not allow_police:
                continue
            if ('wear' in cl or 'rust' in cl) and not allow_rust:
                continue
            if skipped(cl):
                continue
            if ('livery' in cl or 'decal' in cl) and not allow_livery:
                continue
            if any(k in cl for k in ('front doors', 'rear doors')):
                continue
            if cl in ('seat right front', 'right fender'):
                continue

            opts = [o for o in c['options'] if o['w'] != c.get('factory') and _is_globally_safe(o, allow_rust)]
            if not opts:
                continue

            # --- 1. Suspension Kits ---
            if cl == 'suspension kits':
                whole, packs = rules.kits(ruled, prof, opts, inches)
                pool = [p for p in (whole, packs) if p]
                if pool and rng.random() < (0 if led and led['stance'] else taste.kit_chance(rules.rule(ruled)['susp_prob'], known)):
                    kit = rng.choice(rng.choice(pool))
                    fit[c['id']] = kit['w']
                continue

            # --- 2. Ride Height (Split Front/Rear for Raked Stance, or Combined for Flat) ---
            if cl == 'suspension' and any('ride height' in o['name'].lower() for o in opts):
                if is_staggered_ride and has_front_rear_susp:
                    continue  # Use separate front/rear for Drag & Rat Rod raked stance!
                chosen = _pick_by_numeric_range(opts, *style_cfg['ride_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'suspension front':
                if not is_staggered_ride and 'suspension' in by_label:      # one list for both axles does it
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['ride_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'suspension rear':
                if not is_staggered_ride and 'suspension' in by_label:      # one list for both axles does it
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['ride_r'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            # --- 3. Camber (Split Front & Rear by Real-World Physics!) ---
            if 'camber' in cl:
                if 'front' not in cl and 'rear' not in cl and 'for front axle camber adjustments' in by_label:
                    continue        # each axle has its own list
                is_front_cb = 'front' in cl
                lo, hi = style_cfg['camber_f'] if is_front_cb else style_cfg['camber_r']
                if hi <= 0:
                    # Explicitly keep 0° (upright) for JDM Street, Drag, Off-Road, Lowrider, Donk, Retro, VIP, Police, Rat Rod!
                    continue
                chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            # --- 4. Rim Size (All styles get authentic rim diameter!) ---
            if cl == 'for rim size adjustments':
                chosen = _pick_rim_size(opts, style_cfg, rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl in ('for front rim size adjustments', 'for rear rim size adjustments'):
                continue  # Keep front & rear rim diameter matched via combined slot

            # --- 5. Tire Radius / Overall Wheel Diameter (Split Front/Rear for Drag & Rat Rod!) ---
            if cl == 'for wheel radius and width adjustments':
                if is_staggered_radius and has_front_rear_rad:
                    continue
                lo, hi = style_cfg['tyre_radius_f']
                if abs(lo) > 1e-4 or abs(hi) > 1e-4:
                    chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                    if chosen:
                        fit[c['id']] = chosen['w']
                continue
            if cl == 'for front wheel radius adjustments':
                if not is_staggered_radius:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_radius_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'for rear wheel radius adjustments':
                if not is_staggered_radius:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_radius_r'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            # --- 6. Wheel / Tire Width (Split Front/Rear for Drag/Track/Rat Rod, or Combined) ---
            if cl == 'width of the wheel':
                if is_staggered_width and has_front_rear_wid:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_width_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'for front wheel width adjustments':
                if not is_staggered_width:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['tyre_width_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'for rear wheel width adjustments':
                if not is_staggered_width:
                    continue
                # Avoid combined options in rear slot
                rear_only = [o for o in opts if 'front' not in o['name'].lower()]
                chosen = _pick_by_numeric_range(rear_only or opts, *style_cfg['tyre_width_r'], rng) or \
                    _pick_by_numeric_range(opts, *style_cfg['tyre_width_r'], random.Random('rear/%s' % seed))
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            # --- 7. Spacer / Track Width (Split Front/Rear for Drift/Drag/Rat Rod, Tucked for Lowrider!) ---
            if cl == 'for spacing adjustments':
                if is_staggered_spacing and has_front_rear_spc:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'for front wheel spacing adjustment':
                if not is_staggered_spacing:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_f'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue
            if cl == 'for rear wheel spacing adjustment':
                if not is_staggered_spacing:
                    continue
                chosen = _pick_by_numeric_range(opts, *style_cfg['spacing_r'], rng)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            # --- 8. Rim Center Offset (Deep Dish) ---
            if 'offset for the rim center' in cl or 'rim center position' in cl:
                if not (style == 'showcar' or style == 'drift' and kind == 'show' or style in paint.LOUD):       # a rim pushed out of its tyre is a show car's
                    continue
                lo, hi = style_cfg['rim_offset']
                if abs(lo) > 1e-4 or abs(hi) > 1e-4:
                    chosen = _pick_by_numeric_range(opts, lo, hi, rng)
                    if chosen:
                        fit[c['id']] = chosen['w']
                continue

            if cl == 'steering angle':      # a drift car turns its wheels further
                if style == 'drift':
                    fit[c['id']] = opts[-1]['w']
                continue

            # --- Synced Seats & Fenders ---
            if cl == 'seat left front':
                if rng.random() <= (0.90 if is_wild else 0.78):
                    chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, rg, locked_trim, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
                    if chosen:
                        fit[c['id']] = chosen['w']
                        sig = _seat_signature(chosen['name'])
                        rc = by_label.get('seat right front')
                        if rc:
                            match_r = next((o for o in rc['options'] if _seat_signature(o['name']) == sig), None)
                            if match_r and match_r['w'] != rc.get('factory'):
                                fit[rc['id']] = match_r['w']
                continue

            if cl == 'left fender':
                if rng.random() <= (0.85 if is_wild else 0.65):
                    chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, rg, locked_trim, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
                    if chosen:
                        fit[c['id']] = chosen['w']
                        rc = by_label.get('right fender')
                        if rc:
                            match_r = next((o for o in rc['options'] if o['name'] == chosen['name']), None)
                            if match_r and match_r['w'] != rc.get('factory'):
                                fit[rc['id']] = match_r['w']
                continue

            if cl in ('splitter', 'diffuser', 'front bumper canards'):
                if not allow_aero:
                    continue
                chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, rg, locked_trim, min_score=8, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            if 'respray' in cl:
                chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, rg, locked_trim, min_score=60, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
                if chosen:
                    fit[c['id']] = chosen['w']
                continue

            d_prob = 0.90 if is_wild else 0.78
            if rng.random() > d_prob:
                continue

            chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, rg, locked_trim, min_score=10, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
            if chosen:
                fit[c['id']] = chosen['w']

        # 3B. Deep JSON Model Parts (vehicle-parts.json)
        JSON_TUNABLE_ALLOW = (
            'json_wheels', 'json_livery', 'json_lights', 'json_roof', 'json_hood',
            'json_spoiler', 'json_exhaust', 'json_skirts', 'json_fenders',
            'json_front_bumper', 'json_rear_bumper', 'json_brakes', 'json_tyres',
            'json_styling', 'json_body_other',
        )
        for c in json_only:
            cid = (c.get('id') or '').lower()
            cl = (c.get('label') or cid).lower()
            if not any(cid.startswith(p) for p in JSON_TUNABLE_ALLOW):
                continue
            if cid == 'json_livery' and (not allow_livery or 'livery' in pick):       # one livery on a car
                continue
            if cid in ('json_spoiler', 'json_skirts') and not allow_aero and not is_wild:
                continue
            if cid == 'json_front_bumper' and 'bumper_f' in pick and not is_wild:
                continue
            if cid == 'json_rear_bumper' and 'bumper_r' in pick and not is_wild:
                continue

            opts = [o for o in c['options'] if o['w'] != c.get('factory') and _is_globally_safe(o, allow_rust)]
            if not opts:
                continue

            min_sc = 50 if is_wild else 75
            j_prob = 0.85 if is_wild else 0.65
            if rng.random() > j_prob:
                continue
            chosen = _weighted_pick(opts, style_cfg, theme_cfg, rng, cl, cid, locked_trim, min_score=min_sc, mix_cfg=mix_cfg, is_wild=is_wild, real=real, like=like)
            if chosen:
                fit[c['id']] = chosen['w']

    if kit:
        _drop_what_the_kit_sets(kit, slots, extra, pick, fit)

    palette.unify(slots, extra, pick, fit, style, rng, have)

    swap = {}
    if lender is not None and borrow in lending.LIMIT:
        for level_style in (ruled, mix):
            if level_style and not swap:
                swap = lending.choose(lender, model_name, level_style, [x for x in slots if not any(b in x['slot'] for b in (led['bare'] if led else left_off))], pick, rng, borrow, set(keep), ok=lambda o: _is_globally_safe(o, allow_rust))
            if level_style and not swap and left_off and not led:       # borrowing was asked for: better a part players rarely fit than none
                swap = lending.choose(lender, model_name, level_style, slots, pick, rng, borrow, set(keep), ok=lambda o: _is_globally_safe(o, allow_rust))
        for slot in swap:
            pick.pop(slot, None)
            other = lending.NEEDS_STOCK.get(slot)
            if other:
                pick.pop(other, None)
            if slot in lending.ON_ROOF:
                for x in lending.ON_ROOF - {slot}:
                    pick.pop(x, None)
        if swap:        # a whole body kit would sit on top of the lent parts
            for c in extra:
                if c['label'].lower() == 'body kit' and c['id'] not in keep:
                    fit.pop(c['id'], None)

    wide = wide_body(extra, style, kind, seed, borrow) if is_deep else None
    if wide and wide[0] not in keep:
        _wear(wide, slots, extra, pick, fit, swap, set(keep))

    if style == 'drag' and is_deep and chute and chute['id'] not in keep:      # a drag car brakes with a chute: its own, or a muscle car's
        can = chute['options'] if chute.get('source') != 'lent' else \
            [o for o in chute['options'] if lender is not None and borrow in lending.LIMIT and lender.chute_sits(model_name, o)]
        if can and chute['id'] not in fit:
            fit[chute['id']] = rng.choice(can)['w']

    plate = make_plate(model_name, style, rng, mix_key=mix)
    warnings, codes = [], []         # codes: the page words these itself, in its own language
    if not rules.suits(style, prof):
        codes.append('odd')
        warnings.append(f"Style {style_cfg['label']} không hợp loại xe này ({prof['class']}) ngoài đời thật: vẫn tạo được, nhưng sẽ trông lạ.")
    if model_name.lower() in CRASH_WARN_MODELS:
        codes.append('crash')
        warnings.append('Xe nằm trong danh sách cần lưu ý ScooterBrothers trên PS5: nhớ backup save trước khi import.')
    if swap or wide and wide[2]:
        codes.append('lent')
    if is_deep and fit:
        codes.append('swap')
        warnings.append('Chế độ Sâu/Cực Sâu có dùng PART SWAP (mmSwaps): nên test 1 xe trước trên PS5.')

    kind_label = var.get('name') or ''
    style_summary = f"{style_cfg['label']} × {mix_cfg['label']}" if mix_cfg else style_cfg['label']
    gone = set()
    if is_deep and not is_wild and not mix and not led and style != 'police':        # fewer parts, as on players' cars; wild builds keep them all
        safe = set(keep) | set(liked) | set(var.get('wants') or {}) | ({'body kit'} if wide or kind == 'wide' else set())
        gone = restraint.trim(style, seed, slots, extra, pick, fit, safe)
    if 'livery' in pick or 'livery' in swap:         # one livery on a car
        fit.pop('46268fee', None)
    if style != 'drag':
        fit.pop('11e06ead', None)
    if 'f58f0e57' in fit or '011a656d' in fit:
        fit.pop('70cc453c', None)
    if not lending.ON_ROOF & (set(pick) | set(swap) | set(keep)):
        dice = random.Random('roof/%s' % seed)
        for slot, names in lending.wishes(ruled).items():
            own = [o for o in (slot_by_id.get(slot) or {'options': ()})['options'] if slot in lending.ON_ROOF and slot not in eff_skip and rules.rank(o['name'], names) is not None and _is_globally_safe(o, allow_rust)]
            if own and dice.random() < 0.8:
                pick[slot] = dice.choice(own)['w']
                break
    if is_deep:
        paint.tidy(extra, fit, keep, have)
    if coloured:
        colours.settle(slots, extra, pick, fit, look, set(keep), style in paint.LOUD)
        colours.panels(slots, extra, pick, fit, look, style, set(keep))
        palette.unify(slots, extra, pick, fit, style, colour_dice, have)          # what was changed takes the kinds the car has
        if is_deep:
            colours.glow(extra, fit, look, style, set(keep))
        colours.echo(slots, extra, pick, fit, look, set(keep) | gone)
        colours.show(colour_dice, slots, extra, pick, fit, look, style, set(keep))
        if gone and look['accent'] and colours.seen(slots, extra, pick, fit, look) < 2:       # alone it would look like a leftover
            colours.echo(slots, extra, pick, fit, look, set(keep))
        gold = {colours.CALIPER: pick[colours.CALIPER]} if look['accent'] == 'gold' and colours.CALIPER in pick else {}
        palette.unify(slots, extra, pick, fit, style, colour_dice, {**gold, **(have or {})})          # the calipers come in one gold: the rest takes it
        if is_deep:
            colours.seats(extra, fit, look, set(keep))
    fit.update({k: w for k, w in painted.items() if k not in keep})
    _give_way(every, pick, fit, swap, set(keep), have or {})
    mode_label = 'Cực Sâu / Đặc Biệt' if is_wild else ('Sâu (Full + Fitment thực tế)' if is_deep else 'An toàn (Chỉ Mod shop)')
    notes.append(f"Style: {style_summary}" + (f" · {kind_label}" if kind_label else ''))
    notes.append(f"Tone màu: {theme_cfg['label'] if not coloured or shade in colours.THEME.get(theme, ()) else 'Theo màu xe'}")
    notes.append(f"Chế độ: {mode_label}")
    notes.append(f"Độ {len(pick)} mục Mod + {len(fit)} chi tiết sâu")
    notes.append(f"Seed: {seed}")

    return {
        'ok': True,
        'model': model_name,
        'plate': plate,
        'set': pick,
        'fit': fit,
        'swap': swap,
        'style': style,
        'mix_style': mix or 'none',
        'kind': kind,
        'like': {'model': led['model'], 'style': style, 'kind': led.get('kind') or ''} if led else None,
        'theme': theme,
        'suits': not coloured or shade in colours.THEME.get(theme, ()),       # whether the body has a colour of the theme
        'colour': paint.name(tint) if painted else '',
        'harmony': {k: look[k] for k in ('rule', 'body', 'accent', 'rims')} if coloured else None,
        'mode': mode,
        'seed': seed,
        'summary': ' · '.join(notes),
        'warnings': warnings,
        'codes': codes,
    }
