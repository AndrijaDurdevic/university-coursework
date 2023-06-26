#Radimo program koji će simulirati trading valuta

import string
from vepar import*

class T(TipoviTokena):
    IF, FOR, ENDL, FUNCTION, POZIV, COUT = 'if', 'for', 'endl', 'function', 'poziv', 'cout'
    OOTV, OZATV, VOTV, VZATV, UOTV, UZATV, MANJE, VECE, JEDNAKO, TOCKAZ, PLUS, MINUS, PUTA, DIJELJENO, NAVODNICI, TOCKA, ZAREZ, AND, DOLLAR = '(){}[]<>=;+-*/".,&$'
    JJEDNAKO, RAZLICITO, KOMENTAR, STRELICA, PPLUS = '==', '!=', '//', '->', '++'
    KAPITAL, KUPOVNA_MOC, TECAJ, VRIJEME = 'kapital', 'kupovna_moc', 'tecaj', 'vrijeme'
    PJEDNAKO, MJEDNAKO = '+=', '-='
    READ, WRITE = 'ocitaj', 'spremi'

    class BROJ(Token):
        #prirodan broj
        def vrijednost(self, mem, unutar): return int(self.sadržaj)
    class BROJ_R(Token):
        #realan broj
        def vrijednost(self, mem, unutar): return float(self.sadržaj)
    class IME(Token):
        def vrijednost(self, mem, unutar): return mem[self]
    class STRING(Token):
        def vrijednost(self, mem, unutar): return self.sadržaj[1:-1]
    

@lexer
def valute_lex(lex):
    for znak in lex:
        if znak.isspace(): lex.zanemari()
        elif znak == '/':
            if lex >= '/':
                lex.pročitaj_do('\n')
                lex.zanemari()
            else:
                yield lex.token(T.DIJELJENO)
        elif znak == '!':
            lex >> '='
            yield lex.token(T.RAZLICITO)
        elif znak == '<':
            yield lex.token(T.MANJE)
        elif znak == '=':
            yield lex.token(T.JJEDNAKO if lex >= '=' else T.JEDNAKO)
        elif znak == '+':
            if lex >= '+':
                yield lex.token(T.PPLUS)
            elif lex >= '=':
                yield lex.token(T.PJEDNAKO)
            else:
                yield lex.token(T.PLUS)
        elif znak == '-':
            if lex >= '>':
                yield lex.token(T.STRELICA)
            elif lex >= '=':
                yield lex.token(T.MJEDNAKO)
            else:
                yield lex.token(T.MINUS)
        elif znak == '"':
            lex.pročitaj_do('"', više_redova=True)
            yield lex.literal_ili(T.STRING)
        elif znak.isdecimal():
            lex * str.isdecimal
            if lex >= '.':
                lex * str.isdecimal
                yield lex.token(T.BROJ_R)
            else:
                yield lex.token(T.BROJ)
        elif znak.isalpha():
            lex * {str.isalnum, '_'}
            yield lex.literal_ili(T.IME)
        else:
            yield lex.literal(T)

### BKG
# start -> naredbe
# naredbe -> naredbe naredba | naredba
# naredba -> ispis TOCKAZ | grananje | petlja | poziv TOCKAZ | function | assign TOCKAZ | adjust TOCKAZ | write TOCKAZ
# write -> WRITE OOTV IME ZAREZ STRING OZATV
# adjust -> IME PJEDNAKO IME | IME PJEDNAKO IME UOTV IME UZATV | IME MJEDNAKO IME UOTV IME UZATV
# assign -> IME JEDNAKO expr | IME JEDNAKO STRING | IME JEDNAKO konstruktor OOTV IME PARAMETRI OZATV
#         | IME JEDNAKO VOTV polja VZATV | IME JEDNAKO READ OOTV STRING OZATV
#         | IME JEDNAKO VRIJEME OOTV IME PLUS IME OZATV |  IME JEDNAKO VRIJEME OOTV IME PLUS IME OZATV
#         | IME JEDNAKO TECAJ OOTV IME PLUS IME OZATV | IME JEDNAKO poziv
#   (broj argumenata se specificira u parseru)
# konstruktor -> KUPOVNA_MOC | KAPITAL | TECAJ | VRIJEME
# polja -> polje polja
# polje -> BROJ STRELICA BROJ_R ZAREZ
#   (expr je samo za operacije na brojevima)
# expr -> OOTV expr OZATV | expr PLUS expr | expr MINUS expr | expr PUTA expr | expr DIJELJENO expr | expr MANJE expr
#         | expr JJEDNAKO expr | expr RAZLICITO expr | MINUS expr | BROJ | IME | BROJ_R | AND IME | IME UOTV IME UZATV | DOLLAR IME
# grananje -> IF OOTV expr OZATV VOTV naredbe VZATV
# petlja -> for VOTV naredbe VZATV
#   (IME u petlji mora imati pridruzen BROJ)
# for -> FOR OOTV IME OZATV
# ispis -> COUT expr | COUT string | COUT ENDL 
# function -> FUNCTION IME OOTV parametri? OZATV VOTOV naredbe VZATV
# parametri -> IME | parametri ZAREZ IME
# poziv -> POZIV IME OOTV argumenti? OZATV
# argumenti -> argument | argumenti ZAREZ argument

class P(Parser):
    def start(p) -> 'Naredbe':
        p.funkcije = Memorija(redefinicija=False)
        #mislim da ne zelimo moc primit prazan kod kao sto je ovdje
        ##ak je tako ocitavat funkije dok ne nademo naredbu...
        naredbe = []
        while not p > KRAJ:
            if p >= T.FUNCTION:
                funkcija = p.funkcija()
                p.funkcije[funkcija.ime] = funkcija
            else:
                naredbe.append(p.naredba())
        return Program(naredbe, p.funkcije)

    def naredba(p) -> 'ispis|grananje|petlja|poziv|assign|dodaj|oduzmi|write':
        if p > T.COUT:
            return p.ispis()
        elif p > T.IF:
            return p.grananje()
        elif p > T.FOR:
            return p.petlja()
        elif p > T.POZIV:
            return p.poziv()
        elif p > T.WRITE:
            return p.write() 
        else:
            #assign i adjust preostali
            ime = p >> T.IME
            #adjust:
            if p > T.PJEDNAKO:
                return p.dodaj(ime)
            if p > T.MJEDNAKO:
                return p.oduzmi(ime)
            #assign:
            p >> T.JEDNAKO
            return p.assign(ime)


    def assign(p, ime) -> 'Assign|izraz|polje|kupovna_moc|kapital|tecaj|vrijeme|read|poziv':
            
            if p > T.VOTV:
                return p.polje(ime)
            elif p > T.KUPOVNA_MOC:
                return p.kupovna_moc(ime)
            elif p > T.KAPITAL:
                return p.kapital(ime)
            elif p > T.TECAJ:
                return p.tecaj(ime)
            elif p > T.VRIJEME:
                return p.vrijeme(ime)
            elif p > T.READ:
                return p.read(ime)
            elif p > T.STRING:
                text = p >> T.STRING
                p >> T.TOCKAZ
                return Assign(ime, text)
            elif p > T.POZIV:
                #? jel ovo dobro?
                return Assign(ime, p.poziv())
            varijabla = p.izraz()
            p >> T.TOCKAZ
            return Assign(ime, varijabla)
    
    def dodaj(p, ime) -> 'Dodaj_vrijeme|Dodaj_tecaj':
        p >> T.PJEDNAKO
        drugo = p >> T.IME
        if p >= T.UOTV:
            #ovo je ime kojem je pridruzeno vrijeme
            time = p >> T.IME
            p >> T.UZATV
            p >> T.TOCKAZ
            return Dodaj_vrijeme(ime, drugo, time)
        else:
            p >> T.TOCKAZ
            return Dodaj_tecaj(ime,drugo)

    def oduzmi(p, ime) -> 'Makni_vrijeme':
        p >> T.MJEDNAKO
        drugo = p >> T.IME
        p >> T.UOTV
        #ovo je ime kojem je pridruzeno vrijeme
        time = p >> T.IME
        p >> T.UZATV
        p >> T.TOCKAZ
        return Makni_vrijeme(ime, drugo, time)


    def funkcija(p) -> 'Funkcija':
        p.imef = p >> T.IME
        p.parametrif = p.parametri()
        atributi = p.imef, p.parametrif
        p >> T.VOTV
        lista = p.blok()
        return Funkcija(*atributi, lista)
    
    def parametri(p) -> 'ime*':
        p >> T.OOTV
        if p >= T.OZATV:
            return []
        param =[p.izraz()]
        while p >= T.ZAREZ:
            param.append(p.izraz())
        p >> T.OZATV
        return param

    def read(p, ime) -> 'Read':
        p >> T.READ
        p >> T.OOTV
        ime_dat = p >> T.STRING
        p >> T.OZATV
        p >> T.TOCKAZ
        return Read(ime, ime_dat)
    
    def write(p) -> 'Write':
        p >> T.WRITE
        p >> T.OOTV
        # ime je ime varijable kojoj smo pridruzili otvaranje datoteke
        naziv = p >> T.STRING
        p >> T.ZAREZ
        poruka = p >> {T.IME, T.BROJ, T.BROJ_R, T.STRING}
        p >> T.OZATV
        p >> T.TOCKAZ
        return Write(naziv, poruka)
    
    #izgleda ok
    def vrati_vrijednost(p) -> 'Vrati_vrijednost':
        ime = p >> T.IME
        return Vrati_vrijednost(ime)
    
    #izgleda ok
    def vrati_valutu(p) -> 'Vrati_valutu':
        ime = p >> T.IME
        return Vrati_valutu(ime)
    
    def pristup_clanu(p, ime) -> 'Pristup_clanu':
        index = p >> T.IME
        p >> T.UZATV
        return Pristup_clanu(ime, index)

# kup_eur = kupovna_moc(kap, tec, t)
    #izgleda ok
    def kupovna_moc(p, ime) -> 'Kupovna_moc':
        p >> T.KUPOVNA_MOC
        p >> T.OOTV
        kapital = p >> T.IME
        p >> T.ZAREZ
        tecaj = p >> T.IME
        p>> T.ZAREZ
        vrijeme = p >> T.IME
        p >> T.OZATV
        p >> T.TOCKAZ
        return Kupovna_moc(ime, kapital, tecaj, vrijeme)

    # t = (23, 1/1/2001)
    # p = {1->2, 2->7.4}
    # tec = tecaj("DAN", t, p)
    # tec = tecaj(neki + neki_drugi)
    #izgleda ok
    def tecaj(p, ime) -> 'Tecaj':
        p >> T.TECAJ
        p >> T.OOTV
        lijevi = p >> T.IME
        if p >= T.PLUS:                    
            desni = p >> T.IME
            p >> T.OZATV
            p >> T.TOCKAZ
            return Zbroji_tecaj(ime, lijevi, desni)
        jedinica_vremena = lijevi
        p >> T.ZAREZ
        vrijeme = p >> T.IME
        p >> T.ZAREZ
        polje = p >> T.IME
        p >> T.OZATV
        p >> T.TOCKAZ
        return Tecaj(ime, jedinica_vremena, vrijeme, polje)
    
# eur = "EUR";
# kap = kapital(7.2, eur);
    def kapital(p, ime):
        p >> T.KAPITAL
        p >> T.OOTV
        iznos = p >> T.IME
        p >> T.ZAREZ
        valuta = p >> T.IME
        p >> T.OZATV
        p >> T.TOCKAZ
        return Kapital(ime, iznos, valuta)
    
    def vrijeme(p, ime) -> 'Zbroji_vrijeme|Oduzmi_vrijeme|Vrijeme':
        p >> T.VRIJEME
        p >> T.OOTV
        #operacije na vremenu
        if p > T.IME:
            jedinica_vremena = p >> T.IME
            p >> T.ZAREZ
            lijevi = p >> T.IME
            if p >= T.PLUS:
                desni = p >= T.IME
                p >= T.OZATV
                p >> T.TOCKAZ
                return Zbroji_vrijeme(ime, jedinica_vremena, lijevi, desni)
            if p >= T.MINUS:
                desni = p >= T.IME
                p >> T.OZATV
                p >> T.TOCKAZ
                return Oduzmi_vrijeme(ime, jedinica_vremena, lijevi, desni)
        #konstruktor
        godina = p >> T.BROJ
        if p >= T.OZATV:
            p >> T.TOCKAZ
            return Vrijeme(ime, godina)
        p >> T.ZAREZ
        mjesec = p >> T.BROJ
        if p >= T.OZATV:
            p >> T.TOCKAZ
            return Vrijeme(ime, godina, mjesec)
        p >> T.ZAREZ
        dan = p >> T.BROJ
        if p >= T.OZATV:
            p >> T.TOCKAZ
            return Vrijeme(ime, godina, mjesec, dan)
        p >> T.ZAREZ
        sat = p >> T.BROJ
        p >> T.OZATV
        p >> T.TOCKAZ
        return Vrijeme(ime, godina, mjesec, dan, sat)

    def blok(p) -> 'Blok|naredba':
        if p >= T.VZATV:
            return Blok([])
        n = [p.naredba()]
        while ...:
            n.append(p.naredba())
            if p > T.VZATV:
                break
        p >> T.VZATV
        return Blok.ili_samo(n)
    
    def polje(p, ime) -> 'Polje':
        p >> T.VOTV
        if p >= T.VZATV:
            return {}
        elementi = {}
        while ...:
            redni = p >> T.BROJ
            p >> T.STRELICA
            elementi[redni] = p >> T.BROJ_R
            if not p >= T.ZAREZ:
                p >> T.VZATV
                break
        p >> T.TOCKAZ
        return Polje(ime, elementi)

    #ok?
    def izraz(p) -> 'Usporedba|aritm':
        prvi = p.aritm()
        if znak := p >= {T.JJEDNAKO, T.RAZLICITO, T.MANJE}:
            drugi = p.aritm()
            return Usporedba(prvi, znak, drugi)
        else:
            return prvi
            
    def aritm(p) -> 'Zbroj|clan':
        clanovi = [p.clan()]
        while ...:
            if p >= T.PLUS:
                clanovi.append(p.clan())
            elif p >= T.MINUS:
                clanovi.append(Suprotan(p.clan()))
            elif p > {T.JJEDNAKO, T.RAZLICITO, T.MANJE}:
                return Zbroj.ili_samo(clanovi)
            elif p > T.OZATV:
                return Zbroj.ili_samo(clanovi)
            else:
                p > T.TOCKAZ
                return Zbroj.ili_samo(clanovi)

    def clan(p) -> 'Umnozak|faktor':
        faktori = [p.faktor()]
        while ...:
            if p >= T.PUTA:
                faktori.append(p.faktor())
            elif p >= T.DIJELJENO:
                faktori.append(Inverz(p.faktor()))
            else:
                break
        return Umnozak.ili_samo(faktori)

    def faktor(p) -> 'Suprotan|faktor|vrati_valutu|vrati_vrijednost|pristup_clanu|izraz':
        if p >= T.MINUS:
            return Suprotan(p.faktor())
        elif p >= T.DOLLAR:
            return p.vrati_valutu()
        elif p >= T.AND:
            return p.vrati_vrijednost()
        elif p > T.IME:
            ime = p >> T.IME
            if p >= T.UOTV:
                return p.pristup_clanu(ime)
            else:
                return DohvatiBroj(ime)
        elif p >= T.OOTV:
            u_zagradi = p.izraz()
            p >> T.OZATV
            return u_zagradi
        elif p > T.BROJ:
            return p >> T.BROJ
        else:
            return p >> T.BROJ_R
    
    #izgleda ok?
    def poziv(p) -> 'Poziv|argumenti':
        kriva_varijabla = SemantičkaGreška('Nevazece ime funkcije')
        p >> T.POZIV
        ime = p >> T.IME
        if ime in p.funkcije:
            funkcija = p.funkcije[ime]
            return Poziv(funkcija, p.argumenti(p.parametrif))
        elif ime == p.imef:
            return Poziv(nenavedeno, p.argumenti(p.parametrif))
        else: raise kriva_varijabla
    
    def argumenti(p, parametri) -> 'tipa*':
        arg = []
        p >> T.OOTV
        for i, parametar in enumerate(parametri):
            if i:
                p >> T.ZAREZ
            varijabla = p >> T.IME
            arg.append(varijabla)
        p >> T.OZATV
        p >> T.TOCKAZ
        return arg
    
    def ispis(p) -> 'IspisiNoviRed|IspisiTekst|IspisiIzraz':
        p >> T.COUT
        if p >= T.ENDL:
            p >> T.TOCKAZ
            return IspisiNoviRed()
        if p > T.STRING:
            tekst = p >> T.STRING
            p >> T.TOCKAZ
            return IspisiTekst(tekst)
        expr = p.izraz()
        p >> T.TOCKAZ
        return IspisiIzraz(expr)
    
    def grananje(p) -> 'Grananje|izraz|blok':
        p >> T.IF
        p >> T.OOTV
        logika = p.izraz()
        p >> T.OZATV
        p >> T.VOTV
        unutar_if = p.blok()
        return Grananje(logika, unutar_if)
    
    def petlja(p) -> 'Petlja|naredba':
        p >> T.FOR
        p >> T.OOTV
        i = p >> {T.IME, T.BROJ}
        p >> T.OZATV
        p >> T.VOTV
        blok = []
        while not p >= T.VZATV: blok.append(p.naredba())
        #i moze biti broj ili ime
        return Petlja(i, blok)

### AST

class Program(AST):
    naredbe: 'naredba*'
    funkcije: 'funkcija*'

    def izvrši(self):
        rt.mem = Memorija()
        try:
            for naredba in self.naredbe:
                if (naredba != nenavedeno):
                    naredba.izvrši(rt.mem, self.funkcije)
        except Prekid:
            raise Semantičkagreška('Nedozvoljen break izvan petlje!')
        
class Funkcija(AST):
    ime: 'IME'
    parametri: 'IME*'
    tijelo: 'naredba'

    def pozovi(funkcija, argumenti):
        lokalni = Memorija(zip(funkcija.parametri, argumenti))
        try:
            funkcija.tijelo.izvrši(mem=lokalni)
        except Povratak as exc:
            return exc.preneseno
        else:
            raise GreškaIzvođenja(f'Funkcija {funkcija.ime} nije ništa vratila!')

class Polje(AST):
    ime: 'IME'
    elementi: 'polje'

    def izvrši(self, mem, unutar):
        mem[self.ime] = self.elementi.vrijednost(mem, unutar)

class DohvatiBroj(AST):
    ime: 'IME'

    def izvrši(self, mem, unutar):
        return self.ime.vrijednost(mem, unutar)


    
class Assign(AST):
    ime: 'IME'
    pridruženo: 'izraz'

    def izvrši(self, mem, unutar):
        mem[self.ime] = self.pridruženo.vrijednost(mem, unutar)

class Zbroji_tecaj(AST):
    ime: 'IME'
    lijevi: 'IME'
    desni: 'IME'

    def izvrši(self, mem, unutar):
        Dodaj_tecaj(mem[self.lijevi], mem[self.desni])
        Tecaj(mem[self.ime].vrijednost(mem, unutar), mem[self.lijevi][jedinica_vremena].vrijednost(mem, unutar), mem[self.lijevi][vrijeme].vrijednost(mem, unutar), mem[self.lijevi][polje].vrijednost(mem, unutar))


class Dodaj_tecaj(AST):
    ime: 'IME'
    desno: 'IME'

    def izvrši(self, mem, unutar):
        if mem[self.ime][jedinica_vremena].vrijednost(mem, unutar) != mem[self.desno][jedinica_vremena].vrijednost(mem, unutar):
            raise SemantičkaGreška("Različite jedinice vremena")
        if mem[self.ime][jedinica_vremena].vrijednost(mem, unutar) == "y":
            if mem[self.ime][vrijeme][godina].vrijednost(mem, unutar) == mem[self.desno][vrijeme][godina].vrijednost(mem, unutar):
                # nema prebacivanja
                for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                    ima = 0
                    for key2, value2 in mem[self.ime][polje].vrijednost(mem, unutar):
                        if key2 == key:
                            ima = 1
                            break
                    if ima == 0:
                        mem[self.ime][polje][key] = value
            else:
                if mem[self.ime][vrijeme][godina].vrijednost(mem, unutar) < mem[self.desno][vrijeme][godina].vrijednost(mem, unutar):
                    razlika = mem[self.desno][vrijeme][godina].vrijednost(mem, unutar) - mem[self.ime][vrijeme][godina].vrijednost(mem, unutar)
                    pom = {}
                    for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.desno][polje] = pom
                    mem[self.desno][vrijeme] = mem[self.ime][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)
                elif mem[self.ime][vrijeme][godina].vrijednost(mem, unutar) > mem[self.desno][vrijeme][godina].vrijednost(mem, unutar):
                    razlika = mem[self.ime][vrijeme][godina].vrijednost(mem, unutar) - mem[self.desno][vrijeme][godina].vrijednost(mem, unutar)
                    pom = {}
                    for key, value in mem[self.ime][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.ime][polje] = pom
                    mem[self.ime][vrijeme] = mem[self.desno][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)
        elif mem[self.ime][jedinica_vremena].vrijednost(mem, unutar) == "m":
            if mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) == mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar):
                # nema prebacivanja
                for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                    ima = 0
                    for key2, value2 in mem[self.ime][polje].vrijednost(mem, unutar):
                        if key2 == key:
                            ima = 1
                            break
                    if ima == 0:
                        mem[self.ime][polje][key] = value
            else:
                if mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) < mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar):
                    razlika = mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) - (mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar))
                    pom = {}
                    for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.desno][polje] = pom
                    mem[self.desno][vrijeme] = mem[self.ime][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)
                elif mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) > mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar):
                    razlika = mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) - mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar)
                    pom = {}
                    for key, value in mem[self.ime][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.ime][polje] = pom
                    mem[self.ime][vrijeme] = mem[self.desno][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)
        elif mem[self.ime][jedinica_vremena].vrijednost(mem, unutar) == "d":
            ime_d = mem[self.ime][vrijeme][dan].vrijednost(mem, unutar) + 30 * (mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.ime][vrijeme][mjesec].vrijednost(mem, unutar))
            desno_d = mem[self.desno][vrijeme][dan].vrijednost(mem, unutar) + 30 * (mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar) + 12 * mem[self.desno][vrijeme][mjesec].vrijednost(mem, unutar))
            if ime_d == desno_d:
                # nema prebacivanja
                for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                    ima = 0
                    for key2, value2 in mem[self.ime][polje].vrijednost(mem, unutar):
                        if key2 == key:
                            ima = 1
                            break
                    if ima == 0:
                        mem[self.ime][polje][key] = value
            else:
                if ime_d < desno_d:
                    razlika = desno_d - ime_d
                    pom = {}
                    for key, value in mem[self.desno][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.desno][polje] = pom
                    mem[self.desno][vrijeme] = mem[self.ime][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)
                elif ime_d > desno_d:
                    razlika = ime_d - desno_d
                    pom = {}
                    for key, value in mem[self.ime][polje].vrijednost(mem, unutar):
                        pom[key + razlika] = value
                    mem[self.ime][polje] = pom
                    mem[self.ime][vrijeme] = mem[self.desno][vrijeme].vrijednost(mem, unutar)
                    Dodaj_tecaj(ime, desno)

class Vrati_vrijednost(AST):
    ime: 'IME'

    def izvrši(self, mem, unutar):
        dohvati_instancu = mem[self.ime]
        if(dohvati_instancu.tip_varijable == 'KAPITAL'):
            mem[self.ime] = dohvati_instancu.iznos.vrijednost()

        elif(dohvati_instancu.tip_varijable == 'KUPOVNA_MOC'):
            mem[self.ime] = naziv_kapitala.kapacitet.vrijednost()
        else:
            raise SemantičkaGreška('Krivi tip varijable!')

class Vrati_valutu(AST):
    ime: 'IME'

    def izvrši(self, mem, unutar):
        dohvati_instancu = mem[self.ime]
        if(dohvati_instancu.tip_varijable == 'KAPITAL'):
            mem[self.ime] = dohvati_instancu.valuta.vrijednost()

        elif(dohvati_instancu.tip_varijable == 'KUPOVNA_MOC'):
            mem[self.ime] = self.ime.valuta.vrijednost()
        else:
            raise SemantičkaGreška('Krivi tip varijable!')

class Pristup_clanu(AST):
    ime: 'IME'
    index: 'IME'

    def izvrši(self, mem, unutar):
        indeks = mem[self.index].vrijednost()
        dohvati_instancu = mem[self.ime]
        if(dohvati_instancu.tip_varijable == 'TECAJ'):
            prvi = 0
            lijevi = None
            desni = None
            for key, value in dohvati_instancu[polje].vrijednost():
                if prvi == 0:
                    prvi = 1
                    if key < indeks:
                        lijevi = key
                    elif key >= indeks:
                        return value
                if key < indeks:
                    lijevi = value
                elif key == indeks:
                    return value
                elif key > indeks:
                      desni = value
                      break
            if desni != None:
                return (lijevi + desni) / 2
            else:
                return lijevi
        elif(dohvati_instancu.tip_varijable == 'KUPOVNA_MOC'):
            prvi = 0
            lijevi = None
            desni = None
            for key, value in dohvati_instancu[kupovna_moc].vrijednost():
                if prvi == 0:
                    prvi = 1
                    if key < indeks:
                        lijevi = key
                    elif key >= indeks:
                        return value
                if key < indeks:
                    lijevi = value
                elif key == indeks:
                    return value
                elif key > indeks:
                      desni = value
            return (lijevi + desni) / 2
        else:
            raise SemantičkaGreška('Krivi tip varijable!')

class Zbroji_vrijeme(AST):
    ime: 'IME'
    jedinica_vremena: 'IME'
    lijevi: 'IME'
    desni: 'IME'

    def izvrši(self, mem, unutar):
        Dodaj_vrijeme(mem[self.lijevi].vrijednost(mem, unutar), mem[self.desni].vrijednost(mem, unutar))
        Vrijeme(mem[self.ime].vrijednost(mem, unutar), mem[self.lijevi][sat].vrijednost(mem, unutar), mem[self.lijevi][dan].vrijednost(mem, unutar), mem[self.lijevi][mjesec].vrijednost(mem, unutar), mem[self.lijevi][godina].vrijednost(mem, unutar))



class Oduzmi_vrijeme(AST):
    ime: 'IME'
    jedinica_vremena = 'IME'
    lijevi: 'IME'
    desni: 'IME'

    def izvrši(self, mem, unutar):
        Makni_vrijeme(mem[self.lijevi].vrijednost(mem, unutar), mem[self.desni].vrijednost(mem, unutar))
        Vrijeme(mem[self.ime].vrijednost(mem, unutar), mem[self.lijevi][sat].vrijednost(mem, unutar), mem[self.lijevi][dan].vrijednost(mem, unutar), mem[self.lijevi][mjesec].vrijednost(mem, unutar), mem[self.lijevi][godina].vrijednost(mem, unutar))
        



class Dodaj_vrijeme(AST):
    ime: 'IME'
    drugo: 'IME'
    time: 'IME'

    def izvrši(self, mem, unutar):
        if type(mem[self.drugo].vrijednost(mem, unutar)) != int:
            raise SemantičkaGreška("Treba biti vrijeme drugi član u +=")
        dohvati_dmy = mem[self.time]
        if dohvati_dmy.vrijednost(mem, unutar) == "h":
            if mem[self.ime][sat].vrijednost(mem, unutar) + mem[self.drugo][sat].vrijednost(mem, unutar) < 24:
                temp = mem[self.ime][sat].vrijednost(mem, unutar) + mem[self.drugo][sat].vrijednost(mem, unutar)
                mem[self.ime][sat] = temp
            else:
                dani = int ((mem[self.ime][sat].vrijednost(mem, unutar) + mem[self.drugo][sat].vrijednost(mem, unutar)) / 24)
                if (dani + mem[self.ime][dan].vrijednost(mem, unutar)) < 30:
                    ostatak_sati = (mem[self.ime][sat].vrijednost(mem, unutar) + mem[self.drugo][sat].vrijednost(mem, unutar)) - 24 * dani
                    mem[self.ime][sat] = ostatak_sati
                    mem[self.ime][dan] = mem[self.ime][dan].vrijednost(mem, unutar) + dani
                else:
                    mjeseci = int((dani + mem[self.ime][dan].vrijednost(mem, unutar)) / 30)
                    if mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar) < 12:
                        ostatak_dana = dani + mem[self.ime][dan].vrijednost(mem, unutar) - mjeseci * 30
                        mem[self.ime][dan] = ostatak_dana
                        mem[self.ime][mjesec] = mem[self.ime][mjesec].vrijednost(mem, unutar) + mjeseci
                    else:
                        godine = int((mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) / 12)
                        ostatak_mjeseci = (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) - 12 * godine
                        mem[self.ime][mjesec] = ostatak_mjeseci
                        mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine
   
        elif dohvati_dmy.vrijednost(mem, unutar) == "d":
            if mem[self.ime][dan].vrijednost(mem, unutar) + mem[self.drugo][dan].vrijednost(mem, unutar) < 30:
                temp = mem[self.ime][dan].vrijednost(mem, unutar) + mem[self.drugo][dan].vrijednost(mem, unutar)
                mem[self.ime][dan] = temp
            else:
                mjeseci = int ((mem[self.ime][dan].vrijednost(mem, unutar) + mem[self.drugo][dan].vrijednost(mem, unutar))/30)
                if (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) < 12:
                    ostatak_dana = (mem[self.ime][dan].vrijednost(mem, unutar) + mem[self.drugo][dan].vrijednost(mem, unutar)) - 30*mjeseci
                    mem[self.ime][dan] = ostatak_dana
                    mem[self.ime][mjesec] = mem[self.ime][mjesec].vrijednost(mem, unutar) + mjeseci
                else:
                    godine = int((mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) / 12)
                    ostatak_mjeseci = (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) - 12 * godine
                    mem[self.ime][mjesec] = ostatak_mjeseci
                    mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine

        elif dohvati_dmy.vrijednost(mem, unutar) == "m":
            if mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar) < 12:
                temp = mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar)
                mem[self.ime][mjesec] = temp
            else:
                godine = int ((mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar))/12)
                ostatak_mjeseci = (mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar)) - 12*godine
                mem[self.ime][mjesec] = ostatak_mjeseci
                mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine

        elif dohvati_dmy.vrijednost(mem, unutar) == "y":
            mem[self.ime] = mem[self.ime][godina].vrijednost(mem, unutar) + mem[self.drugo][godina].vrijednost(mem, unutar)
        else:
            raise SemantičkaGreška("Samo su h,d,m,y dozvoljeni u dodavanju vremena!")
        
class Makni_vrijeme(AST):
    ime: 'IME'
    drugo: 'IME'
    dmy: 'IME'

    def izvrši(self, mem, unutar):
        if type(mem[self.drugo].vrijednost(mem, unutar)) != int:
            raise SemantičkaGreška("Treba biti vrijeme drugi član u -=")
        dohvati_dmy = mem[self.time]
        if dohvati_dmy.vrijednost(mem, unutar) == "h":
            if mem[self.ime][sat].vrijednost(mem, unutar) - mem[self.drugo][sat].vrijednost(mem, unutar) > 0:
                temp = mem[self.ime][sat].vrijednost(mem, unutar) - mem[self.drugo][sat].vrijednost(mem, unutar)
                mem[self.ime][sat] = temp
            else:
                dani = int ((mem[self.ime][sat].vrijednost(mem, unutar) - mem[self.drugo][sat].vrijednost(mem, unutar)) / 24 - 1)
                if (dani + mem[self.ime][dan].vrijednost(mem, unutar)) > 0:
                    ostatak_sati = (mem[self.ime][sat].vrijednost(mem, unutar) - mem[self.drugo][sat].vrijednost(mem, unutar)) - 24 * dani
                    mem[self.ime][sat] = ostatak_sati
                    mem[self.ime][dan] = mem[self.ime][dan].vrijednost(mem, unutar) + dani
                else:
                    mjeseci = int((dani - mem[self.ime][dan].vrijednost(mem, unutar)) / 30 - 1)
                    if mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar) > 0:
                        ostatak_dana = dani + mem[self.ime][dan].vrijednost(mem, unutar) - mjeseci * 30
                        mem[self.ime][dan] = ostatak_dana
                        mem[self.ime][mjesec] = mem[self.ime][mjesec].vrijednost(mem, unutar) + mjeseci
                    else:
                        godine = int((mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) / 12 - 1)
                        ostatak_mjeseci = (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) - 12 * godine
                        mem[self.ime][mjesec] = ostatak_mjeseci
                        mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine
   
        elif dohvati_dmy.vrijednost(mem, unutar) == "d":
            if mem[self.ime][dan].vrijednost(mem, unutar) - mem[self.drugo][dan].vrijednost(mem, unutar) > 0:
                temp = mem[self.ime][dan].vrijednost(mem, unutar) - mem[self.drugo][dan].vrijednost(mem, unutar)
                mem[self.ime][dan] = temp
            else:
                mjeseci = int ((mem[self.ime][dan].vrijednost(mem, unutar) + mem[self.drugo][dan].vrijednost(mem, unutar)) / 30 - 1)
                if (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) > 0:
                    ostatak_dana = (mem[self.ime][dan].vrijednost(mem, unutar) - mem[self.drugo][dan].vrijednost(mem, unutar)) - 30*mjeseci
                    mem[self.ime][dan] = ostatak_dana
                    mem[self.ime][mjesec] = mem[self.ime][mjesec].vrijednost(mem, unutar) + mjeseci
                else:
                    godine = int((mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) / 12 - 1)
                    ostatak_mjeseci = (mjeseci + mem[self.ime][mjesec].vrijednost(mem, unutar)) - 12 * godine
                    mem[self.ime][mjesec] = ostatak_mjeseci
                    mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine

        elif dohvati_dmy.vrijednost(mem, unutar) == "m":
            if mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar) > 0:
                temp = mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar)
                mem[self.ime][mjesec] = temp
            else:
                godine = int ((mem[self.ime][mjesec].vrijednost(mem, unutar) + mem[self.drugo][mjesec].vrijednost(mem, unutar)) / 12 - 1)
                ostatak_mjeseci = (mem[self.ime][mjesec].vrijednost(mem, unutar) - mem[self.drugo][mjesec].vrijednost(mem, unutar)) - 12*godine
                mem[self.ime][mjesec] = ostatak_mjeseci
                mem[self.ime][godina] = mem[self.ime][godina].vrijednost(mem, unutar) + godine

        elif dohvati_dmy.vrijednost(mem, unutar) == "y":
            mem[self.ime] = mem[self.ime][godina].vrijednost(mem, unutar) - mem[self.drugo][godina].vrijednost(mem, unutar)
        else:
            raise SemantičkaGreška("Samo su h,d,m,y dozvoljeni u dodavanju vremena!")


class Kapital(AST):
    ime: 'IME'
    iznos: 'IME'
    valuta: 'IME'
    tip_varijable = 'KAPITAL'

    def izvrši(self, mem, unutar):
        dohvati_iznos = mem[self.iznos]
        if(type(dohvati_iznos) != float):
            raise SemantičkaGreška('Krivi tip varijable!')
        dohvati_valutu = mem[self.valuta]
        if(type(dohvati_valutu) != str):
            raise SemantičkaGreška('Krivi tip varijable!')
        mem[self.ime][iznos] = self.iznos.vrijednost(mem, unutar)
        mem[self.ime][valuta] = self.valuta.vrijednost(mem, unutar)
        mem[self.ime][tip_varijable] = 'KAPITAL'
 
class Kupovna_moc(AST):
    ime: 'IME'
    kapital: 'IME'
    tecaj: 'IME'
    vrijeme: 'IME'
    tip_varijable = 'KUPOVNA_MOC'

    def izvrši(self, mem, unutar):
        #provjera jesu li dobrog tipa svi
        dohvati_kapital = mem[self.kapital]
        if(dohvati_kapital.tip_varijable != 'KAPITAL'):
            raise SemantičkaGreška('Krivi tip varijable!')
        dohvati_tecaj = mem[self.tecaj]
        if(dohvati_tecaj.tip_varijable != 'TECAJ'):
            raise SemantičkaGreška('Krivi tip varijable!')
        dohvati_vrijeme = mem[self.vrijeme]
        if(dohvati_vrijeme.tip_varijable != 'VRIJEME'):
            raise SemantičkaGreška('Krivi tip varijable!')   
        mem[self.ime][kapacitet] = self.kapital.iznos.vrijednost(mem, unutar)
        mem[self.ime][tecaj] = self.tecaj.vrijednost(mem, unutar)
        mem[self.ime][vrijeme] = self.vrijeme.vrijednost(mem, unutar)
        mem[self.ime][tip_varijable] = 'KUPOVNA_MOC'
        mem[self.ime][valuta] = self.kapital.valuta

class Tecaj(AST):
    ime: 'IME'
    jedinica_vremena: 'IME'
    vrijeme: 'IME'
    polje: 'BROJ_R*'
    tip_varijable = 'TECAJ'

    def izvrši(self, mem, unutar):
        #provjera jesu li dobrog tipa svi
        dohvati_vremensku_jedinicu = mem[self.jedinica_vremena]
        if(type(dohvati_vremensku_jedinicu.vrijednost()) != string):
            raise SemantičkaGreška('Krivi tip varijable!')
        dohvati_vrijeme = mem[self.vrijeme]
        if(dohvati_vrijeme.tip_varijable != 'VRIJEME'):
            raise SemantičkaGreška('Krivi tip varijable!')
        dohvati_polje = mem[self.vrijeme]
        if(type(dohvati_polje.vrijednost(mem, unutar)) != dict):
            raise SemantičkaGreška('Krivi tip varijable!')
        mem[self.ime][jedinica_vremena] = self.jedinica_vremena.vrijednost(mem, unutar)
        mem[self.ime][vrijeme] = self.vrijeme.vrijednost(mem, unutar)
        mem[self.ime][polje] = self.polje.vrijednost(mem, unutar)
        mem[self.ime][tip_varijable] = 'TECAJ'

class Vrijeme(AST):
    ime: 'IME'
    godina: 'BROJ'
    mjesec: 'BROJ' = 6
    dan: 'BROJ' = 15
    sat: 'BROJ' = 12
    tip_varijable = 'VRIJEME'

    def izvrši(self, mem, unutar):
        if(type(self.sat.vrijednost()) != int):
            raise SemantičkaGreška('Krivi tip varijable!')
        if(type(self.dan.vrijednost()) != int):
            raise SemantičkaGreška('Krivi tip varijable!')
        if(type(self.mjesec.vrijednost()) != int):
            raise SemantičkaGreška('Krivi tip varijable!')
        if(type(dohvati_polje.vrijednost(mem, unutar)) != list):
            raise SemantičkaGreška('Krivi tip varijable!') 
        mem[self.ime][sat] = self.sat.vrijednost(mem, unutar)
        mem[self.ime][dan] = self.dan.vrijednost(mem, unutar)
        mem[self.ime][mjesec] = self.mjesec.vrijednost(mem, unutar)
        mem[self.ime][godina] = self.godina.vrijednost(mem, unutar)
        mem[self.ime][tip_varijable] = 'VRIJEME' 

class Blok(AST):
    naredbe: 'naredba*'

    def izvrši(blok, mem):
        for naredba in blok.naredbe:
            naredba.izvrši(mem, unutar)

class Usporedba(AST):
    prvi: 'artim'
    znak: 'JJEDNAKO|RAZLICITO|MANJE|VECE'
    drugi: 'aritm'

    def vrijednost(usporedba, mem):
        l = usporedba.lijevo.vrijednost(mem, unutar)
        d = usporedba.desno.vrijednost(mem, unutar)
        if usporedba.relacija ^ T.JJEDNAKO:
            if l == d:
                return 1
            else:
                return 0
        elif usporedba.relacija ^ T.MANJE:
            if l < d:
                return 1
            else:
                return 0
        elif usporedba.relacija ^ T.VECE:
            if l > d:
                return 1
            else:
                return 0
        elif usporedba.relacija ^ T.RAZLICITO:
            if l != d:
                return 1
            else:
                return 0
        else:
            assert False, f'Nepoznata relacija {usporedba.relacija}'

class Zbroj(AST):
    pribrojnici: 'aritm*'

    def vrijednost(zbroj, mem):
        return sum(p.vrijednost(mem, unutar) for p in zbroj.pribrojnici)

class Umnozak(AST):
    faktori: 'aritm*'

    def vrijednost(umnozak, mem):
        return math.prod(f.vrijednost(mem, unutar) for f in umnozak.faktori)

class Poziv(AST):
    funkcija: 'Funkcija?'
    argumenti: 'izraz*'

    def izvrši(poziv, mem):
        pozvana = poziv.funkcija  # rekurzivni poziv
        if pozvana is nenavedeno:
            pozvana = unutar
        argumenti = [a.vrijednost(mem, unutar) for a in poziv.argumenti]
        return pozvana.pozovi(argumenti)

class Inverz(AST):
    # za x vrati 1/x (uz potrebne provjere i cast int -> double)
    # od: 'aritm'
    za_promjenu: 'BROJ|BROJ_R'

    def vrijednost(self, mem, unutar):
        realni = float(self.za_promjenu.vrijednost(mem, unutar))
        return 1 / realni

class Suprotan(AST):
    od: 'aritm'

    def vrijednost(self, mem, unutar): return -self.od.vrijednost(mem, unutar)

class IspisiNoviRed(AST):

    def izvrši(self, mem, unutar):
        print("\n")

class IspisiTekst(AST):
    tekst: 'STRING'

    def izvrši(self, mem, unutar):
        txt = self.tekst.vrijednost(mem, unutar)
        print(txt)

class IspisiIzraz(AST):
    expr: 'izraz'

    def izvrši(self, mem, unutar):
        izraz = self.expr.vrijednost(mem, unutar)
        print(izraz)

class Grananje(AST):
    logika: 'izraz'
    unutar_if: 'naredba*'

    def izvrši(grananje, mem):
        istinitost = grananje.logika.vrijednost(mem, unutar)
        if istinitost == 1:
            for naredba in grananje.unutar_if:
                naredba.izvrši(mem, unutar)

class Read(AST):
    ime: 'IME'
    ime_dat: 'IME'
    pomocni = None

    def izvrši(self, mem, unutar):
        mem[self.pomocni] = open(self.ime_dat.vrijednost(mem, unutar), "r")
        mem[self.ime] = self.ime_dat.vrijednost(mem, unutar).read()
        mem[self.pomocni] = self.pomocni.vrijednost(mem, unutar).close()

class Write(AST):
    naziv: 'STRING'
    por: 'IME|BROJ|BROJ_R|STRING'
    pomocni = None

    def izvrši(self, mem, unutar):
        mem[self.pomocni] = open(self.naziv.vrijednost(mem, unutar), "r")
        self.pomocni.vrijednost(mem, unutar).write(str(self.por.vrijednost(mem, unutar)))
        mem[self.pomocni] = self.pomocni.vrijednost(mem, unutar).close()

class Petlja(AST):
    varijabla: 'IME'
    blok: 'naredba*'

    def izvrši(self, mem, unutar):
        iteracije = mem[self.početak].vrijednost()
        while iteracije > 0:
            for naredba in mem[self.blok].vrijednost():
                naredba.izvrši()
            iteracije -= 1


s1 ='''
//PROGRAM 1
eur = "EUR";
broj = 7.2;
c = kapital(broj, eur);
t = vrijeme(2021, 5, 3, 17);
p = {1->3.5, 3->7.0, 10->5.0};
dan = "DAN";
f = tecaj(dan, t, p);
//sljedeca linija racuna kupovnu moc kapitala c u vremenu t prema tecaju f
b = kupovna_moc(c, f, t);
pocetna_vrijednost = b[t];
//5 dana kasnije(h-sat, d-dan, m-mjesec, y-godina)
br_dana = 5;
d = "d";
t += br_dana[d];
kasnija_vrijednost = b[t];
gubitak = kasnija_vrijednost / pocetna_vrijednost;
if(kasnija_vrijednost < pocetna_vrijednost){
    cout "Kapital ce izgubiti na vrijednosti s ";
    cout gubitak;
    cout " posto pocetne vrijednosti.";
    cout endl;
    iznos = pocetna_vrijednost - pocetna_vrijednost * gubitak;
    cout "Izgubit ces ";
    cout iznos;
    ispis_valuta = $b;
    cout ispis_valuta;
    cout ".";
    cout endl;
}
if(pocetna_vrijednost < kasnija_vrijednost){
    cout "Kapital ce dobiti na vrijednosti s ";
    cout gubitak;
    cout " posto pocetne vrijednosti.";
    cout endl;
}
if(x==0){
    cout "Kapital ce zadrzati jednaku vrijednost.";
    cout endl;
}'''

s2 ='''
//PROGRAM 2
eur = "EUR";
iznos = 2000.2;
placa = kapital(iznos, eur);
//tecaj se moze dobit iz fajlova i spremit u njih
f = ocitaj("tecaj.txt");
//pretpostavimo da ce ove godine biti ista inflacija kao prosle godine
br_dana = 1;
y = "y";
f += br_dana[y];
t = vrijeme(2023);
br_zaposlenika = 374;
//vjerojatno treba postavit prvo na broj pa kasnije prebacit u realne
vrijednost_pocetna = 0;
vrijednost_zavrsna = 0;
godina_dana = 12;
for(br_zaposlenika){
    mjeseci = 0;
    for(godina_dana){
        //ako je t izvan dosega tecaja u f, koristi najblizi(prvi ili zadnji)(ostali svi interpolirani)
        pocetak_godine = kupovna_moc(placa, f, t);
        m = "m";
        t += mjeseci[m];
        aktivna = kupovna_moc(placa, f, t);
        t -= mjeseci[m];
        vrijed_poc = &pocetak_godine;
        vrijednost_pocetna += vrijed_poc;
        vrijed_kraj = &aktivna;
        vrijednost_zavrsna += vrijed_kraj;
        mjeseci = mjeseci + 1;
    }
}
razlika = vrijednost_zavrsna / vrijednost_pocetna;
cout "Ukoliko se placa ne prilagodi inflaciji, poslodavac ce isplatiti samo ";
cout razlika;
cout "% zaradene place svojim zaposlenicima.";
cout endl;
vrijednost_place = &placa;
ukupno = vrijednost_place - razlika * vrijednost_place;
cout "Sto odgovara ";
cout ukupno;
koristena_valuta = $pocetak_godine;
cout koristena_valuta;
cout ".";'''

s3 ='''
//PROGRAM 3
//fja koja prebacuje kapital u drugu valutu prema danim tecajevima
function prebaci(orig, prvi, drugi, nova_valuta, t){
    prvi_tecaj_vrijednost = prvi[t];
    drugi_tecaj_vrijednost = drugi[t];
    nova_vrijednost = (orig * prvi_tecaj_vrijednost)/drugi_tecaj_vrijednost;
    novi = kapital(nova_vrijednost, nova_valuta);
    //return novi;
}
eur = "EUR";
osnovica = 1;
financije = kapital(osnovica, eur);
//u .txt pise GODINA
y = "y";
f_eur = ocitaj("tecaj_EUR.txt");
f_usd = ocitaj("tecaj_USD.txt");
//ipak je prijatelj otkrio gresku u racunanju i poslao je ispravljene podatke za dio druge tablice
f_usd2 = ocitaj("tecaj_USD2.txt");
//f_usd2 ostaje nepromjenjen, nadopunjuje se podacima iz f_usd (moraju imat podatak o vremenskoj jedinici da ovo bude moguce)
f_usd2 += f_usd;
//zelimo spremiti ispravljeni potpuni tecaj za kasniju upotrebu
spremi("tecaj_USD_final.txt", f_usd2);
t = vrijeme(2023);
//TODO parsiranje argumenata
nove_financije = poziv prebaci(financije, f_eur, f_usd2, USD, t);
razlika = 2;
t += razlika[y];
prva_moc_kraj = kupovna_moc(financije, f_eur, t);
druga_moc_kraj = kupovna_moc(financije, f_usd2, t);

razlika = &druga_moc_kraj / &prva_moc_kraj;

cout "Kad bi Filip stedio u dolarima imao bi ";
cout razlika;
cout "% od onog sto bi imao da je stedio u eurima.";'''

s4 ='''
a = 4;
b = 3;
sati = "h";
time = vrijeme(2023,4,5,13);
time = vrijeme(sati, a + b);
cout time;
//20h 5/4/2023
'''

valute_lex(s1)
kod1 = P(s1)
prikaz(kod1)
kod1.izvrši()

valute_lex(s2)
kod2 = P(s2)

valute_lex(s3)
kod3 = P(s3)

valute_lex(s4)
kod4 = P(s4)

print("Interaktivni način rada: Upište 'izlaz' za izlaz, a za evaluaciju dvaput pritisnite enter")
podatci = ''
while ...:
    ulaz = input()
    if ulaz == 'izlaz':
        break
    elif ulaz == '':
        parsirano = P(podatci)
        parsirano.izvrši()
        podatci = ''
    else:
        podatci += ulaz


#### Kratka diskusija o prijedlogu za implementranje AST-a(ne nuzno ovaj koj se pokusao implementrati)
#
# radimo s neredifanabilnom memorijom. Dakle svako ime koje alociramo ce biti pridruzeno nekoj instanci od inicijalizacije do 
# kraja programa.
# To mozemo koristit kao osnovu za izvedbu implementacije.
# Podjelimo prvo objekate na dva tipa: jednostavne i slozene.
# Jednostavni: int(pridruzeni token BROJ), double(pridruzeni token BROJ_R), string(pridruzeni token STRING)
# Slozeni: Tecaj, Kapital, Vrijeme, Kupovna_moc, Polje (svaka ima sebi pridruzen konstruktor)(osim polja, to smo napravili drugacije(*shrugging sholders emoji*))
# (slozeni je samo uredena n-torka jednostavnih ili drugih slozenih tipova)
# iz programa ce bit najlakse pratit konkretnu hijerariju.
# nekak smo smisli funkcionalnost tako da svaki od 'kompliciranijih' ima sve elemente(atribute,clanice) kao i 'jednostavniji' tipovi
# pa bi implementacije isla u smjeru drzanja referenci.(OK jer nema redefinicija)
# zapravo smo implementirali da se skoro svugdje pojavljuju imena (instance), a ne gole vrijednosti(kao 5 ili '5')
# valjda cemo u dodat za svaku varijablu jos jedan atribut u memoriju koji sadrzi tip
# to, ja mislim, drzi vodu ali treba razotriti petlje, grananja, funkcije(/ske pozive).
# svaki od njih ce imat svoju posebnu memoriju te pristup glavnoj.
# jos cemo razmotrit pricu oko funkcija.

# mozemo izvesti funkcije tako da prica ne propadne ali ce biti ili a)komplicirano ili b)oranicene funkcionalnosti.
# ocito biramo b) jer funkcionalnost ne mora bit preopsezna (osvrnut cu se na a rjesenje isto malo kasnije)
# dakle biramo rjesenje koje ce biti jednostacno ali NECE podrzavati ugnjezdene pozive funkcija.
# evo kako to mozemo srediti:
# -prvo zabranimo, tj doslovno zabranimo da u bloku koj funkcija sadrzi ne smijemo naci token Poziv
# -sad zapravo implementiramo, imamo samo jednu promjenu u standardnom kodu(parseru): ako je varijabla a ISTAKNUTA u trenutnoj memoriji, pristupi njenom sadrzaju na POSEBAN nacin
# uz sljedece definicije:
# varijabla je ISTAKNUTA u trenutnoj memoriji akko je ime nekog parametra
#     pridruzivanje u pozivu obavljamo doslovno(skoro poput reference)
#     ako smo neku varijablu u pozivu a pridruzili na mjestu neke varijable iz argumenata b, stavi b = 'a' 
# kada pristupamo istaknutoj varijabli kazemo da joj pristupamo na POSEBAN nacin sto znaci da ne pristupimo
#     trenutnaMemorija[b].nekaVrijednost()        //to bi bilo:   a
# neko:
#     glavnaMemorija[trenutnaMemorija[b].nekaVrijednost()]    //ono sto nam treba

# to je valjda ok...
# evo i neki primjer program koj bi skrsio jer bi se u drugom(i trecem) pozivu mjenjala vrijednost (u glavnoj memoriji) od b umjesto od a
# ### primjer problema -->> zabranjemo ugnjezdene funkcije
# # def function pozovi(b, i){
# #     if i>3 break
# #     i++
# #     pozovi(b,i);
# #     //neki posao
# # }
# # a = 3
# # b = 2
# # pozovi(a, 0, mem);
# # return;
# mogli smo to valjda i zaobic ali onda se moralo izmanevrirat nesto rekurzivno s memorijom da se prosljeduje prijasnja memorija u novi poziv(dalo bi se)
# (komplikacija s provjerom posebnosti...)

# osim toga tebe pripazit s radom na BROJ i BROJ_R. nije tesko s obzirom na parser kak funkcionira. izrazi se svode na niz pribrojnika za zbroj ugnjezden s nizom faktora za Umnozak
# pa ako je jedan od njih BROJ_R, sve ce biti BROJ_R. inace je rezultat BROJ.
# to je bitno za uspjesno parsiranje.
# isto bi trebalo moc koristit BROJ kad je prikladno i BROJ_R
# Hvala na paznji
# Tim K