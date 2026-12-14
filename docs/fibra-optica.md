# Fibra òptica al laboratori

El laboratori té material per treballar la fibra òptica de punta a punta: preparar i fusionar fibres, connectar-les amb latiguillos i *pigtails* SC, i fer enllaços reals entre equips. És la part pràctica dels apartats [1.9 Tipus de cablatge Ethernet](teoria/1-caracteritzacio-xarxes.md#19-tipus-de-cablatge-ethernet), [2.1 Els medis físics](teoria/2-integracio-elements.md#21-els-medis-fisics) i [2.4 Factors físics que afecten la transmissió](teoria/2-integracio-elements.md#24-factors-fisics-que-afecten-la-transmissio).

!!! abstract "On es fa servir"
    - **A2** (RA2): mitjans de transmissió, muntatge i comprovació de cables (criteris 2.1, 2.2 i 2.3), integració d'un equip amb targeta de fibra (2.5, 2.6 i 2.7).
    - **A3** (RA3): enllaç de fibra entre commutadors, si hi ha transceptors SFP compatibles.

## Material

| Material | Què és | Característiques |
| --- | --- | --- |
| **Talladores FC-200 i FC-300** | Talladores (*cleavers*) de fibra: fan un tall pla i perpendicular al vidre | Treballen fibres de 125 µm de revestiment amb recobriment de 250 µm o 900 µm. Un mal tall és la causa més habitual d'una fusió dolenta |
| **Fusionadora KF-2000** | Fusiona dues fibres amb un arc elèctric després d'alinear-les | Fa l'alineament, la fusió, l'estimació de la pèrdua i l'escalfament del protector termoretràctil |
| ***Pigtails* SC** | Un tros de fibra amb un connector SC en un extrem i la fibra nua a l'altre, per fusionar-la | S'ha de confirmar si són multimode (50/125 o 62,5/125) o monomode (9/125): **no es poden barrejar** |
| **Latiguillos SC–SC** | Cables de fibra amb connector SC als dos extrems | Dúplex (dues fibres) per als enllaços |
| **Convertidors LNK-1100** | Convertidors de mitjà 10/100BASE-TX (RJ-45) ↔ **100BASE-FX** (fibra) | Multimode, **1310 nm**, fins a 2 km, connectors SC dúplex, alimentació externa. Funcionen **per parelles** |
| **Targeta StarTech PEX1000MMSC2** | Targeta de xarxa PCI Express x1 amb port de fibra SC dúplex | **1000BASE-SX** (Gigabit multimode): fins a 550 m amb fibra 50/125 µm i 220 m amb 62,5/125 µm. Només funciona a 1 Gbit/s |

!!! warning "La targeta i els convertidors no es poden connectar entre si"
    Els convertidors LNK-1100 són **100BASE-FX a 1310 nm** i la targeta StarTech és **1000BASE-SX** (que treballa a 850 nm) i només a 1 Gbit/s. Tenen velocitat i longitud d'ona diferents: l'enllaç no s'aixeca. Cada equip s'ha de connectar amb un altre del mateix estàndard:

    | Equip | Es pot connectar amb |
    | --- | --- |
    | Convertidor LNK-1100 | Un altre LNK-1100, o qualsevol port 100BASE-FX multimode a 1310 nm |
    | Targeta StarTech PEX1000MMSC2 | Una altra PEX1000MMSC2, o un port de commutador amb transceptor **1000BASE-SX** (per exemple, un SFP SX en un Catalyst 2960-X o 3850) i un adaptador LC–SC si el transceptor és LC |

    És un bon exemple per a l'alumnat: «és fibra i té connector SC» no vol dir que sigui compatible. Cal que coincideixin l'estàndard, la velocitat, la longitud d'ona i el tipus de fibra.

## Seguretat

- **Restes de fibra**: els trossos que sobren després de tallar són agulles de vidre gairebé invisibles que es claven a la pell i als ulls. Es recullen amb cinta adhesiva o al dipòsit de la talladora i es llencen en un **contenidor tancat** per a residus de fibra. No es menja ni es beu a la taula de treball, i no es frega els ulls.
- **Llum làser**: les longituds d'ona de 850 nm i 1310 nm són **invisibles**. No es mira mai l'extrem d'una fibra o d'un connector connectat a un equip encès. Per comprovar la continuïtat es fa servir un localitzador visual (llum vermella) amb l'altre extrem desconnectat dels equips.
- **Fusionadora**: l'arc elèctric és d'alta tensió. Les tapes s'han de tancar abans de fusionar i no s'ha de fer servir a prop de l'alcohol de neteja obert.
- **Alcohol isopropílic**: inflamable. Ampolla tancada, en poca quantitat, i lluny de la fusionadora.
- Ulleres de protecció durant el pelat i el tall.

## Pràctica 1. Fusionar un *pigtail* SC

Objectiu: allargar o reparar un enllaç fusionant un *pigtail* SC a una fibra (o dos *pigtails* entre si) i obtenir un empalmament amb poca pèrdua.

1. **Preparar**: posar el protector termoretràctil a una de les dues fibres **abans** de fusionar (després ja no hi entra).
2. **Pelar**: treure el recobriment de 900 µm i el de 250 µm amb la pelacables de fibra fins a deixar uns 30–40 mm de vidre nu (125 µm).
3. **Netejar**: passar per la fibra nua un drap que no deixi pèl amb alcohol isopropílic. A partir d'aquí, el vidre no s'ha de tocar amb els dits.
4. **Tallar**: posar la fibra a la talladora (FC-200 o FC-300) a la longitud de tall que indiqui la fusionadora (normalment entre 10 i 16 mm) i tallar. Recollir la resta de fibra.
5. **Fusionar**: col·locar les dues fibres a les ranures en V de la KF-2000 sense que la punta toqui res, tancar les tapes i iniciar la fusió. L'equip alinea les fibres, comprova el tall (si l'angle és massa gran, cal tornar a tallar) i fa l'arc.
6. **Comprovar**: anotar la **pèrdua estimada** que mostra la fusionadora. Una bona fusió té una pèrdua d'unes poques centèsimes de dB; si passa d'uns 0,1 dB, convé repetir-la.
7. **Protegir**: centrar el protector sobre l'empalmament i posar-lo al forn de la fusionadora fins que es contregui.
8. **Verificar** la continuïtat amb el localitzador visual i, si n'hi ha, mesurar la pèrdua total amb una font de llum i un mesurador de potència (o amb un OTDR).

| Problema | Causa probable |
| --- | --- |
| La fusionadora rebutja el tall | Angle de tall massa gran, extrem trencat o brut: tornar a pelar, netejar i tallar |
| Bombolles o fibra més prima a l'empalmament | Fibra bruta, tall dolent, elèctrodes gastats o paràmetres de fusió no adequats al tipus de fibra |
| Pèrdua alta | Fibres de tipus diferent (multimode amb monomode), mal alineament, tall dolent |
| La fibra es trenca en treure-la | Vidre tocat o ratllat després de netejar |

## Pràctica 2. Enllaç de 100 Mbit/s amb els convertidors

```text
[PC1] --RJ-45-- [LNK-1100] ==== latiguillo SC–SC dúplex ==== [LNK-1100] --RJ-45-- [Commutador / PC2]
```

1. Connectar el port RJ-45 de cada convertidor a un equip i alimentar-los.
2. Connectar la fibra **creuant les dues fibres**: la sortida (TX) d'un convertidor ha d'anar a l'entrada (RX) de l'altre. Els latiguillos dúplex ja venen creuats; si l'enllaç no s'aixeca, cal intercanviar les dues fibres en un extrem.
3. Comprovar els LED de fibra (FX) i de coure (TX) de tots dos convertidors.
4. Configurar adreces IP a tots dos extrems, fer `ping` i mesurar el rendiment amb `iperf3`. El resultat ha de rondar els 94 Mbit/s: el límit és el de Fast Ethernet.
5. Afegir-hi un empalmament de la pràctica 1 i tornar a mesurar: a aquestes distàncies no s'ha de notar.

## Pràctica 3. Targeta de fibra Gigabit en un equip

1. Instal·lar la targeta en una ranura PCI Express (amb el suport de perfil baix si cal) en un PC o en el servidor.
2. Comprovar que el sistema la detecta. A Linux, el xip Realtek fa servir el controlador `r8169`:

    ```bash
    lspci -nn | grep -i ethernet
    ip -br link
    sudo ethtool enp3s0           # ha de mostrar 1000Mb/s, Full, Port: FIBRE (segons el controlador)
    ```

    A Windows, el controlador es pot descarregar del web de StarTech o de Realtek.

3. Connectar-la a un port 1000BASE-SX d'un commutador (transceptor SFP SX, amb un latiguillo SC–LC si el transceptor és LC) o a una altra targeta igual.
4. Configurar l'adreçament, fer `ping` i mesurar amb `iperf3` (al voltant de 940 Mbit/s).
5. Al commutador Cisco, comprovar l'estat del port i, si el transceptor ho admet, la potència rebuda:

    ```text
    S1# show interfaces gigabitethernet1/0/49 status
    S1# show interfaces transceiver detail
    ```

## Lliurables i avaluació

Aquesta part es lliura dins de la **Pt2** (vegeu la programació):

- Fotografies del procés i de la pantalla de la fusionadora amb la pèrdua estimada.
- Esquema de cada enllaç (equips, estàndard, tipus de fibra, connectors, longitud).
- Resultats de `ping`, `iperf3` i `ethtool` o `show interfaces`.
- Explicació breu de per què la targeta i els convertidors no es poden connectar entre si.

Criteris: 2.1 (estàndards cablejats), 2.2 i 2.3 (muntatge i comprovació), 2.6 i 2.7 (integració i connectivitat).
