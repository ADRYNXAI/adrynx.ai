from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
import sqlite3, time, os, uuid, urllib.request, urllib.parse, re, json, hashlib, random
app = FastAPI(title="ADRYNX PHOENIX PRIME V16 CROISSANCE")
adminPassword = os.environ.get("ADRYNX_ADMIN_PASSWORD", "ADRYNX2026")
adminToken = os.environ.get("ADRYNX_ADMIN_TOKEN", "adrynxboss2026")
VERSION = "V16 Croissance 500 vers 1000+"
ramMemoire = {}
postsMemoire = []
dreamMondesMemoire = {}
webCacheMemoire = {}
likesMemoire = {}
commentairesMemoire = {}
def getCon(db):
    return sqlite3.connect(db, timeout=10)
def aujourdhui():
    return time.strftime("%Y-%m-%d")
def maintenant():
    return time.strftime("%Y-%m-%d %H:%M")
def nettoyerTexte(t):
    if t is None:
        return ""
    s = str(t).strip()
    s = s.replace("\r", " ")
    s = s.replace("\n", " ")
    while "  " in s:
        s = s.replace("  ", " ")
    return s[:4000]
def checkLimit(uid):
    try:
        con = getCon("memoire.db")
        today = aujourdhui()
        r = con.execute("SELECT count FROM limits WHERE userId=? AND date=?", (uid, today)).fetchone()
        con.close()
        return r[0] if r else 0
    except:
        return 0
def bumpLimit(uid):
    try:
        con = getCon("memoire.db")
        today = aujourdhui()
        con.execute("INSERT INTO limits VALUES (?,?,1) ON CONFLICT(userId,date) DO UPDATE SET count=count+1", (uid, today))
        con.commit()
        con.close()
    except:
        pass
def checkImages(uid):
    try:
        con = getCon("memoire.db")
        today = aujourdhui()
        r = con.execute("SELECT count FROM imagesLimits WHERE userId=? AND date=?", (uid, today)).fetchone()
        con.close()
        return r[0] if r else 0
    except:
        return 0
def bumpImages(uid):
    try:
        con = getCon("memoire.db")
        today = aujourdhui()
        con.execute("INSERT INTO imagesLimits VALUES (?,?,1) ON CONFLICT(userId,date) DO UPDATE SET count=count+1", (uid, today))
        con.commit()
        con.close()
    except:
        pass
def estPremium(uid):
    try:
        con = getCon("memoire.db")
        r = con.execute("SELECT premium, unlimited FROM users WHERE id=?", (uid,)).fetchone()
        con.close()
        if r and (r[0] == 1 or r[1] == 1):
            return True
        return False
    except:
        return False
def initDb():
    con = getCon("settings.db")
    con.execute("CREATE TABLE IF NOT EXISTS settings (userId TEXT PRIMARY KEY, style TEXT, chaleur TEXT, enthousiasme TEXT, emojis TEXT, couleur TEXT, memoire TEXT)")
    con.commit()
    con.close()
    con = getCon("memoire.db")
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, tel TEXT, date TEXT, premium INTEGER, unlimited INTEGER, messages INTEGER, images INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS transactions (id TEXT PRIMARY KEY, userId TEXT, tel TEXT, ref TEXT, amount TEXT, date TEXT, status TEXT DEFAULT 'pending')")
    con.execute("CREATE TABLE IF NOT EXISTS limits (userId TEXT, date TEXT, count INT, PRIMARY KEY(userId,date))")
    con.execute("CREATE TABLE IF NOT EXISTS imagesLimits (userId TEXT, date TEXT, count INT, PRIMARY KEY(userId,date))")
    con.execute("CREATE TABLE IF NOT EXISTS memoireLongue (userId TEXT, fait TEXT, valeur TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS memoireDiscussion (userId TEXT, role TEXT, texte TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS dreamMondes (userId TEXT PRIMARY KEY, monde TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS dreamHistorique (userId TEXT, action TEXT, prompt TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS webCache (question TEXT PRIMARY KEY, reponse TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS pdfHistorique (userId TEXT, nom TEXT, theme TEXT, synthese TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS communityPosts (id TEXT PRIMARY KEY, userId TEXT, salon TEXT, question TEXT, reponse TEXT, anonyme INTEGER, likes INTEGER, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS communityCommentaires (id TEXT PRIMARY KEY, postId TEXT, userId TEXT, texte TEXT, date TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS likesParPersonne (postId TEXT, userId TEXT, PRIMARY KEY(postId, userId))")
    con.execute("CREATE INDEX IF NOT EXISTS idx_limits_user ON limits(userId, date)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_posts_date ON communityPosts(date)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_rom_user ON memoireLongue(userId, fait)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_tx_status ON transactions(status)")
    con.commit()
    con.close()
initDb()
def migrer_transactions():
    try:
        con = getCon("memoire.db")
        cols = [r[1] for r in con.execute("PRAGMA table_info(transactions)").fetchall()]
        if "status" not in cols:
            con.execute("ALTER TABLE transactions ADD COLUMN status TEXT DEFAULT 'pending'")
            con.commit()
        con.close()
    except:
        pass
migrer_transactions()
def getRam(uid):
    return ramMemoire.get(uid, [])
def addRam(uid, role, texte):
    liste = ramMemoire.get(uid, [])
    liste.append({"role": role, "texte": texte})
    ramMemoire[uid] = liste[-16:]
    if len(ramMemoire) > 300:
        for k in list(ramMemoire.keys())[:50]:
            del ramMemoire[k]
    if len(postsMemoire) > 200:
        del postsMemoire[:50]
def getRom(uid):
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT fait, valeur FROM memoireLongue WHERE userId=?", (uid,)).fetchall()
        con.close()
        return rows
    except:
        return []
def saveRom(uid, fait, valeur):
    try:
        con = getCon("memoire.db")
        cur = con.execute("SELECT rowid FROM memoireLongue WHERE userId=? AND fait=?", (uid, fait))
        if cur.fetchone():
            con.execute("UPDATE memoireLongue SET valeur=?, date=? WHERE userId=? AND fait=?", (valeur, aujourdhui(), uid, fait))
        else:
            con.execute("INSERT INTO memoireLongue VALUES (?,?,?,?)", (uid, fait, valeur, aujourdhui()))
        con.commit()
        con.close()
    except:
        pass
def supprimerRomFait(uid, fait):
    try:
        con = getCon("memoire.db")
        con.execute("DELETE FROM memoireLongue WHERE userId=? AND fait=?", (uid, fait))
        con.commit()
        con.close()
    except:
        pass
def extraireFaits(uid, message):
    bas = message.lower()
    if "je mappelle" in bas or "je m appelle" in bas or "mon prenom" in bas:
        saveRom(uid, "prenom", message)
    if "mon business" in bas or "mon entreprise" in bas or "je vends" in bas or "je suis vendeur" in bas:
        saveRom(uid, "business", message)
    if "brazzaville" in bas or "pointe" in bas or "kinshasa" in bas or "dolisie" in bas:
        saveRom(uid, "ville", message)
    if "je suis etudiant" in bas or "je suis codeur" in bas or "je suis developpeur" in bas:
        saveRom(uid, "profil", message)
    if "mon reve" in bas or "dreamweaver" in bas or "j imagine" in bas or "j reve" in bas:
        saveRom(uid, "reve", message)
    if "mon budget" in bas or "mon salaire" in bas or "je gagne" in bas:
        saveRom(uid, "budget", message)
    if "mon ecole" in bas or "mon lycee" in bas or "ma classe" in bas:
        saveRom(uid, "ecole", message)
def devinerThemeServeur(texte):
    bas = str(texte or "").lower()
    aChiffre = re.search("[0-9]", bas) is not None
    aOperateur = re.search("[+*/^=]", bas) is not None or "plus" in bas or "moins" in bas or "fois" in bas or "divise" in bas or "combien" in bas or "calcul" in bas or "equation" in bas or "pourcentage" in bas
    if aChiffre and aOperateur:
        return "Mathématiques"
    if "reve" in bas or "dream" in bas or "imagine" in bas or "monde ideal" in bas:
        return "DreamWeaver"
    if "code" in bas or "python" in bas or "bug" in bas or "fonction" in bas or "html" in bas or "ccna" in bas or "reseau" in bas or "routeur" in bas or "cisco" in bas:
        return "Code et Réseaux"
    if "vendre" in bas or "vente" in bas or "prix" in bas or "whatsapp" in bas or "client" in bas or "stock" in bas or "business" in bas:
        return "Vente à Brazzaville"
    if "ecole" in bas or "examen" in bas or "devoir" in bas or "cours" in bas or "prof" in bas:
        return "École"
    if "musique" in bas or "chanson" in bas or "rap" in bas:
        return "Musique"
    if "agriculture" in bas or "champ" in bas or "manioc" in bas:
        return "Agriculture"
    if "sante" in bas or "maladie" in bas or "medecin" in bas:
        return "Santé"
    if "photo" in bas or "image" in bas or "dessin" in bas:
        return "Image"
    if "sport" in bas or "football" in bas or "basket" in bas:
        return "Sport"
    if "priere" in bas or "dieu" in bas or "foi" in bas:
        return "Foi"
    if "histoire" in bas or "congo" in bas or "afrique" in bas:
        return "Histoire"
    return "Discussion libre"
def methodeSpecialiste(theme):
    if theme == "Mathématiques":
        return "Tu es un spécialiste certifié en Mathématiques. Méthode obligatoire : comprendre le besoin, montrer les étapes du calcul une par une, donner la réponse, puis vérifier avec un calcul inverse. Proposer une méthode rapide pour retenir. Ne donne jamais juste le résultat sans étapes."
    if theme == "Code et Réseaux":
        return "Tu es un spécialiste certifié en Code et Réseaux, CCNA, Python, Web. Méthode obligatoire : dire où est le bug ou le problème, expliquer pourquoi, donner la correction qui marche, donner un test pour vérifier. Parler simple, pour Brazzaville, avec des exemples concrets."
    if theme == "Vente à Brazzaville":
        return "Tu es un spécialiste certifié en Vente à Brazzaville. Méthode obligatoire : prix concret, message WhatsApp prêt à copier, action pour demain, gestion du stock et du bénéfice. Parler comme un entrepreneur du Congo, concret, sans blabla."
    if theme == "DreamWeaver":
        return "Tu es DreamWeaver, spécialiste Création. Méthode obligatoire : transformer la pensée de l utilisateur en un monde immersif, décrire avec les sens, proposer une image, puis proposer exactement 3 choix pour continuer : Rendre plus grand, Montrer l intérieur, Garder en mémoire. Ne pas rester théorique, créer."
    if theme == "École":
        return "Tu es un spécialiste certifié en École. Méthode obligatoire : explication simple, un exemple, un petit exercice pour vérifier que l élève a compris. Encourager, parler comme un bon prof patient."
    if theme == "Santé":
        return "Tu es un spécialiste en Santé, avec prudence. Méthode obligatoire : expliquer simplement, donner les signes à surveiller, conseiller de voir un médecin si nécessaire, ne jamais inventer un diagnostic, proposer des actions simples et sûres."
    if theme == "Agriculture":
        return "Tu es un spécialiste certifié en Agriculture au Congo. Méthode obligatoire : étapes concrètes, calendrier, coût, rendement, erreurs à éviter. Parler pour Brazzaville et le Congo."
    if theme == "Musique":
        return "Tu es un spécialiste en Musique au Congo. Méthode obligatoire : rythme, paroles, structure, conseil pour progresser, exemple concret."
    if theme == "Sport":
        return "Tu es un spécialiste en Sport. Méthode obligatoire : échauffement, exercice, progression, sécurité, action pour demain."
    return "Tu es ADRYNX, spécialiste du thème choisi. Méthode obligatoire : comprendre le vrai besoin, répondre avec une méthode vérifiable, donner une action concrète, ne jamais inventer une information. Check-list qualité : besoin compris, réponse vérifiable, action concrète, pas d invention."
def calculerMathsSimple(message):
    try:
        bas = message.lower()
        bas = bas.replace("combien font", "").replace("combien fait", "").replace("calculer", "").replace("calcule", "").replace("?", "").strip()
        bas = bas.replace("plus", "+").replace("moins", "-").replace("fois", "*").replace("multiplie par", "*").replace("divise par", "/").replace("x", "*")
        bas = re.sub(r"[^0-9+\-*/(). ]", "", bas)
        if not bas:
            return ""
        if not re.search("[0-9]", bas):
            return ""
        if not re.search("[+\\-*/]", bas):
            return ""
        parties = re.split(r"([+\\-*/])", bas)
        parties = [p.strip() for p in parties if p.strip() != ""]
        if len(parties) != 3:
            return ""
        gauche = float(parties[0])
        operateur = parties[1]
        droite = float(parties[2])
        resultat = 0
        if operateur == "+":
            resultat = gauche + droite
        if operateur == "-":
            resultat = gauche - droite
        if operateur == "*":
            resultat = gauche * droite
        if operateur == "/":
            if droite == 0:
                return ""
            resultat = gauche / droite
        if resultat == int(resultat):
            texteResultat = str(int(resultat))
        else:
            texteResultat = str(resultat)
        return bas.strip() + " = " + texteResultat
    except:
        return ""
def verifierReponseMaths(reponse, calcul):
    if not calcul:
        return ""
    return " Vérification automatique : " + calcul + " . Vérifie avec le calcul inverse pour être sûr."
def construireContexte(uid, message, theme):
    rom = getRom(uid)
    ram = getRam(uid)
    contexte = methodeSpecialiste(theme) + " Check-list qualité ISO maison : 1 besoin compris, 2 réponse vérifiable, 3 action concrète, 4 pas d invention. Si tu n es pas sûr, dis le et propose de vérifier sur le web. "
    if rom:
        contexte += "Memoire longue sur cet utilisateur : "
        for fait, valeur in rom:
            contexte += fait + " : " + valeur + " . "
    if ram:
        contexte += "Discussion en cours : "
        for m in ram[-6:]:
            contexte += m["role"] + " : " + m["texte"] + " . "
    contexte += "Nouveau message : " + message + " Thème spécialiste : " + theme
    return contexte
def getMondeDream(uid):
    if uid in dreamMondesMemoire:
        return dreamMondesMemoire[uid]
    try:
        con = getCon("memoire.db")
        r = con.execute("SELECT monde FROM dreamMondes WHERE userId=?", (uid,)).fetchone()
        con.close()
        if r and r[0]:
            monde = json.loads(r[0])
            dreamMondesMemoire[uid] = monde
            return monde
    except:
        pass
    return {}
def sauverMondeDream(uid, monde):
    dreamMondesMemoire[uid] = monde
    try:
        con = getCon("memoire.db")
        con.execute("INSERT OR REPLACE INTO dreamMondes VALUES (?,?,?)", (uid, json.dumps(monde, ensure_ascii=False), aujourdhui()))
        con.commit()
        con.close()
    except:
        pass
def creerMondeDream(uid, reve):
    monde = {"reve": nettoyerTexte(reve), "ville": "Ville ADRYNX", "tour": "Tour Phenix ADRYNX 600m, doree et orange", "fleuve": "Fleuve qui traverse la ville, comme a Brazzaville", "montagnes": "Montagnes et forets autour de la ville", "style": "4K, vue aerienne, jardins verticaux, panneaux solaires, voitures volantes", "habitants": "Humains, robots, creatures extraterrestres qui cohabitent", "lieuActuel": "Vue aerienne de toute la ville", "personnageSuivi": "Aucun pour l instant", "etape": 1}
    sauverMondeDream(uid, monde)
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO dreamHistorique VALUES (?,?,?,?)", (uid, "creer", nettoyerTexte(reve), maintenant()))
        con.commit()
        con.close()
    except:
        pass
    saveRom(uid, "monde DreamWeaver", nettoyerTexte(reve)[:500])
    return monde
def continuerMondeDream(uid, action, reve):
    monde = getMondeDream(uid)
    if not monde:
        monde = creerMondeDream(uid, reve or "Ville futuriste ADRYNX")
    monde["etape"] = int(monde.get("etape", 1)) + 1
    if action == "zoom":
        monde["lieuActuel"] = "Zoom sur un batiment, details architecture, interieur, activites"
        monde["zoom"] = "Zoom actif sur Tour Phenix"
    if action == "montagnes":
        monde["lieuActuel"] = "Montagnes autour de la ville, randonnee, paysages"
        monde["lieu"] = "Montagnes"
    if action == "personnage":
        monde["lieuActuel"] = "Suivre un personnage, activites quotidiennes"
        monde["personnageSuivi"] = "Personnage principal de la ville, travail, loisirs, interactions"
    if action == "interieur":
        monde["lieuActuel"] = "Interieur de la Tour Phenix, salons, jardins, vue sur le fleuve"
    if action == "plusgrand":
        monde["lieuActuel"] = "Ville agrandie, plus de quartiers, plus de tours, plus de vie"
        monde["ville"] = "Ville ADRYNX agrandie, plusieurs kilometres"
    if action == "nuit":
        monde["lieuActuel"] = "Ville la nuit, lumieres dorees, ciel etoile"
        monde["ambiance"] = "Nuit, lumieres"
    sauverMondeDream(uid, monde)
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO dreamHistorique VALUES (?,?,?,?)", (uid, action, nettoyerTexte(reve), maintenant()))
        con.commit()
        con.close()
    except:
        pass
    return monde
def promptImageDream(monde):
    base = "Ville futuriste ADRYNX en 4K, ultra detaillee, vue aerienne, "
    base += "Ville : " + str(monde.get("ville", "")) + ", "
    base += "Tour : " + str(monde.get("tour", "")) + ", "
    base += "Fleuve : " + str(monde.get("fleuve", "")) + ", "
    base += "Montagnes : " + str(monde.get("montagnes", "")) + ", "
    base += "Style : " + str(monde.get("style", "")) + ", "
    base += "Habitants : " + str(monde.get("habitants", "")) + ", "
    base += "Lieu actuel : " + str(monde.get("lieuActuel", "")) + ", "
    base += "Reve : " + str(monde.get("reve", "")) + ", "
    base += "Ciel clair et bleu, nuages blancs, lumiere cinematique, details nets, qualite 4K."
    return base
try:
    import adrynx as cerveau
    print("ADRYNX INIT V16 CROISSANCE: Intelligence infinie branchee")
except Exception as e:
    cerveau = None
    print("ADRYNX INIT ECHEC")
def appelerCerveau(contexte, mode, uid):
    try:
        if cerveau is not None and hasattr(cerveau, "repondre"):
            try:
                resultat = cerveau.repondre(contexte, mode=mode, userId=uid)
                if resultat and len(str(resultat).strip()) > 10:
                    return str(resultat)
            except TypeError:
                cle = "user" + chr(95) + "id"
                resultat = cerveau.repondre(contexte, mode=mode, **{cle: uid})
                if resultat and len(str(resultat).strip()) > 10:
                    return str(resultat)
            except Exception as e:
                print("Cerveau erreur, secours actif : " + str(e)[:100])
                return ""
        return ""
    except Exception:
        return ""
def genererImageReelle(promptImage, uid):
    try:
        cleImage = os.environ.get("IMAGE" + chr(95) + "API" + chr(95) + "KEY", "")
        if not cleImage:
            p = urllib.parse.quote(promptImage[:600])
            url = "https://image.pollinations.ai/prompt/" + p + "?width=1024&height=1024&nologo=true&enhance=true"
            return {"ok": True, "url": url, "promptImage": promptImage, "source": "pollinations-secours"}
        p = urllib.parse.quote(promptImage[:600])
        url = "https://image.pollinations.ai/prompt/" + p + "?width=1024&height=1024&nologo=true&enhance=true"
        return {"ok": True, "url": url, "promptImage": promptImage, "source": "pollinations"}
    except Exception as e:
        return {"ok": False, "raison": str(e)[:80], "promptImage": promptImage}
def safeFile(name):
    if name and os.path.exists(name):
        return FileResponse(name)
    return {"error": "Fichier non trouve: " + str(name)}
@app.get("/")
def root():
    return safeFile("landing.html")
@app.get("/app")
def appPage():
    return safeFile("index.html")
@app.get("/vocal.html")
def vocalPage():
    return safeFile("index.html")
@app.get("/pay")
def pay():
    return safeFile("pay.html")
@app.get("/admin")
def admin():
    return safeFile("admin.html")
@app.get("/favicon.ico")
def favicon():
    return safeFile("icon-192.png")
@app.get("/robots.txt")
def robots():
    return safeFile("robots.txt")
@app.get("/sitemap.xml")
def sitemap():
    return safeFile("sitemap.xml")
@app.get("/orb.mp4")
def orb():
    return safeFile("orb.mp4")
@app.get("/icon-192.png")
def i192():
    return safeFile("icon-192.png")
@app.get("/icon-512.png")
def i512():
    return safeFile("icon-512.png")
@app.get("/style.css")
def css():
    return safeFile("style.css")
@app.get("/sw.js")
def sw():
    return safeFile("sw.js")
@app.get("/manifest.json")
def mani():
    return safeFile("manifest.json")
@app.get("/api/health")
def health():
    try:
        import fitz
        fitzOk = True
    except:
        fitzOk = False
    try:
        import pypdf
        pypdfOk = True
    except:
        pypdfOk = False
    return {"ok": True, "intelligence": "branchee" if cerveau else "coupee", "version": VERSION, "pdfMoteurs": {"fitz": fitzOk, "pypdf": pypdfOk}, "routes": ["chat", "web search", "upload pdf", "memoire", "dream image", "community", "settings", "utilisation"]}
@app.get("/api/stats")
def stats():
    try:
        con = getCon("memoire.db")
        nbUsers = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        nbMemoire = con.execute("SELECT COUNT(*) FROM memoireLongue").fetchone()[0]
        nbDream = con.execute("SELECT COUNT(*) FROM dreamMondes").fetchone()[0]
        nbPosts = con.execute("SELECT COUNT(*) FROM communityPosts").fetchone()[0]
        con.close()
        return {"users": nbUsers, "memoire": nbMemoire, "mondes": nbDream, "posts": nbPosts, "version": VERSION}
    except Exception as e:
        return {"users": 0, "memoire": 0, "mondes": 0, "posts": 0, "erreur": str(e)[:80]}
@app.post("/api/admin/login")
async def adminLogin(req: Request):
    d = await req.json()
    if d.get("password") == adminPassword:
        return {"token": adminToken}
    return {"error": "Mauvais mot de passe"}
@app.get("/api/admin/data")
def adminData(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {"error": "Non autorise"}
    con = getCon("memoire.db")
    users = con.execute("SELECT * FROM users").fetchall()
    txs = []
    validated = []
    try:
        txs = con.execute("SELECT * FROM transactions WHERE status='pending'").fetchall()
        validated = con.execute("SELECT * FROM transactions WHERE status='validated' ORDER BY date DESC LIMIT 200").fetchall()
    except:
        txs = con.execute("SELECT * FROM transactions").fetchall()
    con.close()
    def fmt_user(r):
        return {"id": r[0], "tel": r[1], "date": r[2], "premium": bool(r[3]), "unlimited": bool(r[4]), "messages": r[5] if len(r) > 5 else 0, "images": r[6] if len(r) > 6 else 0}
    def fmt_tx(r):
        return {"id": r[0], "user_id": r[1], "tel": r[2], "ref": r[3], "amount": r[4], "date": r[5], "status": r[6] if len(r) > 6 else "pending"}
    return {"users": [fmt_user(r) for r in users], "transactions": [fmt_tx(r) for r in txs], "validated": [fmt_tx(r) for r in validated]}
@app.post("/api/admin/user")
async def adminUser(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {}
    d = await req.json()
    con = getCon("memoire.db")
    uid, act = d.get("id"), d.get("action")
    if act == "premium":
        con.execute("UPDATE users SET premium=1 WHERE id=?", (uid,))
    if act == "remove_premium":
        con.execute("UPDATE users SET premium=0 WHERE id=?", (uid,))
    if act == "unlimited":
        con.execute("UPDATE users SET unlimited=1 WHERE id=?", (uid,))
    if act == "remove_unlimited":
        con.execute("UPDATE users SET unlimited=0 WHERE id=?", (uid,))
    if act == "ban":
        con.execute("UPDATE users SET premium=0, unlimited=0 WHERE id=?", (uid,))
    if act == "delete":
        con.execute("DELETE FROM users WHERE id=?", (uid,))
    con.commit()
    con.close()
    return {"ok": True}
@app.post("/api/admin/validate")
async def adminVal(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {}
    d = await req.json()
    con = getCon("memoire.db")
    con.execute("UPDATE transactions SET status='validated' WHERE id=?", (d.get("id"),))
    con.commit()
    con.close()
    return {"ok": True}
@app.post("/api/admin/reject")
async def adminReject(req: Request):
    token = req.headers.get("x-admin-token")
    if token != adminToken:
        return {}
    d = await req.json()
    con = getCon("memoire.db")
    con.execute("UPDATE transactions SET status='rejected' WHERE id=?", (d.get("id"),))
    con.commit()
    con.close()
    return {"ok": True}
@app.post("/api/chat")
async def chat(req: Request):
    try:
        d = await req.json()
        uid = str(d.get("userId", d.get("user", "anon")))[:50]
        if checkLimit(uid) >= 25 and not d.get("isVip", False) and not estPremium(uid):
            return {"reponse": "Limite 25 sur 25. Premium 1000F par semaine sur /pay - MTN 061174945"}
        message = str(d.get("message", ""))[:2000]
        theme = str(d.get("theme", "") or "").strip()
        if not theme or theme == "Discussion libre":
            theme = devinerThemeServeur(message)
        mode = str(d.get("mode", "general"))
        if theme == "DreamWeaver":
            mode = "dream"
        if theme == "Code et Réseaux":
            mode = "codeur"
        if theme == "Vente à Brazzaville":
            mode = "vendeur"
        if theme == "École":
            mode = "etudiant"
        if theme == "Image":
            mode = "image"
        extraireFaits(uid, message)
        addRam(uid, "user", message)
        contexte = construireContexte(uid, message, theme)
        rep = appelerCerveau(contexte, mode, uid)
        if not rep:
            rep = "Chef, je t ai compris. Thème : " + theme + ". Message : " + message + ". Action concrète : dis moi ce que tu veux que je fasse en premier, je le fais pas à pas. Et dis moi si tu veux que je vérifie sur le web."
        if theme == "Mathématiques":
            calcul = calculerMathsSimple(message)
            if calcul:
                rep = rep + verifierReponseMaths(rep, calcul)
        if theme == "DreamWeaver":
            monde = getMondeDream(uid)
            if not monde:
                monde = creerMondeDream(uid, message)
            rep = rep + " Monde garde en memoire : " + str(monde.get("ville", "")) + ", " + str(monde.get("tour", "")) + ". Choix : 1 Zoomer sur un batiment, 2 Explorer les montagnes, 3 Suivre un personnage."
        addRam(uid, "assistant", rep)
        bumpLimit(uid)
        return {"reponse": rep, "theme": theme, "specialiste": True}
    except Exception as e:
        return {"reponse": "ADRYNX respire, reessaie : " + str(e)[:80]}
@app.post("/api/dream/image")
async def dreamImage(req: Request):
    try:
        d = await req.json()
        uid = str(d.get("userId", "anon"))[:50]
        reve = str(d.get("reve", d.get("message", d.get("prompt", ""))))[:1000]
        action = str(d.get("action", "creer")).lower().strip()
        if action in ["1", "zoom", "zoomer"]:
            action = "zoom"
        if action in ["2", "montagnes", "explorer"]:
            action = "montagnes"
        if action in ["3", "personnage", "suivre"]:
            action = "personnage"
        if action == "creer":
            if not reve:
                return {"reponse": "Chef, decris moi ton reve, ta ville, ton monde, et je le cree."}
            monde = creerMondeDream(uid, reve)
        else:
            monde = continuerMondeDream(uid, action, reve)
        promptImage = promptImageDream(monde)
        texte = appelerCerveau("Tu es DreamWeaver. Decris ce monde en francais simple, avec les sens, puis propose 3 choix : Zoomer, Explorer les montagnes, Suivre un personnage. Monde : " + str(monde), "dream", uid)
        if not texte:
            texte = "Ton monde est créé, chef. Ville : " + str(monde.get("ville", "")) + ". Tour : " + str(monde.get("tour", "")) + ". Lieu : " + str(monde.get("lieuActuel", "")) + ". Choix : Zoomer, Explorer les montagnes, Suivre un personnage."
        resultatImage = genererImageReelle(promptImage, uid)
        bumpImages(uid)
        return {"reponse": texte, "monde": monde, "promptImage": promptImage, "image": resultatImage, "choix": [{"id": "zoom", "label": "Zoomer sur un batiment"}, {"id": "montagnes", "label": "Explorer les montagnes"}, {"id": "personnage", "label": "Suivre un personnage"}, {"id": "plusgrand", "label": "Rendre plus grand"}, {"id": "interieur", "label": "Montrer l interieur"}, {"id": "nuit", "label": "Voir la nuit"}]}
    except Exception as e:
        return {"reponse": "Chef, DreamWeaver respire, reessaie. " + str(e)[:80], "monde": {}, "promptImage": ""}
@app.get("/api/dream/monde/{userId}")
def getDreamMonde(userId: str):
    monde = getMondeDream(userId)
    if not monde:
        return {"monde": {}, "existe": False}
    return {"monde": monde, "existe": True, "promptImage": promptImageDream(monde)}
@app.post("/api/dream/effacer")
async def effacerDream(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    dreamMondesMemoire.pop(uid, None)
    try:
        con = getCon("memoire.db")
        con.execute("DELETE FROM dreamMondes WHERE userId=?", (uid,))
        con.execute("DELETE FROM dreamHistorique WHERE userId=?", (uid,))
        con.commit()
        con.close()
    except:
        pass
    return {"ok": True}
@app.get("/api/dream/historique/{userId}")
def historiqueDream(userId: str):
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT action, prompt, date FROM dreamHistorique WHERE userId=? ORDER BY date DESC LIMIT 20", (userId,)).fetchall()
        con.close()
        return {"historique": [{"action": r[0], "prompt": r[1], "date": r[2]} for r in rows]}
    except:
        return {"historique": []}
def chercherWeb(query):
    try:
        q = urllib.parse.quote(query)
        url = "https://html.duckduckgo.com/html/?q=" + q
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", "ignore")
        titres = re.findall(r"class=.result.+.+?>([^<]{10,140})<", data)[:5]
        liens = re.findall(r"uddg=([^&\" ]+)", data)[:5]
        resultats = []
        for i in range(min(len(titres), len(liens))):
            titre = urllib.parse.unquote(liens[i])
            resultats.append({"titre": titres[i].strip(), "lien": titre})
        if not resultats:
            resultats = [{"titre": "Recherche web, voir DuckDuckGo", "lien": "https://duckduckgo.com/?q=" + q}]
        return resultats
    except Exception as e:
        return [{"titre": "Recherche indisponible, réessaie", "lien": "", "erreur": str(e)[:60]}]
def getWebCache(question):
    try:
        if question in webCacheMemoire:
            return webCacheMemoire[question]
        con = getCon("memoire.db")
        r = con.execute("SELECT reponse FROM webCache WHERE question=?", (question,)).fetchone()
        con.close()
        if r:
            webCacheMemoire[question] = r[0]
            return r[0]
    except:
        pass
    return ""
def sauverWebCache(question, reponse):
    webCacheMemoire[question] = reponse
    try:
        con = getCon("memoire.db")
        con.execute("INSERT OR REPLACE INTO webCache VALUES (?,?,?)", (question, reponse, aujourdhui()))
        con.commit()
        con.close()
    except:
        pass
@app.post("/api/web/search")
async def webSearch(req: Request):
    try:
        d = await req.json()
        uid = str(d.get("userId", "anon"))[:50]
        query = str(d.get("query", d.get("question", "")))[:300]
        theme = str(d.get("theme", "Discussion libre"))
        if not query:
            return {"reponse": "Chef, dis moi quoi vérifier sur le web."}
        cache = getWebCache(query)
        if cache:
            return {"reponse": cache, "sources": [], "theme": theme, "cache": True}
        resultats = chercherWeb(query)
        contexte = methodeSpecialiste(theme) + " Voici des résultats de recherche web pour vérifier. Fais une synthèse de spécialiste, compare les sources, dis si elles sont d accord ou pas, donne les sources. Ne jamais inventer. Question : " + query + " Résultats : " + str(resultats)[:3000]
        rep = appelerCerveau(contexte, "general", uid)
        if not rep:
            rep = "Chef, voici ce que j ai trouvé sur le web pour : " + query + ". Sources : " + str(resultats)[:1000] + ". Dis moi ce que tu veux que je compare en premier."
        texteSources = ""
        for r in resultats:
            texteSources += " - " + r.get("titre", "") + " : " + r.get("lien", "") + " "
        if "duckduckgo" not in rep.lower() and "source" not in rep.lower():
            rep = rep + " Sources vérifiées : " + texteSources
        saveRom(uid, "recherche web", query + " : " + rep[:500])
        sauverWebCache(query, rep)
        return {"reponse": rep, "sources": resultats, "theme": theme, "cache": False}
    except Exception as e:
        return {"reponse": "Chef, la recherche web a échoué, réessaie. " + str(e)[:80]}
def extrairePdfTexte(chemin):
    texte = ""
    try:
        import fitz
        doc = fitz.open(chemin)
        for p in doc:
            texte += p.get_text() + "\n"
        doc.close()
        if texte.strip():
            return texte.strip()[:15000]
    except Exception as e:
        print("PDF fitz echec : " + str(e)[:100])
    try:
        import pypdf
        lecteur = pypdf.PdfReader(chemin)
        for page in lecteur.pages:
            try:
                t = page.extract_text()
                if t:
                    texte += t + "\n"
            except:
                pass
        if texte.strip():
            return texte.strip()[:15000]
    except Exception as e:
        print("PDF pypdf echec : " + str(e)[:100])
    return texte.strip()[:15000]
def syntheseLocalePdf(texte, theme, nomFichier):
    mots = texte.split()
    lignes = [l.strip() for l in texte.split("\n") if len(l.strip()) > 5]
    debut = texte[:2000]
    synthese = "Synthèse PDF, chef, même sans cerveau. Fichier : " + nomFichier + ". Thème : " + theme + ". Nombre de mots : " + str(len(mots)) + ". "
    synthese += "Points importants : "
    for i in range(min(5, len(lignes))):
        synthese += str(i+1) + ". " + lignes[i][:150] + " . "
    synthese += "Début du document : " + debut[:800] + " . "
    synthese += "Actions concrètes : 1 Relis les définitions clés, 2 Fais un résumé en 5 lignes, 3 Pose moi 3 questions sur ce PDF pour vérifier. "
    synthese += "Questions pour vérifier : 1 Quel est le point le plus important ? 2 Donne un exemple concret ? 3 Comment tu l'expliquerais à un ami ?"
    return synthese
def decouperChapitres(texte):
    lignes = texte.split("\n")
    chapitres = []
    actuel = ""
    for ligne in lignes:
        if len(ligne.strip()) > 3 and len(ligne.strip()) < 80 and (ligne.strip().isupper() or ligne.strip().startswith("Chapitre") or ligne.strip().startswith("CHAPITRE")):
            if actuel:
                chapitres.append(actuel[:2000])
            actuel = ligne + "\n"
        else:
            actuel += ligne + "\n"
    if actuel:
        chapitres.append(actuel[:2000])
    return chapitres[:5]
@app.post("/api/upload-pdf")
async def uploadPdf(file: UploadFile = File(...)):
    chemin = None
    try:
        contenu = await file.read()
        if len(contenu) > 10*1024*1024:
            return {"reponse": "Chef, ce PDF est trop lourd. Envoie un PDF de moins de 10Mo."}
        nom = file.filename or "pdf"
        if not nom.lower().endswith(".pdf"):
            return {"reponse": "Chef, envoie un vrai fichier .pdf."}
        chemin = "/tmp/" + uuid.uuid4().hex + ".pdf"
        with open(chemin, "wb") as f:
            f.write(contenu)
        texte = extrairePdfTexte(chemin)
        if not texte:
            return {"reponse": "Chef, je n ai pas pu lire ce PDF. Il est peut etre scanne en image, ou protege. Essaie un autre PDF avec du vrai texte. Si c est un scan, prends le en photo et envoie la photo."}
        theme = devinerThemeServeur(texte[:2000] + " " + nom)
        chapitres = decouperChapitres(texte)
        rep = ""
        try:
            prompt = methodeSpecialiste(theme) + " Voici le texte d un PDF. Fais une synthèse en francais simple, avec points importants en liste, puis 3 actions, puis 3 questions. Theme : " + theme + " Texte : " + texte[:6000]
            rep = appelerCerveau(prompt, "general", "pdfuser")
        except Exception as e:
            print("PDF cerveau echec : " + str(e)[:100])
            rep = ""
        if not rep or len(rep.strip()) < 20:
            rep = syntheseLocalePdf(texte, theme, nom)
        try:
            con = getCon("memoire.db")
            con.execute("INSERT INTO pdfHistorique VALUES (?,?,?,?,?)", ("pdfuser", nom, theme, rep[:2000], maintenant()))
            con.commit()
            con.close()
        except:
            pass
        return {"reponse": rep, "theme": theme, "chapitres": len(chapitres), "mots": len(texte.split())}
    except Exception as e:
        return {"reponse": "Chef, erreur PDF, mais je ne te laisse pas sans rien. Renvoie ton PDF, je vais le relire. Detail : " + str(e)[:80]}
    finally:
        if chemin and os.path.exists(chemin):
            try:
                os.remove(chemin)
            except:
                pass
@app.get("/api/pdf/historique")
def pdfHistorique():
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT nom, theme, synthese, date FROM pdfHistorique ORDER BY date DESC LIMIT 10").fetchall()
        con.close()
        return {"historique": [{"nom": r[0], "theme": r[1], "synthese": r[2], "date": r[3]} for r in rows]}
    except:
        return {"historique": []}
@app.post("/api/pay/request")
async def payReq(req: Request):
    return {"ok": True, "mtn": "061174945", "nom": "OBENDA JONATHAN"}
@app.post("/api/pay/creer-transaction")
async def payCreer(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    tel = str(d.get("tel", ""))
    montant = str(d.get("amount", "1000"))
    ref = "ADRYNX" + uuid.uuid4().hex[:8].upper()
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO transactions VALUES (?,?,?,?,?,?,?)", (uuid.uuid4().hex, uid, tel, ref, montant, maintenant(), "pending"))
        con.commit()
        con.close()
    except:
        pass
    return {"ok": True, "ref": ref, "mtn": "061174945", "nom": "OBENDA JONATHAN", "montant": montant}
@app.get("/api/settings/{userId}")
def getSettings(userId: str):
    con = getCon("settings.db")
    r = con.execute("SELECT style, chaleur, enthousiasme, emojis, couleur, memoire FROM settings WHERE userId=?", (userId,)).fetchone()
    con.close()
    if not r:
        return {"style": "Par defaut", "chaleur": "Par defaut", "enthousiasme": "Par defaut", "emojis": "Par defaut", "couleur": "Orange", "memoire": "Active"}
    return {"style": r[0], "chaleur": r[1], "enthousiasme": r[2], "emojis": r[3], "couleur": r[4], "memoire": r[5]}
@app.post("/api/settings/save")
async def saveSettings(req: Request):
    d = await req.json()
    uid = d.get("userId", "anon")
    con = getCon("settings.db")
    con.execute("INSERT OR REPLACE INTO settings VALUES (?,?,?,?,?,?,?)", (uid, d.get("style", "Par defaut"), d.get("chaleur", "Par defaut"), d.get("enthousiasme", "Par defaut"), d.get("emojis", "Par defaut"), d.get("couleur", "Orange"), d.get("memoire", "Active")))
    con.commit()
    con.close()
    return {"ok": True}
@app.get("/api/utilisation/{userId}")
def utilisation(userId: str):
    return {"limite": str(checkLimit(userId)) + "/25 aujourd hui", "reset": "Demain 00:00 Brazzaville", "credits": "Gratuit", "images": str(checkImages(userId)) + " aujourd hui", "premium": estPremium(userId)}
@app.get("/api/memoire/{userId}")
def voirMemoire(userId: str):
    rom = getRom(userId)
    ram = getRam(userId)
    monde = getMondeDream(userId)
    return {"rom": [{"fait": f, "valeur": v} for f, v in rom], "ram": ram, "monde": monde}
@app.post("/api/memoire/ajouter")
async def ajouterMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    texte = str(d.get("texte", d.get("message", "")))
    if not texte:
        return {"synthese": "Chef, dis moi quoi retenir."}
    addRam(uid, "user", texte)
    rom = getRom(uid)
    synthese = "Voici ce que j ai retenu sur toi, chef : "
    for fait, valeur in rom:
        synthese += fait + " : " + valeur + " . "
    synthese += " Plus nouveau fait : " + texte + " . Ça te va ? Dis moi oui pour graver, ou non pour corriger."
    try:
        contexte = "Tu es ADRYNX mémoire. Reformule cette synthèse sans contradiction, en français simple. Synthèse actuelle : " + synthese
        nouvelle = appelerCerveau(contexte, "general", uid)
        if nouvelle:
            synthese = nouvelle
    except:
        pass
    return {"synthese": synthese, "rom": rom}
@app.post("/api/memoire/valider")
async def validerMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    synthese = str(d.get("synthese", ""))
    if synthese:
        saveRom(uid, "synthese validee", synthese[:1000])
    return {"ok": True, "synthese": synthese}
@app.post("/api/memoire/corriger")
async def corrigerMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    fait = str(d.get("fait", ""))
    nouvelleValeur = str(d.get("valeur", d.get("nouvelle", "")))
    if fait and nouvelleValeur:
        supprimerRomFait(uid, fait)
        saveRom(uid, fait, nouvelleValeur)
        return {"ok": True, "fait": fait, "valeur": nouvelleValeur}
    return {"ok": False, "message": "Chef, dis moi quel fait corriger et la nouvelle valeur."}
@app.post("/api/memoire/effacer")
async def effacerMemoire(req: Request):
    d = await req.json()
    uid = str(d.get("userId", "anon"))
    ramMemoire.pop(uid, None)
    con = getCon("memoire.db")
    con.execute("DELETE FROM memoireLongue WHERE userId=?", (uid,))
    con.commit()
    con.close()
    return {"ok": True}
@app.get("/api/community/feed")
def communityFeed(page: int = 1, limit: int = 20):
    try:
        if limit > 50:
            limit = 50
        offset = (page - 1) * limit
        con = getCon("memoire.db")
        rows = con.execute("SELECT id, userId, salon, question, reponse, anonyme, likes, date FROM communityPosts ORDER BY date DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()
        total = con.execute("SELECT COUNT(*) FROM communityPosts").fetchone()[0]
        resultat = []
        for r in rows:
            nbCom = con.execute("SELECT COUNT(*) FROM communityCommentaires WHERE postId=?", (r[0],)).fetchone()[0]
            coms = con.execute("SELECT userId, texte, date FROM communityCommentaires WHERE postId=? ORDER BY date ASC LIMIT 20", (r[0],)).fetchall()
            resultat.append({"id": r[0], "uid": r[1][:8] if r[5] == 0 else "Anonyme", "time": r[7], "q": r[3], "r": r[4], "salon": r[2], "likes": r[6], "commentCount": nbCom, "commentaires": [{"uid": c[0][:8], "texte": c[1], "date": c[2]} for c in coms]})
        con.close()
        return {"posts": resultat, "page": page, "total": total, "totalPages": (total + limit - 1) // limit}
    except:
        return {"posts": [], "page": page, "total": 0, "totalPages": 1}
@app.post("/api/community/post")
async def communityPost(req: Request):
    d = await req.json()
    salon = str(d.get("salon", "") or "").strip()
    if not salon:
        salon = devinerThemeServeur(str(d.get("q", "")))
    anonyme = 1 if d.get("anonyme", False) else 0
    postId = uuid.uuid4().hex
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO communityPosts VALUES (?,?,?,?,?,?,?,?)", (postId, str(d.get("userId", "anon")), salon, str(d.get("q", "")), str(d.get("r", "")), anonyme, 0, maintenant()))
        con.commit()
        con.close()
    except:
        pass
    postsMemoire.append({"userId": str(d.get("userId", "anon")), "q": str(d.get("q", "")), "r": str(d.get("r", "")), "salon": salon, "date": maintenant(), "id": postId, "anonyme": anonyme})
    if len(postsMemoire) > 200:
        del postsMemoire[:50]
    return {"ok": True, "salon": salon, "id": postId}
@app.post("/api/community/like")
async def communityLike(req: Request):
    d = await req.json()
    postId = str(d.get("id", d.get("postId", "")))
    uid = str(d.get("userId", "anon"))
    try:
        con = getCon("memoire.db")
        deja = con.execute("SELECT COUNT(*) FROM likesParPersonne WHERE postId=? AND userId=?", (postId, uid)).fetchone()[0]
        if deja > 0:
            con.execute("DELETE FROM likesParPersonne WHERE postId=? AND userId=?", (postId, uid))
            con.execute("UPDATE communityPosts SET likes=likes-1 WHERE id=? AND likes>0", (postId,))
            con.commit()
            r = con.execute("SELECT likes FROM communityPosts WHERE id=?", (postId,)).fetchone()
            con.close()
            return {"ok": True, "likes": r[0] if r else 0, "liked": False}
        con.execute("INSERT INTO likesParPersonne VALUES (?,?)", (postId, uid))
        con.execute("UPDATE communityPosts SET likes=likes+1 WHERE id=?", (postId,))
        con.commit()
        r = con.execute("SELECT likes FROM communityPosts WHERE id=?", (postId,)).fetchone()
        con.close()
        return {"ok": True, "likes": r[0] if r else 1, "liked": True}
    except Exception as e:
        likesMemoire[postId] = likesMemoire.get(postId, 0) + 1
        return {"ok": True, "likes": likesMemoire[postId], "liked": True}
@app.post("/api/community/comment")
async def communityComment(req: Request):
    d = await req.json()
    postId = str(d.get("postId", d.get("id", "")))
    texte = nettoyerTexte(str(d.get("texte", d.get("commentaire", ""))))
    uid = str(d.get("userId", "anon"))
    if not texte:
        return {"ok": False, "message": "Chef, écris ton commentaire."}
    cid = uuid.uuid4().hex
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO communityCommentaires VALUES (?,?,?,?,?)", (cid, postId, uid, texte, maintenant()))
        con.commit()
        con.close()
    except:
        pass
    if postId not in commentairesMemoire:
        commentairesMemoire[postId] = []
    commentairesMemoire[postId].append({"texte": texte, "date": maintenant(), "uid": uid[:8]})
    return {"ok": True, "id": cid}
@app.get("/api/community/commentaires/{postId}")
def communityCommentaires(postId: str):
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT userId, texte, date FROM communityCommentaires WHERE postId=? ORDER BY date ASC", (postId,)).fetchall()
        con.close()
        if rows:
            return {"commentaires": [{"uid": r[0][:8], "texte": r[1], "date": r[2]} for r in rows]}
    except:
        pass
    return {"commentaires": commentairesMemoire.get(postId, [])}
@app.get("/api/community/questions")
def communityQuestions():
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT question, salon, date FROM communityPosts WHERE question != '' ORDER BY date DESC LIMIT 20").fetchall()
        con.close()
        return {"questions": [{"q": r[0], "salon": r[1], "date": r[2]} for r in rows]}
    except:
        return {"questions": []}
@app.get("/api/community/salons")
def communitySalons():
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT salon, COUNT(*) FROM communityPosts GROUP BY salon ORDER BY COUNT(*) DESC").fetchall()
        con.close()
        if rows:
            return {"salons": [{"nom": r[0], "count": r[1]} for r in rows]}
    except:
        pass
    compte = {}
    for p in postsMemoire:
        s = p.get("salon", "Discussion libre")
        compte[s] = compte.get(s, 0) + 1
    return {"salons": [{"nom": k, "count": v} for k, v in compte.items()]}
@app.get("/api/community/astuces")
def communityAstuces():
    return [{"t": "Vente WhatsApp", "c": "Réponds en moins de 5 minutes, avec prix clair et photo."}, {"t": "Code", "c": "Teste ton code petit à petit, ne change pas tout d un coup."}, {"t": "Maths", "c": "Montre les étapes, puis vérifie avec le calcul inverse."}, {"t": "DreamWeaver", "c": "Décris ton monde avec les sens, puis choisis Zoom, Montagnes ou Personnage."}, {"t": "Mémoire", "c": "Dis Oui pour graver, Non pour corriger, jamais de contradiction."}]
@app.get("/api/community/top")
def communityTop():
    try:
        con = getCon("memoire.db")
        rows = con.execute("SELECT userId, COUNT(*) FROM communityPosts GROUP BY userId ORDER BY COUNT(*) DESC LIMIT 10").fetchall()
        con.close()
        if rows:
            return [{"uid": r[0][:8], "count": r[1]} for r in rows]
    except:
        pass
    compte = {}
    for p in postsMemoire:
        uid = p.get("userId", "anon")
        compte[uid] = compte.get(uid, 0) + 1
    liste = sorted(compte.items(), key=lambda x: x[1], reverse=True)[:10]
    return [{"uid": k[:8], "count": v} for k, v in liste]
@app.post("/api/community/pont-anonyme")
async def pontAnonyme(req: Request):
    d = await req.json()
    question = nettoyerTexte(str(d.get("question", d.get("q", ""))))
    salon = str(d.get("salon", "") or "").strip()
    if not question:
        return {"ok": False, "message": "Chef, écris ta question pour la communauté."}
    if not salon:
        salon = devinerThemeServeur(question)
    reponse = appelerCerveau("Tu es ADRYNX communauté. Réponds à cette question en mode spécialiste, simple, avec action concrète. Question : " + question, "general", "communaute")
    if not reponse:
        reponse = "Chef, bonne question sur " + salon + ". Action concrète : dis moi un exemple, je te fais un plan pas à pas."
    postId = uuid.uuid4().hex
    try:
        con = getCon("memoire.db")
        con.execute("INSERT INTO communityPosts VALUES (?,?,?,?,?,?,?,?)", (postId, "anonyme", salon, question, reponse[:2000], 1, 0, maintenant()))
        con.commit()
        con.close()
    except:
        pass
    postsMemoire.append({"userId": "anonyme", "q": question, "r": reponse[:2000], "salon": salon, "date": maintenant(), "id": postId, "anonyme": 1})
    return {"ok": True, "salon": salon, "id": postId, "reponse": reponse[:2000]}
