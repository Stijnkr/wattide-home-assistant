# Wattide voor Home Assistant

Wattide vertelt wanneer je de wasmachine, droger of vaatwasser het best aanzet, zodat je je eigen zonnestroom of de goedkoopste uren gebruikt. Je krijgt per apparaat de beste starttijd voor vandaag en morgen. Wattide geeft advies. Zelf schakelen doet Wattide alleen als jij daar per apparaat voor kiest: een elektrische boiler via een stekker, en een wasmachine of droger van Samsung.

Dit is een eerste versie.

## Wat je nodig hebt

- Home Assistant 2026.10.4 of nieuwer. Getest met 2026.10.4 en 2026.12.3.
- Een ingesteld energiedashboard, met een meter voor afname van het net. Heb je zonnepanelen of een thuisbatterij, dan ook de meters voor teruglevering, opwek en batterij.

## Wat heb je eraan?

- **Zonnepanelen**: Salderen stopt op 1 januari 2027. Stroom die je zelf gebruikt is daarna meer waard dan stroom die je teruglevert.
- **Dynamisch contract**: Wattide haalt de beursprijzen zelf op en kiest de goedkope uren, samen met je eigen zon. Dat werkt alleen met Nederlandse prijzen.
- **Dag- en nachttarief**: Wattide rekent met je daluren en het weekend. Op feestdagen rekent het met het normale tarief.
- **Vaste prijs zonder zonnepanelen en zonder gratis uren**: het tijdstip maakt dan niet uit, en dat zegt Wattide ook.
- **Thuisbatterij**: Wattide houdt je batterij en je verbruik uit elkaar, maar plant de batterij niet. Je ziet geen bedragen, omdat die dan te hoog zouden zijn.

Heb je vier weken aan metingen, dan vergelijkt Wattide wat je met een vast en met een dynamisch contract had betaald. Met bijna een jaar aan metingen zie je ook of een thuisbatterij loont, en wat je er hooguit voor moet betalen. De prijs van je vaste contract vul je op de pagina zelf in.

Op de pagina zie je ook wat het je oplevert: per week en maand hoeveel zonnestroom je zelf gebruikte en wat dat bespaarde, en hoeveel het scheelde dat je apparaten op een goed moment draaiden. Wattide vergelijkt elke beurt met een willekeurig moment op dezelfde dag. Met een thuisbatterij zie je dit niet.

## Installeren

Vanaf Home Assistant 2026.11, met de ingebouwde Marketplace:

1. Open [Wattide in je Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Stijnkr&repository=wattide-home-assistant&category=integration). Lukt dat niet, ga dan naar **Instellingen > Marketplace**, voeg een repository toe met een link en vul `Stijnkr/wattide-home-assistant` in. Home Assistant vraagt je de eerste keer om GitHub te verbinden.
2. Installeer Wattide en herstart Home Assistant.

Nieuwe versies verschijnen daarna vanzelf bij **Instellingen > Updates**.

Met Home Assistant 2026.10: voeg dezelfde repository in [HACS](https://hacs.xyz/) toe als integratie.

Zonder Marketplace of HACS: zet de map `custom_components/wattide` in de map `custom_components` van je Home Assistant en herstart.

## Instellen

1. Kies **Instellingen > Apparaten & diensten > Integratie toevoegen > Wattide** en vul je zonnepanelen en je stroomcontract in. Heb je een warmtepomp of elektrische boiler met een eigen meter in het energiedashboard, kies die dan ook. Voor een boiler zoekt Wattide elke dag het beste moment om op te warmen, tussen de tijden die je opgeeft.
   Kies je ook de stekker van de boiler, dan zet Wattide die elke dag aan op het beste moment, en minstens zo lang als je instelt. Zet je eigen tijdschema voor de boiler dan uit. Bedien je de stekker zelf, dan blijft Wattide er tot de volgende dag af. Houd rekening met legionella: het water in een boiler moet geregeld tot minstens 60 graden opwarmen. Verwijder of pauzeer je Wattide, dan blijft de stekker staan zoals hij staat.
   Een warmtepomp volgt het weer en wordt alleen voorspeld.
2. Kies bij Wattide **Apparaat toevoegen** voor je wasmachine, droger, vaatwasser of elektrische auto. Duur en verbruik zijn vooraf ingevuld; pas ze aan als je ze weet. Je kunt daar ook uren met gratis stroom invullen.
3. Was en droog je liever niet op dezelfde dag? Kies bij de droger **Komt na** de wasmachine en zet **Op een andere dag** aan. Vul bij apparaten die niet elke dag draaien het aantal beurten per week in. Heeft een apparaat een eigen energiemeter, kies die dan: Wattide ziet zelf wanneer het draait.
4. Heb je een wasmachine of droger van Samsung met Smart Control? Dan kan Wattide die zelf starten. Zet daarvoor eerst [LocalThings](https://github.com/mbillow/localthings) in Home Assistant, een gratis integratie van een andere maker, en voeg daar je machine toe. Kies die daarna in Wattide bij het apparaat, met het programma en de temperatuur. Doe de was erin, sluit de deur en zet Smart Control aan op het apparaat: Wattide start hem dan één keer, op het beste moment. Zet je Smart Control uit of start je zelf, dan doet Wattide niets. Voor een volgende beurt zet je Smart Control opnieuw aan. Maak na elke droogbeurt het pluizenfilter schoon, en laat de machines liever niet draaien als er niemand thuis is.
5. Kun je je vaatwasser of een ander apparaat alleen een aantal uren uitstellen? Kies dan bij het apparaat wat de **Uitstelknop** kan. Bij een vaatwasser staat die al op hele uren. Op de pagina Wattide zie je dan hoeveel uur je moet uitstellen als je hem nu instelt.
6. Wil je een bericht als een apparaat aan kan? Kies dan een telefoon, en zet de melding per apparaat aan.

Daarna staat **Wattide** in het menu van Home Assistant. Die pagina zit in de integratie: je hoeft er geen kaarten of andere integraties voor te installeren. Je ziet er wat je wanneer het best aanzet, de zon en het verbruik van vandaag en morgen, en hoe goed de voorspelling was.

Verwachte zon in de grafiek van het energiedashboard krijg je door daar bij je zonnepanelen Wattide als voorspelling te kiezen.

## Hoe het werkt

Wattide leert van de metingen die Home Assistant al bewaart en haalt het weer op bij [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Daarvoor gaan alleen je locatie, afgerond op ongeveer een kilometer, en de helling en richting van je panelen naar Open-Meteo. Met een dynamisch contract haalt Wattide de beursprijzen op bij [Energy-Charts](https://www.energy-charts.info/) of, als die niet bereikbaar is, bij EnergyZero. Daar gaat niets over jou naartoe. Je metingen blijven in huis.

Elk kwartier komt er een nieuwe voorspelling. Hoe goed die was, zie je na een paar dagen bij de sensoren "Fout voorspelling". Krijgt Wattide drie uur geen metingen, dan zie je dat bij **Instellingen > Reparaties**.

## Meehelpen

De bestanden hier worden gemaakt vanuit een andere repository. Meld fouten en ideeën daarom als [issue](https://github.com/Stijnkr/wattide-home-assistant/issues). Zet er geen adres, locatie of toegangstoken in.

## Licentie

[MIT](LICENSE)
