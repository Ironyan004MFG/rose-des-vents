import random,json,itertools,re
random.seed(1492)
def W(s): return [x.strip() for x in s.replace("\n"," ").split(",") if x.strip()]
def combos(A,B,filt=None,cap=None):
    out=[]
    for a in A:
        for b in B:
            n=a+b
            if b.startswith("-"): n=a+b
            n=n[0].upper()+n[1:]
            if filt and not filt(a,b,n): continue
            out.append(n)
    return out
def pick(L,k,excl=set()):
    L=[x for x in dict.fromkeys(L) if x not in excl]
    assert len(L)>=k,(len(L),k,L[:5])
    return random.sample(L,k)
V="aeiouyéèêëïîôûœ"
OKC=("ndr","str","thr","rth","nth","lth","rch","sch","ldr","rkh","ngr","mbr","ntr","ltr","rdr","rst","nst")
def okn(a,b,n):
    n2=n.lower()
    if "-" not in b and " " not in b:
        if a and b and a[-1].lower() in V and b[0].lower() in V:return False
        c=re.findall(r"[bcdfgjklmnpqrstvwxz]{3,}",n2)
        if any(x not in OKC for x in c):return False
        if re.search(r"(..)\1",n2):return False
        if re.search(r"([aeiouy])\1",n2):return False
    if re.search(r"(.)\1\1",n2):return False
    if len(n.replace("-",""))<3 or len(n)>16:return False
    if a.lower().rstrip("-")==b.lower().lstrip("-"):return False
    return True
def gcomp(nm,nf,adj):
    out=[]
    for n in nm:
        for a in adj:out.append(n+"-"+a[0])
    for n in nf:
        for a in adj:out.append(n+"-"+a[1])
    return out
def A(s):return [tuple(x.split("/")) if "/" in x else (x,x) for x in W(s)]
R={}
# ---------- HUMAIN ----------
hm=W("""Aldric, Ambroise, Anselme, Arnaud, Aubin, Aymeric, Barnabé, Basile, Baudouin, Benoît, Bérenger, Bertrand, Blaise, Brice, Clovis, Côme, Conrad, Corentin, Cyprien, Damien, Denis, Dorian, Edmond, Édouard, Emeric, Enguerrand, Éloi, Ernaut, Étienne, Évrard, Fabien, Fernand, Florent, Foulques, Gaspard, Gaston, Gauthier, Gauvain, Geoffroy, Gérald, Gervais, Gilbert, Godefroy, Grégoire, Guérin, Guillaume, Hector, Henri, Herbert, Hugues, Humbert, Ignace, Isidore, Jacquemin, Jehan, Joachim, Joris, Josselin, Lambert, Landry, Laurent, Léandre, Léon, Lothaire, Lucien, Mahieu, Marius, Mathis, Mathurin, Milo, Nestor, Norbert, Octave, Odon, Olivier, Osric, Pépin, Perceval, Philémon, Raoul, Raymond, Renaud, Roland, Rolf, Rodrigue, Sigebert, Simon, Tancrède, Thibaut, Tristan, Urbain, Valentin, Victor, Yvain, Garrick, Harlan, Jorah, Kellan, Torvald, Halvar, Wendel, Corwin, Darian, Edric, Gérard, Martin""")
hf=W("""Adélaïde, Adèle, Agathe, Agnès, Aliénor, Alix, Armelle, Aude, Aurore, Avoie, Béatrix, Bérengère, Blanche, Brune, Catherine, Cécile, Clémence, Colombe, Constance, Cunégonde, Delphine, Douce, Edwige, Éléonore, Elsa, Emma, Ermengarde, Esclarmonde, Esther, Eudoxie, Faustine, Flavie, Gisèle, Guenièvre, Gwenaëlle, Héloïse, Hermine, Hildegarde, Iseult, Isabeau, Isaure, Jacquette, Jehanne, Judith, Juliane, Katell, Laure, Léonie, Liliane, Linette, Lucienne, Mahaut, Marguerite, Marion, Mathilde, Mélisande, Mélusine, Millicent, Morgane, Nadège, Ninon, Odile, Ophélie, Oriane, Pernelle, Perrine, Philippa, Quentine, Richilde, Rosalie, Roxane, Sabine, Salomé, Séverine, Sibylle, Solène, Tiphaine, Ursule, Valentine, Vérane, Viviane, Wilma, Ysolde, Yolande, Ysabel, Zéphyrine, Gersende, Églantine, Bertille, Clothilde, Domitille, Ermeline, Fleur, Hersende, Marjolaine, Ombeline, Pétronille, Rixende, Sidonie, Théodora, Thessaly, Ysaline, Anouk, Berthe""")
hpre=W("Brise, Pierre, Haute, Noir, Blanc, Fer, Mont, Val, Roche, Bois, Clair, Grand, Beau, Long, Court, Vieux, Rouge, Gris, Sombre, Vif, Bel, Fort, Dur, Franc")
hsuf=W("fer, mont, val, roche, bois, lame, feu, pré, champ, lac, vent, pierre, cœur, main, rive, tour, fort, bourg, lune, castel, combe, fontaine, garde, lance")
hmet=W("Tisserand, Meunier, Charron, Tonnelier, Fauconnier, Chandelier, Mercier, Boulanger, Bouvier, Chapelier, Fournier, Pelletier, Tanneur, Vigneron, Batelier, Marchal, Sellier, Cordier, Potier, Bûcheron, Lesage, Deschamps, Dubois, Duval, Lamothe, Leclerc, Delacroix, Beaulieu, Desmarais, Fontaine")
R["humain"]={"m":(_m:=pick(hm,100)),"f":pick(hf,100,set(_m)),"n":pick(hmet+combos(hpre,hsuf,okn),200)}
# ---------- ELFE ----------
em=combos(W("Ae, Ar, Ca, El, Ga, Il, Mi, Na, Ra, Sa, Tha, Va, Fae, Gal, Lae, Syl, Thi, Quel, Ere, Cel, Lor, Ad, Ber, Hal, Ivel"),W("dor, las, ril, van, thas, rion, lon, dil, nor, mir, ron, rel, drim, thin, var, rian, lis"),okn)
ef=combos(W("Ae, Ana, Bae, Dru, Ena, Fela, Ia, Jele, Kei, Lia, Mia, Nai, Qui, Sa, Sha, Thi, Vala, Xan, Ysi, Cae, Eli, Lae, Syl, Ara, Nae"),W("ra, wyn, lia, eth, iel, anna, driel, ssa, ine, ara, enne, ielle, rae, lis, ndra, nwe, thae"),okn)
en=combos(W("Ama, Gala, Holi, Lia, Mel, Nai, Sia, Xil, Ila, Iro, Thea, Eve, Ari, Cas, Fen, Ilph, Lio, Quil, Sil, Tor"),W("kiir, nodel, mel, thalor, amne, lo, nalor, ndri, phanis, vynn, rion, eth, dor, sar, ithil, aerth, valen"),okn)
R["elfe"]={"m":(_m:=pick(em,100)),"f":pick(ef,100,set(_m)),"n":pick(en,200)}
# ---------- NAIN ----------
nm=combos(W("Thor, Bal, Dur, Gim, Har, Bru, Dai, Ror, Kil, Fli, Mor, Ulf, Tor, Gar, Bof, Ebe, Gron, Ov, Rur, Vond, Tak, Ad, Eber, Os, Bar"),W("in, ak, rek, dal, grim, rin, bur, gar, dok, nar, mund, ik, gor, dun, rak, vir"),okn)
nf=combos(W("Hel, Dag, Ama, Bard, Eld, Gun, Kat, Rii, San, Tor, Vis, Ild, Hlin, Fal, Mar, Os, Gur, Bru, Thyr, Ker, Dis, Lif, Ris, Aud, Ing"),W("ja, na, ra, dis, hild, bera, eth, wyn, run, grid, dra, ka, ga, vild, ella, dis"),okn)
nn=gcomp(W("Marteau, Bouclier, Roc, Fer, Granit, Cuivre, Acier, Charbon, Tonnerre, Heaume"),W("Barbe, Enclume, Pierre, Forge, Hache, Mine, Gemme, Pioche, Braise, Cotte"),A("Fendu/Fendue, Ardent/Ardente, Noir/Noire, d'Or/d'Or, de-Fer/de-Fer, de-Pierre/de-Pierre, Brun/Brune, Fier/Fière, Dur/Dure, Sombre/Sombre"))+combos(W("Brise, Fend, Forge, Frappe, Taille, Garde"),W("roc, fer, pierre, mont, enclume, granit, gemme, bronze, acier, cuivre"),okn)
R["nain"]={"m":(_m:=pick(nm,100)),"f":pick(nf,100,set(_m)),"n":pick(nn,200)}
# ---------- HALFELIN ----------
lm=combos(W("Al, Bil, Cad, Eld, Gar, Lyl, Mil, Os, Per, Ros, Wel, Fin, Mer, Pip, Sam, Tob, Ful, Bram, Cor, Hob, Dod, Wil, Ned, Lot, Ferd"),W("ton, bo, dric, don, rett, le, lo, born, co, wise, ric, by, kin, wick, mer, rin"),okn)
lf=combos(W("An, Cal, Cor, Eu, Kith, Lav, Ner, Ver, Sera, Mel, Pri, Ros, Dai, Lil, Mar, Bel, Pea, Ruby, Tan, Fil, Gil, Wil, Pop, Myr, Hol"),W("dra, lie, rin, ri, inia, ly, na, y, ie, isa, ella, sy, wyn, la, bell, ette"),okn)
ln=gcomp(W("Pied, Bouton, Tonneau, Trèfle, Chaume, Beurre, Thé, Miel, Panier, Gâteau, Fossé, Ruisseau"),W("Pomme, Herbe, Noisette, Brindille, Mousse, Galette, Colline, Feuille, Tarte, Haie, Prune, Bouteille"),A("Agile/Agile, Léger/Légère, Doux/Douce, Rond/Ronde, Gai/Gaie, Chaud/Chaude, Joyeux/Joyeuse, Dodu/Dodue, Vert/Verte, Doré/Dorée"))
R["halfelin"]={"m":(_m:=pick(lm,100)),"f":pick(lf,100,set(_m)),"n":pick(ln,200)}
# ---------- GNOME ----------
gm=combos(W("Al, Bod, Bren, Dim, Eld, Fon, Gim, Glim, Jeb, Kel, Nam, Orr, Rond, Sin, War, Zook, Fizz, Tink, Wren, Bix, Nib, Quip, Pock, Zan, Dab"),W("ston, dinock, dle, ble, kin, rick, wick, bo, zle, fonkin, dinkle, bar, nock, pip, gle, ber"),okn)
gf=combos(W("Bimp, Bree, Carl, Don, Ella, Lilli, Lor, Nis, Nyx, Oda, Orla, Roy, Tana, Wax, Zan, Pip, Fizz, Twi, Kip, Mim, Sprock, Tilly, Bim, Lux, Zee"),W("pernell, na, lin, ella, yssa, wick, ble, ix, ette, ara, ina, bell, dle, sy, zy, pa"),okn)
gn=combos(W("Tourne, Roue, Rouage, Clic, Boulon, Vis, Ressort, Cuivre, Pétille, Siffle, Bricole, Cogne, Brille, Lustre, Bidouille, Mèche, Étincelle, Grince, Remonte, Ronronne"),W("vrille, -à-Rebours, boulon, flamme, pétard, goupille, caillou, fusée, bidule, clou, machin, sifflet, cliquet, ressort, rouet, poulie, loupe, fil"),okn)
R["gnome"]={"m":(_m:=pick(gm,100)),"f":pick(gf,100,set(_m)),"n":pick(gn,200)}
# ---------- ORC / DEMI-ORC ----------
om=combos(W("Dench, Feng, Gell, Hen, Holg, Imsh, Keth, Krusk, Mhur, Ront, Shump, Thok, Grom, Brak, Durz, Gash, Mog, Rag, Zug, Gorb, Kar, Ulg, Varg, Tusk, Nar"),W(", ak, ar, ash, uk, og, nar, gul, rash, dush, ok, ur, gor, mak, ruk, zar"),okn)
of=combos(W("Bag, Emen, Kans, Myev, Neeg, Ovak, Own, Shaut, Suth, Vol, Yevel, Grish, Urs, Zor, Mog, Kreg, Shel, Agr, Bolg, Gru, Hrag, Lag, Murz, Rhaz, Vash"),W("a, ka, ra, sha, gra, ul, nka, za, ya, ha, ga, ira, ok, ulla, ka, ena"),okn)
on=gcomp(W("Crâne, Croc, Poing, Os, Sang, Fer, Roc, Ventre, Œil, Fléau, Cuir"),W("Hache, Cendre, Dent, Griffe, Mâchoire, Corne, Lame, Peau, Masse"),A("Fendu/Fendue, Brisé/Brisée, Noir/Noire, Sanglant/Sanglante, Rouge/Rouge, Cassé/Cassée, Tranchant/Tranchante, Hurlant/Hurlante, Brûlé/Brûlée, Gris/Grise, Sauvage/Sauvage, Rongé/Rongée, Balafré/Balafrée, Sombre/Sombre, Dur/Dure, de-Fer/de-Fer, de-Pierre/de-Pierre, Pourri/Pourrie"))
R["orc"]={"m":(_m:=pick(om,100)),"f":pick(of,100,set(_m)),"n":pick(on,200)}
# ---------- TIEFFELIN ----------
tm=combos(W("Ak, Am, Bar, Dam, Ek, Iad, Kai, Leu, Mor, Pel, Ska, Mel, Zar, Vor, Mal, Az, Bel, Cas, Dra, Xer, Nar, Sol, Thal, Rav, Ix"),W("menos, non, akas, akos, emon, os, ricas, amon, ech, oth, ius, phel, goth, iel, aris, eus"),okn)
tf=combos(W("Akta, Anak, Bris, Cri, Dama, Ea, Kal, Leri, Maka, Nem, Oria, Phel, Rie, Zel, Ves, Lil, Ash, Mor, Sel, Nyx, Ila, Ozr, Vel, Xyl, Yra"),W("is, eia, lla, issa, ith, eya, ora, aria, ane, ia, ix, iel, ova, ith, ra, ssa"),okn)
tvert=W("Ardeur, Audace, Chant, Désir, Espoir, Gloire, Hymne, Idéal, Joie, Merci, Pitié, Quête, Rêve, Ruine, Tourment, Vertu, Peine, Prière, Silence, Destin")
tn=combos(W("Cendre, Braise, Soufre, Ombre, Corne, Flamme, Sombre, Fumée, Charbon, Nuit, Cuivre, Pourpre, Tison, Fiel, Orage"),W("lune, vent, cœur, main, sang, pierre, feu, voile, rive, croc, lame, larme, aile, chant, fer, épine, braise, nuit"),okn)
R["tieffelin"]={"m":(_t:=pick(tm,90))+pick(tvert[:10],10),"f":pick(tf,90,set(_t))+pick(tvert[10:],10),"n":pick(tn,200)}
# ---------- DRAKÉIDE ----------
dm=combos(W("Arj, Bal, Bhar, Don, Ghe, Hesk, Kriv, Med, Nad, Pand, Pat, Rhog, Shed, Tarh, Tor, Vor, Kel, Rax, Zor, Gar, Drak, Sith, Mor, Vel, Kav"),W("han, asar, ash, aar, esh, ian, inn, jed, arr, un, in, ath, or, ax, ion, inth"),okn)
df=combos(W("Akr, Bir, Dar, Far, Har, Hav, Jhe, Kav, Kor, Mish, Nal, Per, Rai, Sor, Thav, Uad, Sur, Kri, Vyr, Zha, Ess, Ilth, Orr, Shel, Yth"),W("a, ideth, aia, ann, ilar, inn, aa, ra, ith, ex, is, ava, enne, ira, ys, ala"),okn)
dn=combos(W("Cleth, Daar, Delm, Fenk, Kepesh, Kerr, Kimb, Myast, Nem, Prex, Shest, Yarj, Ophin, Turn, Vyth, Zor, Ixil, Sarth, Vrek, Morth"),W("tinthiallor, dendrian, irev, sacas, enkas, kmolik, hylon, athurak, monis, ijandilin, alliath, erigax, rath, orvex, issar, uthar"),okn)
R["drakeide"]={"m":(_m:=pick(dm,100)),"f":pick(df,100,set(_m)),"n":pick(dn,200)}
# ---------- GOLIATH ----------
gom=combos(W("Au, Eg, Ga, Ke, Ku, Ma, Pa, Tha, Tho, Ut, Vi, Ili, Ori, Lo, Ka, Ro, Sa, Ne, Ta, Ve, Mo, Thu, Ky, Be, Gu"),W("kan, lath, uth, oth, lk, avu, lai, tham, hal, mak, ro, nu, kal, ran, vok, dor"),okn)
gof=combos(W("Au, Eg, Ga, Ke, Ku, Ma, Pa, Tha, Tho, Ut, Vi, Ili, Ori, Lo, Ka, Ro, Sa, Ne, Ta, Ve, Mo, Thu, Ky, Be, Gu"),W("nea, ani, una, ia, ela, ena, ali, aga, ri, ola, ika, ese, lu, ana, ira, sha, vela, tha, ki, lani, mara"),okn)
gon=combos(W("Ana, Ela, Gatha, Kala, Katho, Kolae, Ogo, Thuli, Thunu, Vai, Ola, Gile, Nathi, Kanu, Aga"),W("kalathai, nithino, kanathi, giano, -Olavi, gileana, lakanu, aga, kalathi, mei-Laga, vanu, thino, ruk, vaneia, -Tharak, loa"),okn)
R["goliath"]={"m":pick(gom,100,set()),"f":pick(gof,100,set(R.get("x",[]))),"n":pick(gon,200)}
R["goliath"]["f"]=[x for x in R["goliath"]["f"] if x not in R["goliath"]["m"]]
while len(R["goliath"]["f"])<100:
    c=random.choice(gof)
    if c not in R["goliath"]["f"] and c not in R["goliath"]["m"]:R["goliath"]["f"].append(c)
# ---------- AASIMAR ----------
am=combos(W("Ara, Cel, Era, Gab, Isa, Lum, Mic, Ori, Rae, Ser, The, Ur, Zah, Ael, Io, Elo, Nar, Sol, Val, Ith, Az, Cas, Ema, Hal, Pel"),W("el, iel, ion, as, ael, or, an, us, ir, eon, ariel, iah, en, ias, othiel, imar"),okn)
af=combos(W("Ara, Cel, Era, Gab, Isa, Lum, Mic, Ori, Rae, Ser, The, Ur, Zah, Ael, Io, Elo, Nar, Sol, Val, Ith, Az, Cas, Ema, Hal, Pel"),W("iela, a, ine, ia, ielle, ara, is, ena, ae, ys, iane, ora, elle, ysse, ithe, ilia"),okn)
af=[x for x in af if x not in am]
an=combos(W("Aube, Clair, Sol, Lumi, Astre, Haute, Blanche, Or, Saint, Ciel, Douce, Sereine, Pure, Vraie, Grâce"),W("lumière, flamme, jour, rive, voix, cœur, lune, pré, mont, val, lance, garde, prière, chant, rayon, ciel, sainte"),okn)
R["aasimar"]={"m":(_m:=pick(am,100)),"f":pick(af,100,set(_m)),"n":pick(an,200)}
# ---------- GOBELIN ----------
bm=combos(W("Gr, Sn, Sk, Kr, Bl, Dr, Gl, Pr, Fl, Wr, Nib, Ruk, Yip, Zag, Spl, Tw, Grub, Snik, Bog, Mib, Pox, Rat, Gub, Skw, Nub"),W("ik, ak, ub, ib, ok, izz, ag, ugg, ex, op, itch, eep, uk, aff, um, ot"),okn)
bf=combos(W("Gr, Sn, Sk, Kr, Bl, Dr, Gl, Pr, Fl, Wr, Nib, Ruk, Yip, Zag, Spl, Tw, Grub, Snik, Bog, Mib, Pox, Rat, Gub, Skw, Nub"),W("a, ka, ix, ee, ia, izza, et, ina, iggle, etta, ippa, uzza, elle, ika, oo, ynn"),okn)
bn=gcomp(W("Nez, Croc, Pied, Doigt, Ventre, Œil, Ongle, Genou"),W("Dent, Oreille, Patte, Griffe, Bouche, Tête, Queue, Verrue"),A("Cassé/Cassée, Pourri/Pourrie, Crochu/Crochue, Fêlé/Fêlée, Tordu/Tordue, Gluant/Gluante, Mou/Molle, Sale/Sale, Pointu/Pointue, Pelé/Pelée, Morveux/Morveuse, Rouge/Rouge, Vert/Verte, Sec/Sèche, Plat/Plate, Croche/Croche"))
R["gobelin"]={"m":(_m:=pick(bm,100)),"f":pick(bf,100,set(_m)),"n":pick(bn,200)}
# ---------- FIRBOLG ----------
fm=combos(W("Ael, Bran, Dar, Eir, Fen, Gor, Hol, Mor, Thal, Cor, Ivr, Lum, Orl, Rhen, Sav, Tor, Ul, Vel, Wyr, Ys, Ald, Ber, Dun, Glen, Har"),W("an, ok, wyn, en, dor, lin, rik, ath, mond, gal, wald, ric, nor, bar, eth, um"),okn)
ff=combos(W("Ael, Bran, Dar, Eir, Fen, Gor, Hol, Mor, Thal, Cor, Ivr, Lum, Orl, Rhen, Sav, Tor, Ul, Vel, Wyr, Ys, Ald, Ber, Dun, Glen, Har"),W("a, wen, ia, eth, ara, ine, ys, ella, ra, ina, ith, enne, ula, ae, owyn, ia"),okn)
ff=[x for x in ff if x not in fm]
fn=gcomp(W("Chêne, Lichen, Saule, Gland, Lierre, Bouleau, Tronc, Sentier"),W("Mousse, Racine, Écorce, Feuille, Ronce, Fougère, Bruyère, Sève, Brume, Rosée"),A("Gris/Grise, Profond/Profonde, Ancien/Ancienne, Doux/Douce, Vert/Verte, Moussu/Moussue, Tranquille/Tranquille, Sage/Sage, Lent/Lente, d'Argent/d'Argent, du-Val/du-Val, des-Bois/des-Bois, Haut/Haute, Vif/Vive, Paisible/Paisible, Clair/Claire"))
R["firbolg"]={"m":(_m:=pick(fm,100)),"f":pick(ff,100,set(_m)),"n":pick(fn,200)}
# ---------- TORTLE ----------
om2=combos(W("Ba, Da, Ga, Ja, Ki, Kru, Li, Lo, No, Nu, O, Plo, Que, Quo, Ti, U, Wa, Xe, Xo, Yo, Mo, Pu, Ru, Sa, Ta"),W("ka, mu, r, ppa, nlek, ll, m, p, rtle, lka, lo, qwat, e, g, tt, bor"),okn)
of2=combos(W("Ba, Da, Ga, Ja, Ki, Kru, Li, Lo, No, Nu, O, Plo, Que, Quo, Ti, U, Wa, Xe, Xo, Yo, Mo, Pu, Ru, Sa, Ta"),W("la, mi, na, ppi, nlee, lla, mia, pa, rta, lki, loa, qwi, ee, gi, tta, bi"),okn)
of2=[x for x in of2 if x not in om2]
tn2=gcomp(W("Bec, Galet, Récif, Corail, Sable, Rocher, Coquillage, Courant"),W("Carapace, Écaille, Coquille, Nageoire, Vague, Marée, Algue, Écume, Lagune, Grève"),A("Moussu/Moussue, Lent/Lente, Dur/Dure, Sage/Sage, Patient/Patiente, Ancien/Ancienne, Fendu/Fendue, Rond/Ronde, Vert/Verte, Salé/Salée, Doux/Douce, Clair/Claire, Tranquille/Tranquille, Brun/Brune, Serein/Sereine, Paisible/Paisible"))
R["tortle"]={"m":(_m:=pick(om2,100)),"f":pick(of2,100,set(_m)),"n":pick(tn2,200)}
# ---------- OUTERWORLDER ----------
ow_m=W("""James, Liam, Noah, Lucas, Mateo, Diego, Santiago, Carlos, Luis, Pedro, João, Rafael, Marco, Luca, Giovanni, Hans, Lukas, Jan, Piotr, Ivan, Dmitri, Nikolai, Ahmed, Mohamed, Omar, Youssef, Karim, Hassan, Ali, Reza, Arjun, Rohan, Vikram, Aarav, Ravi, Wei, Jun, Hiroshi, Kenji, Takeshi, Haruto, Min-jun, Ji-ho, Thanh, Minh, Kwame, Kofi, Chinedu, Sipho, Tendai, Oluwaseun, Amadou, Moussa, Yohannes, Mateus, Emre, Mehmet, Kerem, Nikos, Giorgos, Sven, Lars, Erik, Olaf, Mikko, Aleksi, Patrick, Connor, Seán, Kai, Wiremu, Ethan, Michael, David, Daniel, Samuel, Benjamin, Gabriel, Antoine, Mathieu, Félix, Jérémie, Kevin, Tyler, Jamal, André, Malik, Jesús, Alejandro, Fernando, Ricardo, Hugo, Tomás, Ibrahim, Yusuf, Tariq, Sanjay, Deepak, Bao, Hao, Ren, Sora, Yuto, Darius, Cyrus, Kian, Jakub, Matěj, Bogdan, Andrei, Florin, Arash""")
ow_f=W("""Emma, Olivia, Sophia, Isabella, Camila, Valentina, Lucía, Sofía, María, Ana, Beatriz, Mariana, Giulia, Chiara, Francesca, Anna, Lena, Hanna, Zofia, Katarzyna, Olga, Natalia, Svetlana, Fatima, Aisha, Leila, Yasmin, Nour, Zahra, Mariam, Priya, Ananya, Diya, Kavya, Meera, Mei, Lina, Xiu, Yuki, Sakura, Hana, Aiko, Ji-woo, Seo-yeon, Linh, Mai, Amara, Ama, Nia, Zainab, Thandiwe, Chiamaka, Fatou, Aminata, Makeda, Selam, Elif, Zeynep, Ayşe, Eleni, Ingrid, Astrid, Freya, Saga, Aino, Siobhan, Niamh, Aoife, Moana, Aroha, Ava, Mia, Chloé, Léa, Camille, Juliette, Gabrielle, Rosalie, Florence, Maude, Jessica, Ashley, Brianna, Keisha, Imani, Guadalupe, Ximena, Renata, Paula, Inés, Carmen, Noor, Samira, Rania, Shreya, Pooja, Ling, Rin, Mio, Shirin, Parisa, Roya, Tereza, Eliška, Ioana, Irina""")
ow_n=W("""Smith, Johnson, Brown, Wilson, Taylor, Martin, Tremblay, Gagnon, Roy, Côté, Bouchard, Gauthier, Morin, Lavoie, Fortin, Pelletier, Bélanger, Lévesque, Dubois, Lefebvre, Moreau, Laurent, Garcia, Rodríguez, Martínez, Hernández, López, González, Pérez, Sánchez, Ramírez, Torres, Flores, Rivera, Gómez, Díaz, Silva, Santos, Oliveira, Souza, Costa, Pereira, Almeida, Ferreira, Rossi, Russo, Ferrari, Esposito, Bianchi, Romano, Colombo, Ricci, Müller, Schmidt, Schneider, Fischer, Weber, Meyer, Wagner, Becker, Hoffmann, Novak, Kowalski, Nowak, Wiśniewski, Dvořák, Horváth, Popescu, Ionescu, Ivanov, Smirnov, Petrov, Volkov, Sokolov, Kuznetsov, Kovalenko, Shevchenko, Jensen, Hansen, Nielsen, Andersson, Johansson, Larsen, Eriksson, Virtanen, Korhonen, O'Brien, Murphy, Kelly, Walsh, MacLeod, Campbell, Jones, Davies, Evans, Papadopoulos, Georgiou, Yılmaz, Kaya, Demir, Şahin, Haddad, Khalil, Mansour, Nasser, Saleh, Hosseini, Ahmadi, Rezaei, Cohen, Levi, Mizrahi, Mensah, Owusu, Boateng, Okafor, Adeyemi, Okonkwo, Nwosu, Diallo, Traoré, Keita, Ndiaye, Kamara, Dlamini, Nkosi, Mokoena, Tesfaye, Haile, Kariuki, Otieno, Mwangi, Patel, Sharma, Singh, Kumar, Gupta, Reddy, Iyer, Nair, Das, Banerjee, Khan, Hussain, Chaudhry, Rahman, Islam, Wang, Li, Zhang, Liu, Chen, Yang, Huang, Zhao, Wu, Zhou, Sato, Suzuki, Takahashi, Tanaka, Watanabe, Ito, Yamamoto, Nakamura, Kobayashi, Kim, Lee, Park, Choi, Jung, Kang, Nguyen, Tran, Le, Pham, Hoang, Reyes, Cruz, Bautista, Mendoza, Aquino, Ngata, Parata, Tupou, Fifita, Kealoha, Yazzie, Begay, Tsosie, Benally, Quispe, Mamani, Huamán, Condori, Okoro, Fernandes, Lindqvist, Berg, Haugen, Svensson, Moretti, Greco, Bruno, Gallo, Caron, Girard, Bergeron, Ouellet""")
R["outerworlder"]={"m":(_m:=pick(ow_m,100)),"f":pick(ow_f,100,set(_m)),"n":pick(ow_n,200)}
for k,v in R.items():
    assert len(v["m"])==100 and len(v["f"])==100 and len(v["n"])==200,(k,len(v["m"]),len(v["f"]),len(v["n"]))
    assert not set(v["m"])&set(v["f"]),(k,set(v["m"])&set(v["f"]))
json.dump(R,open("/home/claude/noms/noms.json","w"),ensure_ascii=False)
print({k:(v["m"][:4],v["f"][:4],v["n"][:5]) for k,v in R.items()})
