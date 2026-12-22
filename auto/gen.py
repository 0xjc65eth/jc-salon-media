import json,subprocess,os
F="".join(f"@font-face{{font-family:{n};font-weight:{w};src:url({f}-latin-{w}-normal.woff2)}}" for n,f,w in [("P","playfair-display",700),("P","playfair-display",600),("M","montserrat",500),("M","montserrat",600),("M","montserrat",700)])
D=[
("2026-12-23",None,"Avant les fêtes","Un brushing<br>qui tient ses<br>promesses","Shampoing inclus.<br>Avec ou sans rendez-vous, selon disponibilités.","Dès 30 €"),
("2026-12-24",None,"24 décembre","Joyeux<br>réveillon !","Toute l’équipe vous souhaite<br>une très belle soirée.","Salon fermé le 26/12"),
("2026-12-25",None,"25 décembre","Joyeux<br>Noël !","Merci de votre confiance cette année.","Fermé demain, 26/12"),
("2026-12-26",None,"26 décembre","Le salon est<br>fermé<br>aujourd’hui","Vous pouvez réserver en ligne 24 h/24.","De retour demain dès 9 h"),
("2026-12-27",None,"Bon à savoir","Oui, on ouvre<br>le dimanche","Coiffure, ongles et épilation<br>au cœur du Quartier Européen.","9 h – 20 h"),
("2026-12-28","bg.jpg","Onglerie","Semi-permanent<br>mains","Mise en forme et pose de la couleur.<br>Dépose non incluse.","42 €"),
("2026-12-29",None,"Notre spécialité","Lissage<br>brésilien","Shampoing adapté, soin et finition inclus.<br>Diagnostic avant chaque lissage.","Dès 135 €"),
("2026-12-30",None,"Coloration","Balayage<br>complet","Patine, shampoing, masque<br>et brushing inclus. Coupe non incluse.","Dès 135 €"),
("2026-12-31",None,"31 décembre","Bonne fin<br>d’année !","On se retrouve très vite<br>pour vos envies de 2027.","Fermé demain, 01/01"),
("2027-01-01",None,"1er janvier","Bonne<br>année 2027 !","Nouvelle coupe, nouvelle couleur ?<br>Dites-nous tout en message.","De retour demain dès 9 h"),
("2027-01-02",None,"Messieurs","Coupe homme,<br>avec ou<br>sans barbe","Shampoing et finition inclus.<br>Coupe seule : 25 €","Coupe + barbe 33 €"),
("2027-01-03","bg.jpg","Merci","Votre avis<br>compte","Cherchez JC Hair Studio’s 62 sur Google,<br>puis « Donner un avis ».","30 secondes suffisent"),
("2027-01-04","gel.jpg","Onglerie","BIAB sur<br>ongles naturels","Un gainage pour renforcer l’ongle.<br>Sans rallongement ni couleur.","62 €"),
("2027-01-05",None,"Extensions","Longueur<br>ou volume ?","Envoyez-nous une photo de vos cheveux<br>et du résultat souhaité.","Devis WhatsApp 0470 81 83 80"),
]
os.makedirs("out",exist_ok=True)
for d,bg,k,t,l,b in D:
    ph=f'<div class=ph style="background-image:url({bg})"></div>' if bg else '<div class=orn></div>'
    top=770 if bg else 610
    h=f'''<meta charset=utf-8><style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:#0b0b0b;color:#fff;font-family:M;position:relative;overflow:hidden}}
.ph{{position:absolute;top:0;width:1080px;height:770px;background-size:cover;background-position:center 25%}}.ph:after{{content:"";position:absolute;inset:0;background:linear-gradient(#0b0b0bbb 0,#0b0b0b33 35%,#0b0b0b22 60%,#0b0b0b 100%)}}
.orn{{position:absolute;inset:0;background:radial-gradient(circle at 50% 8%,#3a2c0e 0,#0b0b0b 48%)}}
.br{{position:absolute;top:275px;width:100%;text-align:center;font:600 40px P;letter-spacing:5px;text-shadow:0 2px 14px #000}}
.c{{position:absolute;left:80px;right:80px;top:{top}px;text-align:center}}.k{{font-weight:600;font-size:38px;color:#e8c05a}}h1{{font:700 112px/1.08 P;margin-top:28px}}
.l{{font-weight:500;font-size:40px;line-height:1.45;margin-top:38px;color:#eee}}.b{{display:inline-block;margin-top:52px;background:#d9ae45;color:#0b0b0b;font-weight:700;font-size:50px;padding:26px 48px;border-radius:20px;white-space:nowrap}}
.f{{position:absolute;bottom:350px;width:100%;text-align:center;font-weight:500;font-size:32px;color:#cfcfcf;line-height:1.5}}</style>{ph}<div class=br>JC HAIR STUDIO’S 62</div>
<div class=c><div class=k>{k}</div><h1>{t}</h1><div class=l>{l}</div><div class=b>{b}</div></div><div class=f>Réservez sur Planity ou Salonkee<br>Rue des Éburons 25, Bruxelles</div>'''
    open("t.html","w").write(h)
    subprocess.run("google-chrome --headless=new --no-sandbox --hide-scrollbars --allow-file-access-from-files --window-size=1080,1920 --virtual-time-budget=2000 --screenshot=t.png t.html".split(),capture_output=True)
    subprocess.run(["convert","t.png","-quality","92",f"out/{d}.jpg"])
