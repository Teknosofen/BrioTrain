# Överlämning: litet tåg för Brio-räls

Underlag för att fortsätta arbetet i en ny Claude-chatt. Skrivet 2026-12-27.
Användaren skriver mest svenska, ibland engelska. Svara på det språk som används.

## Målet
Ett litet lok av Brio-typ till ett litet barn. 3D-utskrivet i två färger, två motorer så att alla fyra hjul drivs,
styrt via wifi från en XIAO ESP32-S3. En 5 mm trefärgs lysdiod framåt med valbar färg. Batteriet ligger i en vagn.

## Läget nu
- Lok och batterivagn är färdigritade och krockfria i CAD-modellen. **Inget är provutskrivet.**
- Källan är CadQuery-skript i `cad-kallkod/`. Läs `README.md` där först: koordinater, parametrar, kablar, begränsningar.
- Användaren planerade att lägga skripten i ett repo och fortsätta i Claude Code. Kopplingsschemat görs där, inte här.
- Inga publicerade artefakter finns i chatten, bara filer. Alla aktuella filer ligger i det här paketet.

## Vad användaren har bestämt
1. Två motorer enligt MotorBody.step (genomgående axel), en per hjulpar.
2. Boost, DRV8871 och XIAO ska få plats i loket.
3. Chassi och kaross i två barnvänliga färger. Gult och turkost är Claudes förslag, inte användarens val.
4. USB-porten på XIAO ska nås utifrån. Loket styrs via wifi.
5. Korten monteras separat och användaren löder kablar mellan dem, från kortens ovansida.
6. Batteriet är en vanlig 18650-cell.
7. Det ska finnas plats för lödningar mellan kortens undersida och väggarna. XIAO ska hållas av L-stöd vid USB-änden.

## Hur modellen växte fram
| Steg | Resultat |
|---|---|
| 1 | Lok: främre motorn ligger, bakre står upp i hytten. Det ger 38 mm axelavstånd. |
| 2 | Batterivagn med 18650-hållare, plats för TP4056 med USB-C baktill, dragstång 14 mm mellan hålen. |
| 3 | Korten flyttade inåt: 2,5 mm bakom XIAO och DRV8871, 2,4 mm under boost-kortets ändar. Två L-stöd för XIAO, det nedre är en egen del (`xiao_stod`). |
| 4 | Skripten gjorda flyttbara med README. |

Skriv ut den senaste versionen. Kaross, chassi och tak ändrades i steg 3, så äldre utskrifter passar inte ihop med dem.

## Skriva ut
| Fil | Antal | Färg | Kommentar |
|---|---|---|---|
| chassi | 1 | gul | ligger upp och ner, inget stöd bör behövas |
| kaross | 1 | turkos | kan behöva stöd under pannans tak och vid lysdioden |
| tak | 1 | gul | limmas |
| hjul_4st | 4 | gul | filen innehåller ETT hjul |
| xiao_stod | 1 | valfri | limmas i chassits ficka innan karossen sätts på |
| vagn_chassi | 1 | gul | ligger upp och ner |
| vagn_kaross | 1 | turkos | behöver stöd invändigt under taket |
| vagn_hjul_4st | 4 | gul | filen innehåller ETT hjul |
| dragstang | 1 | gul | |

## Köpa
Lok: 4 M2x16 med mutter, 3 M3x10, 4 O-ringar 20x2 mm, 1 mm skumtejp till boost-kortet.
Vagn: 18650-hållare (max 77 x 21,5 mm, ca 20 mm hög med cell), TP4056 USB-C med skyddskrets (max 29 x 17,5 x 4,5 mm),
2 stålaxlar 3 x 30 mm, 4 M3x10, 2 M3x14 med låsmutter, skumtejp.
Övrigt: kontakt på kabeln mellan vagn och lok, motstånd 220 / 100 / 100 ohm, lim.

## Fakta som togs fram
- Brio-räls: spår 6 mm breda, 3 mm djupa, 26 mm mellan mittlinjerna. Kurvor med 90 och 182 mm innerradie.
  Källa: https://woodenrailway.info/track/brio-track-guide
- XIAO ESP32-S3 laddar med bara 50 mA, därför egen laddmodul i vagnen. BAT-minus sitter närmast USB. GPIO3 (D2) är strapping-stift.
  Källa: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started
- DRV8871 kräver 6,5-45 V på VM. Källa: https://www.ti.com/lit/gpn/drv8871
- Boost-kortets mått stämmer med en XL6009-modul (antagande, chippet är inte avläst). Uppgifter om lägsta inspänning
  varierar mellan 3 och 5 V. En 18650-cell ger ca 3,0-4,2 V, så det måste testas.

## Antaganden att kontrollera
- Motoraxeln är rund och 2,5 mm enligt STEP-filen. Mät och provskriv ett hjul först.
- DRV8871-filen visar ett tomt kretskort. Kablarna löds direkt, utan skruvplintar.
- XIAO används utan kameradelen.
- Motorernas märkspänning är okänd. Boost-spänning runt 7 V är ett förslag.
- Minsta kurvan har bara 0,04 mm beräknad hjulmarginal. Öka inte axelavstånd eller hjulbredd.

## Öppna frågor
1. Mått på strömbrytare, C1 och C2. De nämndes i användarens granskning men är inte ritade, och deras värden är okända.
   Fritt bakom bakre motorn: 14 x 10 x 8 mm. Över boost-kortet: 22 x 12 x 2,9 mm.
2. Ska avståndet bakom laddmodulen i vagnen ökas från 1 till 2,5 mm? Användaren har inte svarat.
3. Antenn: 20 x 17 x 6 mm är fritt under taket ovanför motorn. Inget fäste är ritat.
4. Programvaran till XIAO (wifi, motor-PWM, lysdiod) är inte påbörjad i den här chatten.

## Säkerhet
Batteriet ska ha skyddskrets och ligga bakom skruvat lock. Dra ur loket vid laddning. Koppla aldrig ihop B- och OUT-.
Hjul, O-ringar och lysdiod är små nog att sväljas, så de måste sitta fast. Löd aldrig direkt på cellen.
