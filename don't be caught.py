import pyxel, csv
from random import randint

point_de_spawn = []
ninja={'x': 65, 'y':60, 'dx':0, 'dy':0, 'action':'sol', 'futur':None, 'died': True}
spawn = 0
liste_chute = []
mort = False
points_spawn_vaisseau = []
vie = 3
etape = 1
# taille de la fenetre 128x128 pixels
# ne pas modifier
pyxel.init(128, 128, title="Don't be caught")
pyxel.load("texture.pyxres")
IMPULSION_SAUT = 7
VITESSE_HORIZONTALE = 2
editing = False

# position initiale du vaisseau
# (origine des positions : coin haut gauche)
vaisseau = {'x': 65, 'y':60, 'dx':0, 'dy':0, 'action':'tombe', 'futur':None}

def load_map(file):
    """Va chercher un fichier csv pour le charger dans un tableau - Sacha"""
    map = []
    with open(file, encoding='utf8') as fichierCSV:
        lecture = csv.reader(fichierCSV, delimiter=';')
        for ligne in lecture:
            map.append(ligne)
    return map

zone = load_map('map.csv')


def choix_deplacement(mobile):
    """ Enregistre la demande de l'utilisateur (déplacement horizontal et saut) - Barraud"""
    if pyxel.btn(pyxel.KEY_RIGHT):
        mobile['dx'] = VITESSE_HORIZONTALE
    elif pyxel.btn(pyxel.KEY_LEFT):
        mobile['dx'] = -VITESSE_HORIZONTALE
    else :
        mobile['dx'] = 0
    if pyxel.btn(pyxel.KEY_UP):
        mobile['futur'] = 'saute'
    else :
        mobile['futur'] = None

def deplacement(mobile, liste):
    """ Déplace le mobile en considérant les collisions possibles
    et renvoie la liste des collisions  - Barraud"""
    # Recherche de la position de colision par dichotomie
    tape_liste = []
    if not(mobile['dx'] == mobile['dy'] == 0) :
        d_max = max(abs(mobile['dx']), abs(mobile['dy']))
        i_x = i_y = 0
        tape_liste = []
        stop = False
        while i_x<d_max and i_y<d_max and not stop:
            d_liste = plateforme_collision(round(mobile['x']+mobile['dx']*(i_x+1)/d_max), round(mobile['y']+mobile['dy']*(i_y+1)/d_max),liste)
            h_liste = plateforme_collision(round(mobile['x']+mobile['dx']*(i_x+1)/d_max), round(mobile['y']+mobile['dy']*(i_y)/d_max),liste)
            v_liste = plateforme_collision(round(mobile['x']+mobile['dx']*(i_x)/d_max), round(mobile['y']+mobile['dy']*(i_y+1)/d_max),liste)
            if len(d_liste)==0:
                i_x = i_x + 1
                i_y = i_y + 1
            elif len(v_liste)==0:
                i_y = i_y + 1
            elif len(h_liste)==0:
                i_x = i_x + 1
            else:
                stop = True
            if tape_liste == []:
                tape_liste = d_liste
        mobile['x'] = round(mobile['x']+mobile['dx']*i_x/d_max)
        mobile['y'] = round(mobile['y']+mobile['dy']*i_y/d_max)
    return tape_liste

def tombe(mobile,liste):
    """ Met à jour la vitesse de chutte et renvoie la liste
    des collisions éventuellment détectées - Barraud"""
    tape_liste = plateforme_collision(mobile['x'], mobile['y']+1,liste)
    if len(tape_liste)>0 :
        mobile['dy'] = 0
        mobile['action'] = 'sol'
        au_sol(mobile,liste)
    else :
        mobile['dy'] = min(mobile['dy']+1,7)
    return tape_liste
        
def saute(mobile,liste):
    """ Met à jour la vitesse du saut  et renvoie la liste
    des collisions éventuellment détectées - Barraud"""
    tape_liste = plateforme_collision(mobile['x'], mobile['y']-1,liste)
    if len(tape_liste)>0 :
        mobile['dy']=0
        tombe(mobile,liste)
    else :
        mobile['dy'] = mobile['dy']+1
        if mobile['dy']>=0:
            mobile['dy']=0
            mobile['action'] = 'tombe'
    return tape_liste

def au_sol(mobile,liste):
    """ met à jour la vitesse verticale et l'action en cas
    de chutte ou de demande de saut - Barraud"""
    mobile['action']='sol'
    mobile['dy'] = 0
    if len(plateforme_collision(mobile['x'], mobile['y']+1,liste))==0:
        mobile['action'] = 'tombe'
        mobile['dy'] = 1
    elif mobile['futur']=='saute':
        mobile['action'] = 'saute'
        mobile['dy'] = -IMPULSION_SAUT

def action_update(mobile,liste):
    """ Met à jour la vitesse et l'action verticale et renvoie la liste
    des collisions éventuellment détectées - Barraud"""
    tape_liste = []
    if mobile['action'] == 'tombe':
        tape_liste = tombe(mobile,liste)
    elif mobile['action'] == 'sol':
        au_sol(mobile,liste)
    elif mobile['action'] == 'saute':
        tape_liste = saute(mobile,liste)
    return tape_liste

def plateforme_collision(x, y, liste):
    """Renvoie la liste des plateformes an collision avec la zone en x, y - Barraud"""
    liste_collision = []
    for p in liste:
        for coin in [(x,y),(x+7,y),(x+7,y+7),(x,y+7)]:
            if p[0]<=coin[0]<p[0]+8 and p[1]<=coin[1]<p[1]+8:
                liste_collision.append(p)
    return liste_collision

def environ(mobile):
    #global i1, j1, i2, j2
    if mobile['dy']>=0:
        i1 = (mobile['y'])//8
        i2 = (mobile['y']+mobile['dy']+7)//8
    else :
        i1 = (mobile['y']+mobile['dy'])//8
        i2 = (mobile['y']+7)//8
    if mobile['action']=='sol':
        i2 = i2+1
    if mobile['dx']>=0:
        j1 = (mobile['x'])//8
        j2 = (mobile['x']+mobile['dx']+7)//8
    else :
        j1 = (mobile['x']+mobile['dx'])//8
        j2 = (mobile['x']+7)//8
    plateforme_liste = []
    for i in range(i1,i2+1):
        for j in range(j1,j2+1):
             if len(zone) > i:
                if len(zone[i]) > i:
                    if zone[i][j] == '1':
                        plateforme_liste.append((j*8,i*8,15))
    return plateforme_liste 

def terrain_limit_left():
    """definie la limite gauche du terrain - Sacha"""
    return vaisseau['x']<64
def terrain_limit_right():
    """definie la limite droite du terrain - Sacha"""
    return vaisseau['x']>(len(zone[0])-8)*8

def get_mouse():
    """récupère les coordonnées du pointeur en fonction du déplacement du joueur,
    converti ces coordonnées en coordonnées de map - Sacha"""
    mouse_coord=[pyxel.mouse_x//8, pyxel.mouse_y//8]
    if terrain_limit_left():
        mouse_coord = [pyxel.mouse_x//8, pyxel.mouse_y//8]
    elif terrain_limit_right():
        mouse_coord[0] += len(zone[0])-16
    else:
        mouse_coord[0] += (vaisseau['x']//8)-8
    return mouse_coord

def update_editing():
    """Permet de poser/retirer des blocs et lancer la sauvegarde de la map
    en fonction des commandes utilisées - Sacha"""
    if editing:
        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT, hold=True):
            zone[get_mouse()[1]][get_mouse()[0]] = '1'
        elif pyxel.btnp(pyxel.MOUSE_BUTTON_RIGHT, hold=True):
            zone[get_mouse()[1]][get_mouse()[0]] = '0'
        if pyxel.btnp(pyxel.KEY_S, hold=True):
            save_CSV('map.csv', zone)


def show_editing():
    """Affiche la souris et les textes du mode edition - Sacha"""
    if editing:
        pyxel.text(78, 2, "MODE EDITION", 8)
        pyxel.mouse(visible=True)
        pyxel.text(2,2,str(get_mouse()),15)
    else: 
        pyxel.mouse(visible=False)


def save_CSV(file, map):
    """Sauvegarde la map dans un fichier CSV - Sacha"""
    with open(file, encoding='utf-8', mode='w', newline='') as fichierCSV:
        print('saving')
        ecriture = csv.writer(fichierCSV, delimiter=';')
        for ligne in map:
            ecriture.writerow(ligne)


# PARTIE MAIWEN

def detection_zone(type_num, liste):
    """Permet de savoir ou sont des points precis sur la map de l'écran par Maiwen"""
    # point_de_spawn = []
    for i in range(len(zone)): # i = numéro de ligne
        for j in range(len(zone[i])): # j = numéro de colone
            if zone[i][j] == type_num: 
                liste.append({'x':j*8, 'y':i*8 })

def choix_en_fonction(lettre : str, liste_spawn : list) -> list:
    """Permet de choisir le point de spawn en fonction de x ou y par Maiwen"""
    spawn = liste_spawn[0]
    dist_spawn_vaisseau = abs(spawn[lettre]-vaisseau[lettre])
    for test_spawn in liste_spawn:
        dist = abs(test_spawn[lettre]-vaisseau[lettre])
        if dist < dist_spawn_vaisseau:
            spawn = test_spawn
        elif dist == dist_spawn_vaisseau:
            choix = randint(0, 1) #essayer de trouver une autre solution parce que ca fait tout plus lent
            if choix == 0:
                spawn = test_spawn
    return spawn

def choix_spawn(liste_spawn, vaisseau):
    """Permet de trouver le point de spawn le plus proche du joueur par Maiwen"""
     #print(len(point_de_spawn))
    spawn = liste_spawn[0]
    if len(liste_spawn) > 1:
        #S'occupe de voir qui est le plus proche en fonction de x
        spawn_1 = choix_en_fonction('x', liste_spawn)
        spawn_2 = choix_en_fonction('y', liste_spawn)
        spawn = spawn_1
        '''
        if spawn_2['y']*8 == vaisseau['y']:
            if spawn_1['x']*8 - vaisseau['x'] < 40 and spawn_1['x']*8 - vaisseau['x'] > -40:
                #Peut etre augmenter la valeur histoire que ce soit plus comprhensible et plus intelligent
                #Je pense que le code ne rentre pas dans cette condition mais ca marche et ca suit mes conditions
                spawn = spawn_2
        else:
            spawn = spawn_1
        '''
    return spawn

#print(spawn)

def spawner(mob):
    """Permet de spawner en fonction de la ou est le point de spawn par Maiwen"""
    #A compléter, faire en sorte que le ninja spawn à un autre endroit quand celui-ci n'est plus dans l'écran...
    mob['x'] = spawn['x']
    mob['y'] = spawn['y']

def choix_deplacement_IA(mobile):
    """ Enregistre la demande de l'utilisateur (déplacement horizontal et saut ) par Maiwen"""
    #spawn = spawner(spawn, zone)
    if mobile['action'] == 'tombe' or abs(mobile['x']-vaisseau['x'])>10*8:
        spawner(mobile)
    if mobile['x']<vaisseau['x']:
        mobile['dx'] = VITESSE_HORIZONTALE//2
    elif mobile['x']>vaisseau['x']:
        mobile['dx'] = -VITESSE_HORIZONTALE//2
    else:
        mobile['dx'] = 0

def died(mort):
    """Permet de savoir quand le personnage est mort par Dylan"""
    if vie == 0:
        mort = True 
    return mort
    
def tomber():
    """Permet de savoir quand le personnage tombe par Dylan"""
    tomber = False
    if vaisseau['y'] > 120:
        if vaisseau != 0:
            tomber= True
    return tomber
    
def back_alive(liste, entre_vie):
    """Permet de faire respawn le personnage à des points bien precis par Maiwen"""
    if entre_vie == True:
        detection_zone('3', liste)
        spawn = choix_en_fonction('x', liste)
        vaisseau['x'] = spawn['x']
        vaisseau['y'] = spawn['y']

def ninja_touche(attaquant, proie):
    """Permet de savoir si le vaisseau et le ninja se sont touchés par Maiwen"""
    toucher = False
    # print(proie['x'], proie['y'], "proie")
    # print(attaquant['x'], attaquant['y'], "attaquant")
    if attaquant['x'] == proie['x']:
        if attaquant['y'] == proie['y']:
            toucher = True
    # print(toucher)
    return toucher

def mise_a_jour_vie(vie, attaquant, proie):
    """Permet de mettre à jour les vies par Maiwen"""
    ninja = ninja_touche(attaquant, proie)
    tombe_mnt = tomber()
    entre_vie = False
    if ninja == True:
        vie -= 1
        entre_vie = True
        animation_vie(etape)
    elif tombe_mnt:
        vie -= 1
        entre_vie = True
        animation_vie(etape)
    return (vie, entre_vie)



def update_mobile(mob,choix_d):
    """Permet d'actualiser le deplacement d'un objet par Maiwen"""
    choix_d(mob)
    zone_mob = environ(mob)
    if zone_mob == []:
        mob['x']=mob['x']+mob['dx']
        #print(mob['dx'])
        mob['y']=mob['y']+mob['dy']
        
    else :
        collisions_deplacement = deplacement(mob, zone_mob)
    collisions_action = action_update(mob, zone_mob)

def animation_vie(etape):
    #tentative animation du coeur qui ce detruit au moment d'une mort - Dylan 
    if etape == 1:
        pyxel.blt(4,8,0,8,0,8,7)
        etape += 1
    if etape == 2:
        pyxel.blt(4,8,0,16,0,8,7)
        etape += 1
    if etape == 3:
        pyxel.blt(4,8,0,24,0,8,7)
        etape += 1
    if etape == 4:
        pyxel.blt(4,8,0,16,8,8,7)
        etape = 1
    return etape

def fin():
    #affichage de la fin - Dylan
    pyxel.cls(0)
    pyxel.text (34, 60, "Vous avez perdu", 8)
    pyxel.blt(60,50,0,8,16,8,8)
# =========================================================
# == UPDATE
# =========================================================
def update():
    """mise à jour des variables (30 fois par seconde)"""
    #Maiwen
    global spawn, mort, point_de_spawn, vie, points_spawn_vaisseau, editing
    detection_zone('2', point_de_spawn)
    spawn = choix_spawn(point_de_spawn, vaisseau)
    update_mobile(vaisseau,choix_deplacement)
    update_mobile(ninja,choix_deplacement_IA)
    liste_maj= mise_a_jour_vie(vie, ninja, vaisseau)
    entre_vie = liste_maj[1]
    vie = liste_maj[0]
    mort = died(mort)
    back_alive(points_spawn_vaisseau, entre_vie)
    point_de_spawn = []
    points_spawn_vaisseau = []

    update_editing()
    if pyxel.btnp(pyxel.KEY_E, hold=True):
        editing = not editing

    if pyxel.btnp(pyxel.KEY_H):
        # Le paramètre permet de choisir l'échelle (ex: 4 pour agrandir 4x)
        pyxel.screencast(scale=4)

# =========================================================
# == DRAW
# =========================================================
def draw_map_j(LEFTCOIN_STOP, RIGHTCOIN_STOP):
    """Dessine la map en fonction de la zone dans laquelle se trouve le personnage - Sacha"""
    # pateformes (carrés de 8x8)
    for i in range(16):
        for j in range(16):
            if LEFTCOIN_STOP:
                if zone[i][j] == '1' :
                    pyxel.blt(8*j,8*i, 0, 8, 8, 8, 8)
            elif RIGHTCOIN_STOP:
                if zone[i][j+len(zone[i])-16] == '1' :
                    pyxel.blt(8*j,8*i, 0, 8, 8, 8, 8)
            else:
                if zone[i][j+(vaisseau['x']//8)-8] == '1' :
                    pyxel.blt(8*j-vaisseau['x']%8,8*i, 0, 8, 8, 8, 8)


def draw():
    """création des objets (30 fois par seconde)"""
    # vide la fenetre
    pyxel.cls(0)
    draw_map_j(terrain_limit_left(), terrain_limit_right())
    # vaisseau (carré 8x8)
    if terrain_limit_left(): # Mixte de code entre Sacha et Dylan
        if vaisseau["action"] == 'saute':
            pyxel.blt(vaisseau['x'], vaisseau["y"], 0, 40, 0, 8, 8, 7)
        elif pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_LEFT):
            pyxel.blt(vaisseau['x'], vaisseau["y"], 0, 32, 8, 8, 8, 7)
        else:
            pyxel.blt(vaisseau['x'], vaisseau["y"], 0, 32, 0, 8, 8, 7)
        pyxel.blt(ninja['x'],ninja['y'],0,8,16,8,8)
    elif terrain_limit_right():
        if vaisseau["action"] == 'saute':
            pyxel.blt(vaisseau['x']-len(zone[0])*8+128, vaisseau["y"], 0, 40, 0, 8, 8, 7)
        elif pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_LEFT):
            pyxel.blt(vaisseau['x']-len(zone[0])*8+128, vaisseau["y"], 0, 32, 8, 8, 8, 7)
        else:
            pyxel.blt(vaisseau['x']-len(zone[0])*8+128, vaisseau["y"], 0, 32, 0, 8, 8, 7)
        pyxel.blt(ninja['x']-len(zone[0])*8+128, ninja['y'],0,8,16,8,8)
    else: 
        if vaisseau["action"] == 'saute':
            pyxel.blt(64, vaisseau["y"], 0, 40, 0, 8, 8, 7)
        elif pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_LEFT):
            pyxel.blt(64, vaisseau["y"], 0, 32, 8, 8, 8, 7)
        else:
            pyxel.blt(64, vaisseau["y"], 0, 32, 0, 8, 8, 7)
        pyxel.blt(64+ninja['x']-vaisseau['x'], ninja['y'],0,8,16,8,8)
    pyxel.blt(2,8,0,8,0,8,8,7)
    pyxel.text(10,9,':'+ str(vie),15)
    if mort == True: 
        fin()
    show_editing()
    
    

pyxel.run(update, draw)