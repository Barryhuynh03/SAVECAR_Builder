# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Photos of the game's police cars, to see a livery before using it: the 3D files hold no police liveries.

They are shown from GTA Wiki (gta.wiki), with a link, and not copied. A photo is of a car of that department; a department with
several liveries on one model may look a little different.
"""
SITE = 'https://gta.wiki/'
PAGES = {'vcpd': 'Vice_City_Police_Department', 'vbpd': 'Vice_Beach_Police_Department', 'vdpd': 'Vice-Dale_Police_Department', 'belville': 'Belville_Police_Department',
         'capri': 'Capri_Police_Department', 'waning': 'Waning_Sands_Police_Department', 'ambrosia': 'Ambrosia_Police_Department', 'watson': 'Watson_Bay_Police_Department',
         'keylento': 'Key_Lento_Police_Department', 'gellhorn': 'Port_Gellhorn_Police_Department', 'hamlet': 'Hamlet_Police_Department', 'lhp': 'Leonida_Highway_Patrol',
         'leonard': "Leonard_County_Sheriff%27s_Office", 'lummox': "Lummox_County_Sheriff%27s_Office", 'mariana': "Mariana_County_Sheriff%27s_Office",
         'kelly': "Kelly_County_Sheriff%27s_Office", 'wildlife': 'Wildlife_Conservation_Department', 'coastguard': 'National_Coast_Guard', 'noose': 'National_Office_of_Security_Enforcement'}
# (model, department): the file on the site
FILES = {('buffalo6', 'vcpd'): 'PoliceBuffalo2019-GTAVI-FrontQuarter.png', ('buffalo6', 'lhp'): 'PoliceBuffalo2019-GTAVI-FrontQuarter-LHP.png',
         ('buffalo6', 'vdpd'): 'Police19Buffalo-GTAVI-VDPD.jpg', ('lowline', 'vcpd'): 'PoliceLowline-GTAVI-FrontQuarter.png',
         ('montagne', 'vcpd'): 'PoliceMontagne-GTAVI-FrontQuarter.png', ('montagne', 'lhp'): 'PoliceMontagne-GTAVI-LHP.png', ('montagne', 'vdpd'): 'PoliceMontagne-GTAVI-VDPD.jpg',
         ('stanierg2', 'vcpd'): 'PoliceStanierG2-GTAVI-FrontQuarter.png', ('bison1800', 'vdpd'): 'PoliceBison1800-GTAVI-FrontQuarter.png',
         ('granger', 'vdpd'): 'PoliceGranger-GTAVI-FrontQuarter-VDPD.png', ('landstalker2', 'vdpd'): 'PoliceLandstalkerXL-GTAVI-FrontQuarter-VDPD-TRT1.png',
         ('riot', 'vdpd'): 'PoliceRiot-GTAVI-FrontQuarter.png'}


def of(model, departments):
    """{'pic', 'page'} of a livery: its photo when the site is known to have one, and the page of its department."""
    for d in departments:
        f = FILES.get((model, d))
        if f:
            return {'pic': SITE + 'images/thumb/%s/200px-%s' % (f, f), 'page': SITE + 'w/' + PAGES[d]}
    return next(({'page': SITE + 'w/' + PAGES[d]} for d in departments if d in PAGES), {})
