# Wattide voor Home Assistant

Wattide vertelt wanneer je de wasmachine, droger of vaatwasser het best aanzet, zodat je je eigen zonnestroom gebruikt en zo min mogelijk teruglevert. Je krijgt per apparaat de beste starttijd voor vandaag en morgen. Wattide geeft advies en schakelt niets.

Dit is een eerste versie.

## Wat je nodig hebt

- Home Assistant 2026.10.4 of nieuwer. Getest met 2026.10.4 en 2026.12.3.
- Een ingesteld energiedashboard, met meters voor afname van het net, teruglevering en zonnepanelen.
- Geen thuisbatterij in dat dashboard: daar kan Wattide nog niet mee rekenen.

## Installeren

Met [HACS](https://hacs.xyz/):

1. Open HACS, kies de drie puntjes rechtsboven en dan **Aangepaste repositories**.
2. Vul `https://github.com/Stijnkr/wattide-home-assistant` in en kies als type **Integratie**.
3. Zoek Wattide op, kies **Downloaden** en herstart Home Assistant.

Zonder HACS: zet de map `custom_components/wattide` in de map `custom_components` van je Home Assistant en herstart.

## Instellen

1. Kies **Instellingen > Apparaten & diensten > Integratie toevoegen > Wattide** en vul je zonnepanelen in. Heb je een warmtepomp of elektrische boiler met een eigen meter in het energiedashboard, kies die dan ook.
2. Kies bij Wattide **Apparaat toevoegen** voor je wasmachine, droger en vaatwasser. Je kunt daar ook uren met gratis stroom invullen.
3. Wil je een bericht als een apparaat aan kan? Kies dan een telefoon, en zet de melding per apparaat aan.

Daarna staat **Wattide** in het menu van Home Assistant. Die pagina zit in de integratie: je hoeft geen kaarten of andere integraties te installeren. Je ziet er wat je wanneer het best aanzet, de zon en het verbruik van vandaag en morgen, en hoe goed de voorspelling was.

Verwachte zon in de grafiek van het energiedashboard krijg je door daar bij je zonnepanelen Wattide als voorspelling te kiezen.

## Hoe het werkt

Wattide leert van de metingen die Home Assistant al bewaart en haalt het weer op bij [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Daarvoor gaan alleen je locatie, afgerond op ongeveer een kilometer, en de helling en richting van je panelen naar Open-Meteo. Je metingen blijven in huis.

Elk kwartier komt er een nieuwe voorspelling. Hoe goed die was, zie je na een paar dagen bij de sensoren "Fout voorspelling".

## Meehelpen

De bestanden hier worden gemaakt vanuit een andere repository. Meld fouten en ideeën daarom als [issue](https://github.com/Stijnkr/wattide-home-assistant/issues). Zet er geen adres, locatie of toegangstoken in.
