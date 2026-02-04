import re
from datetime import datetime

import re
from datetime import datetime

MONTHS = (
    "January|February|March|April|May|June|July|August|"
    "September|October|November|December"
)

PATTERN_LOAD_DATE = re.compile(
    rf'Load-Date:\s*({MONTHS}) \d{{1,2}},? \d{{4}}'
)

PATTERN_TOP_DATE = re.compile(
    rf'\b({MONTHS}) \d{{1,2}},? \d{{4}}\b'
)

def extract_publication_date(text: str) -> str | None:
    """
    Extract publication date and return ISO format (YYYY-MM-DD).
    Returns None if no explicit date is found.
    """
    match = PATTERN_LOAD_DATE.search(text)
    if match:
        date_str = match.group(0).replace("Load-Date:", "").strip()
    else:
        match = PATTERN_TOP_DATE.search(text)
        if not match:
            return None
        date_str = match.group(0)

    try:
        return datetime.strptime(date_str, "%B %d, %Y").strftime("%Y-%m-%d")
    except ValueError:
        return None


if __name__ == "__main__":
    print('test')
    
    # Example usage
    article_text = """\nMEER REGIONAAL VERSCHIL IN BIETENOPBRENGST\nBoerderij Vandaag\nOctober 17, 2007\n\n\n© Copyright 2007 Reed Business BV\nSection: PenE; N.27 van 2007, J.22; P.11, akb; AGD\nLength: 263 words\nByline: Petra Vos\nBody\n\n\n In totaal pakt de taxatie een tiende ton per hectare lager uit, waardoor het afgeronde cijfer 65 ton blijft. De taxatie wordt naarmate het seizoen vordert steeds nauwkeuriger, legt Sikken uit.\n \"De campage is ruim drie weken onderweg, waardoor we met concretere getallen werken.De taxatie is een combinatie van campagneresultaten en beoordelingen in het veld. Die worden verwerkt in het groeimodel waarmee we werken en er wordt een praktische vertaalslag gemaakt.\"\n De min in het Zuid-Westen is het gevolg van tweewassigheid en wateroverlast. \"Er zijn meer boeren met een tegenvallende opbrengst dan eerder werd verwacht. De omstandigheden waren niet helemaal ideaal. De tweewassigheid kwam door de droogte in april en de wateroverlast ontstond in juli en augustus. Vooral percelen in Zeeland en West-Brabant komen hierdoor niet aan hun maximale opbrengst.\"\n Op lichte gronden in het Noorden en Oosten van het land wordt juist beter gescoord dan de prognoses aangaven. \"Daar is vroeg gezaaid, waardoor er dit jaar echte toppercelen tussen zitten. Op die gronden is het achterwege blijven van droogte zeker een pre.\" Het mooie weer van de afgelopen dagen draagt bij aan een beter resultaat. \"Alles helpt.\"\n Naast de taxatie van 65 ton bieten per hectare spreekt Sikken de waardering van 10,8 ton suiker per hectare uit. \"Dat is iets hoger dan we midden in de zomer hadden gedacht. Met 10,8 ton versla je het record van vorig jaar niet, maar het blijft hoger dan het langjarig gemiddelde van 10 ton. Bij dezelfde omstandigheden als in 2006, hadden we nu een nieuw record mogen noteren.\"\n\nGraphic\n\n \nBietenaanvoer bij Suiker Unie in Dinteloord. Foto AgD\nClassification\n\n\nLanguage: Dutch; Nederlands\n\nLoad-Date: October 17, 2007\n\n\nEnd of Document","""
    print(extract_publication_date(article_text))
    article_text2 = """Bij brandbestrijding staat toekomst natie op het spel' \n\n'Bij brandbestrijding staat toekomst natie op het spel'\nde Volkskrant\nOctober 7, 1997\n\n\n© 1997 PCM Uitgevers B.V.  All rights reserved.\nSection: Pg. 7\nLength: 673 words\nByline: GERRIT DE BOER\nBody\n\n\n De Indonesische minister van Milieu, Sarwono Kusumaatmadja, acht het bestrijden van brandstichting essentieel voor de toekomst van zijn land. 'Als we onze instelling niet veranderen, zullen we als natie niet overleven', aldus Sarwono maandag in Jakarta. Sarwono en zes van zijn collega's gaven uitleg over de aanpak en de consequenties van de grootschalige bos- en veldbranden die Indonesie al wekenlang teisteren.\n Van onze medewerker\n Gerrit de Boer\n JAKARTA\n De minister liet duidelijk merken dat hij zich de afgelopen tijd heeft geergerd aan de halfslachtige aanpak van de milieuramp. Hij ontkende niet dat politieke connecties van sommige grootbedrijven daarbij mogelijk een rol hebben gespeeld. Maar daar is volgens hem nu geen sprake meer van. Door een betere informatievoorziening is iedereen nu doordrongen van de ernst van het probleem.\nOp de vraag waarom de Indonesische regering niet eerder heeft ingegrepen, antwoordde de minister: 'Het is heel moeilijk om de instelling van mensen te veranderen. Het ziet ernaar uit dat het grootste probleem van de Indonesische regering ligt bij de implementatie van wetten en regels. We moeten ons nu in de eerste plaats richten op het versterken van de uitvoerende macht, zoals de procureurs-generaal, de politie en alle andere betrokken instanties. Want daar schort het aan.'\n De persconferentie stond onder leiding van de Indonesische minister van Informatie Hartono. Naast Sarwono waren aanwezig de minister van Landbouw, Sjarifudin Baharsjah, de minister van Bosbouw Djamaloedin Soeryohadikoesoemo, de minister van Transmigratie, Siswono Yudohusodo, de minister van Verbindingen, Haryanto Dhanutirto en de minister van Algemene Werken, Radinal Moochtar.\n Sarwono liet zich vorig week in het openbaar ontvallen dat hij zich ergerde aan de lethargische houding van sommige van zijn collega's. Maar hij toonde zich maandag gelukkig over het eerste gezamenlijke optreden van de verantwoordelijke ministers. Hij reageerde enigszins geergerd op de opmerking dat die actie wel wat laat komt.\n 'Wat is laat. Mijn ministerie heeft al maanden onderzoek gedaan en aandacht gevraagd voor dit probleem, daar sta ik voor in. Ik ben moe, heb te weinig geslapen en een schorre keel van het vele praten. Ik heb al een maand op deze bijeenkomst aangedrongen. Maar nu werken we nauw samen en daar gaat het om.'\n Afgelopen vrijdag maakte de minister van Bosbouw bekend dat van 29 plantages en bosbouwbedrijven de vergunning voor het openleggen van nieuwe concessies is ingetrokken. Sarwono vermoedt dat het niet bij deze maatregel zal blijven . 'De regering is nu bezig om een volledig rapport van de situatie op te stellen. Pas als dat rapport compleet is, kunnen we beoordelen wat er moet gebeuren. Ik hoop dat we deze keer dubbel zeker stellen dat dit nooit weer gebeurt, anders zijn we voor altijd out of business. De mensen moeten begrijpen dat het ons dit keer ernst is. De tijd van onzin verkopen is voorbij.'\n De branden in Indonesie zijn vooral veroorzaakt door grote plantages en bosbouwbedrijven die om geld te besparen hun concessies openleggen door de bestaande begroeiing te verbranden. De bedrijven doen dit vrijwel ieder jaar maar als gevolg van aanhoudende droogte woeden de branden dit jaar veel langer dan normaal.\n Tot op heden hebben tienduizenden mensen zich in klinieken en ziekenhuizen laten behandelen voor ademhalingsstoornissen en andere aan de rook gerelateerde gezondheidsproblemen. Volgens de Indonesische milieu-organisatie Walhi zijn meer dan dertig mensen om het leven gekomen als gevolg van de ramp.\n Volgens officiele cijfers van het ministerie van Bosbouw is ruim 96 duizend hectare bos verloren gegaan. Maar milieu-organisaties schatten dat dit getal veel hoger ligt. Ook zijn veel woningen voor transmigranten (inwoners van de overbevolkte eilanden Java en Bali die naar elders worden verhuisd) in vlammen opgegaan. De materiele schade ten gevolge van de ramp loopt in de velen tientallen miljoenen.\n Milieuverontreiniging ; Natuur en Milieu ; Milieu ; Branden ; Rampen en Ongevallen\nClassification\n\n\nLanguage: DUTCH\n\nGeographic: JAKARTA, INDONESIA (73%); INDONESIA (79%)\n\nLoad-Date: May 8, 2003\n\n\nEnd of Document"""


    print(extract_publication_date(article_text2))  