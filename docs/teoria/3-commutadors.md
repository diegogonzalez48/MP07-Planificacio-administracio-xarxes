# 3. Configuració i administració de commutadors

!!! abstract "Resultat d'aprenentatge"
    **RA3.** Administra commutadors establint opcions de configuració per a la seva integració a la xarxa.

    Criteris d'avaluació: 3.1 connexió de commutadors entre si i amb estacions · 3.2 informació dels LED · 3.3 mètodes d'accés al mode de configuració · 3.4 fitxers de configuració · 3.5 taula d'adreces MAC · 3.6 seguretat del port · 3.7 actualització del sistema operatiu · 3.8 ordres de seguiment d'incidències · 3.9 funcionament de l'STP · 3.10 elecció del pont arrel.

    A la pràctica: [Guia del laboratori · RA3](../ra3-commutadors.md).

## 3.1 Segmentació de la xarxa. Avantatges que presenta

**Segmentar** una xarxa és dividir-la en parts més petites (segments) unides per dispositius que controlen quin trànsit passa d'una part a l'altra. Una xarxa plana, on tots els equips comparteixen un mateix segment, té problemes que creixen amb la mida:

- Més **col·lisions** si el medi és compartit (concentradors, Wi-Fi).
- Més **trànsit de difusió**: cada equip ha de processar les difusions de tots els altres.
- **Seguretat**: qualsevol equip pot veure o atacar qualsevol altre.
- **Diagnòstic**: una avaria o un bucle afecta tota la xarxa.

Avantatges de segmentar:

| Avantatge | Per què |
| --- | --- |
| **Rendiment** | Menys col·lisions i menys difusió; el trànsit local es queda al seu segment |
| **Seguretat** | Es pot filtrar el trànsit entre segments (ACL, tallafocs) i aïllar equips sensibles |
| **Gestió i diagnòstic** | Els problemes queden acotats; es pot organitzar la xarxa per funcions |
| **Escalabilitat** | Es poden afegir segments sense redissenyar els existents |
| **Qualitat de servei** | Es poden aplicar polítiques diferents a la veu, el vídeo o els servidors |

## 3.2 Commutadors i dominis de col·lisió i de difusió

### Com funciona un commutador

Un **commutador** (*switch*) és un pont multiport de capa 2. Per decidir per on envia cada trama, manté una **taula d'adreces MAC** (taula CAM) que relaciona adreces MAC amb ports:

1. **Aprenentatge**: quan entra una trama, el commutador anota la **MAC d'origen** i el port d'entrada (i renova el temporitzador si ja hi era).
2. **Reenviament**: busca la **MAC de destinació** a la taula. Si la troba, envia la trama només per aquell port.
3. **Filtratge**: si la destinació és al mateix port d'entrada, descarta la trama.
4. **Inundació** (*flooding*): si la destinació no és a la taula (unidifusió desconeguda), o és una difusió o una multidifusió, envia la trama per **tots els ports de la VLAN** excepte el d'entrada.
5. **Envelliment** (*aging*): les entrades dinàmiques s'esborren si no es fan servir durant un temps (300 s per defecte a Cisco).

### Mètodes de commutació

| Mètode | Funcionament | Latència | Errors |
| --- | --- | --- | --- |
| **Emmagatzemar i reenviar** (*store-and-forward*) | Rep tota la trama, comprova l'FCS i després la reenvia | Més alta | Descarta les trames errònies |
| **Pas directe** (*cut-through*), *fast-forward* | Reenvia en llegir la MAC de destinació | Mínima | Propaga trames errònies |
| **Pas directe**, *fragment-free* | Reenvia després dels primers 64 bytes (on es produïen les col·lisions) | Intermèdia | Filtra els fragments de col·lisió |

La majoria de commutadors d'accés fan *store-and-forward*, que també és necessari quan els ports tenen velocitats diferents. Els commutadors de centre de dades sovint fan *cut-through* per reduir la latència.

### Dominis

- Cada port d'un commutador és un **domini de col·lisió** separat. En full dúplex no hi ha col·lisions (**microsegmentació**).
- Tots els ports d'una mateixa VLAN formen un sol **domini de difusió**. Per separar dominis de difusió calen **VLAN** ([bloc 5](5-xarxes-virtuals.md)) o un **encaminador**.

### Tipus de commutadors

- **No gestionats**: sense configuració. Per a llars i petites oficines.
- **Gestionats**: amb sistema operatiu configurable (VLAN, seguretat, SNMP, STP…). Són els de les empreses.
- **De capa 3** (multicapa): a més de commutar, encaminen entre VLAN per maquinari.
- Segons el format: **fixos**, **modulars** (xassís amb targetes) i **apilables** (diverses unitats que es gestionen com una sola).
- Característiques per triar-ne un: densitat de ports, velocitats, capacitat de commutació (*forwarding rate*), PoE i pressupost de potència, enllaços de pujada (SFP/SFP+), redundància de fonts, funcions de capa 3.

## 3.3 Segmentació de xarxes

Hi ha diverses maneres de segmentar, que es combinen:

| Mètode | Capa | Què separa |
| --- | --- | --- |
| **Ponts i commutadors** | 2 | Dominis de col·lisió (microsegmentació) |
| **VLAN** | 2 | Dominis de difusió dins dels mateixos commutadors, de manera lògica |
| **Encaminadors i commutadors de capa 3** | 3 | Xarxes IP diferents; el trànsit entre elles es pot filtrar |
| **Tallafocs i zones** | 3–7 | Zones de seguretat (interna, DMZ, convidats, gestió) |
| **Microsegmentació en entorns virtualitzats** | — | Polítiques per a cada màquina virtual o contenidor |

Criteris habituals per decidir els segments:

- **Per funció o departament**: administració, producció, vendes.
- **Per tipus de dispositiu**: usuaris, servidors, telefonia, impressores, càmeres, IoT.
- **Per nivell de confiança**: convidats, gestió dels equips de xarxa, DMZ.
- **Per mida**: que cap domini de difusió sigui massa gran.

## 3.4 Formes de connexió al commutador per a la seva configuració

| Mètode | Tipus | Requisits | Observacions |
| --- | --- | --- | --- |
| **Consola** | Fora de banda | Cable de consola (RJ-45 o USB) i un emulador de terminal | Funciona sense cap configuració prèvia; és l'única manera d'accedir a un equip nou o de recuperar-lo |
| **Telnet** | En banda (per la xarxa) | Adreça IP de gestió, contrasenyes a les línies VTY | **Tot en text clar**: no s'ha de fer servir |
| **SSH** | En banda | Adreça IP, nom de domini, claus RSA, usuari local o AAA | Xifrat; és el mètode recomanat |
| **Web (HTTP/HTTPS)** | En banda | Servidor web activat | Còmode, però és una superfície d'atac més; si s'usa, només HTTPS |
| **SNMP / API (NETCONF, RESTCONF)** | En banda | Configuració específica | Per a gestió i automatització |

Paràmetres habituals de la consola: **9600 bit/s, 8 bits de dades, sense paritat, 1 bit d'aturada, sense control de flux** (9600 8N1). Emuladors: PuTTY, Tera Term, `screen` o `minicom` a Linux.

Es parla de gestió **fora de banda** (*out-of-band*) quan es fa per un camí separat del trànsit de dades (port de consola, port de gestió dedicat, xarxa de gestió apart) i **en banda** quan es fa per la mateixa xarxa que gestiona. La gestió fora de banda permet arreglar la xarxa quan la xarxa està caiguda.

## 3.5 Configuració del commutador

### Modes de la línia d'ordres (Cisco IOS)

| Mode | Indicador | Com s'hi entra | Què permet |
| --- | --- | --- | --- |
| EXEC d'usuari | `S1>` | En connectar-se | Consultes limitades |
| EXEC privilegiat | `S1#` | `enable` | Totes les consultes, desar, reiniciar, depurar |
| Configuració global | `S1(config)#` | `configure terminal` | Canvis que afecten tot l'equip |
| Submodes | `S1(config-if)#`, `S1(config-line)#`, `S1(config-vlan)#` | `interface`, `line`, `vlan` | Configuració d'un element concret |

Ajudes: `?` mostra les opcions; el tabulador completa; les ordres es poden abreujar si no són ambigües (`conf t`, `sh run`); `exit` puja un nivell i `end` (o Ctrl+Z) torna al mode privilegiat; `do` permet executar una ordre de consulta des del mode de configuració; `no` davant d'una ordre la desfà.

### Configuració bàsica i accés segur

```text
Switch> enable
Switch# configure terminal
Switch(config)# hostname S1
S1(config)# no ip domain-lookup
S1(config)# enable secret <contrasenya-privilegiada>
S1(config)# service password-encryption
S1(config)# banner motd # Accés restringit al personal autoritzat #
S1(config)# line console 0
S1(config-line)#  password <contrasenya-consola>
S1(config-line)#  login
S1(config-line)#  logging synchronous
S1(config-line)#  exec-timeout 10 0
S1(config-line)# exit
! Adreça de gestió en una interfície virtual de VLAN (SVI)
S1(config)# interface vlan 99
S1(config-if)#  ip address 192.168.99.2 255.255.255.0
S1(config-if)#  no shutdown
S1(config-if)# exit
S1(config)# ip default-gateway 192.168.99.1
! SSH versió 2 amb usuari local
S1(config)# ip domain-name exemple.local
S1(config)# crypto key generate rsa general-keys modulus 2048
S1(config)# ip ssh version 2
S1(config)# username admin privilege 15 secret <contrasenya-admin>
S1(config)# line vty 0 15
S1(config-line)#  login local
S1(config-line)#  transport input ssh
S1(config-line)# end
S1# copy running-config startup-config
```

Notes:

- Un commutador de capa 2 no encamina: la **SVI** només serveix per gestionar-lo, i necessita `ip default-gateway` per respondre a equips d'altres xarxes.
- `enable secret` es guarda amb un hash; `enable password` i les contrasenyes de línia es guarden en text clar si no s'activa `service password-encryption`, que només les ofusca amb un algorisme reversible. Les versions recents de l'IOS permeten `algorithm-type scrypt` per als *secrets*.
- El mòdul de seguretat en xarxes amplia aquesta configuració (AAA, RADIUS, bloqueig d'intents d'inici de sessió).

### Configuració de les interfícies

```text
S1(config)# interface gigabitethernet0/1
S1(config-if)#  description Enllaç cap a S2
S1(config-if)#  speed auto
S1(config-if)#  duplex auto
S1(config-if)#  no shutdown
S1(config)# interface range fastethernet0/10 - 24
S1(config-if-range)#  shutdown
```

Bona pràctica: apagar els ports que no es fan servir i descriure els que sí.

### Fitxers de configuració (criteri 3.4)

| Fitxer | On és | Contingut |
| --- | --- | --- |
| **running-config** | RAM | La configuració en ús; es perd en apagar l'equip |
| **startup-config** | NVRAM (al Catalyst 2960, `flash:config.text`) | La que es carrega en arrencar |
| **vlan.dat** | Flaix | La base de dades de VLAN (rang normal) |
| **Imatge de l'IOS** | Flaix | El sistema operatiu |

```text
S1# show running-config
S1# show startup-config
S1# copy running-config startup-config      ! desar
S1# copy running-config tftp:               ! còpia de seguretat a un servidor TFTP
S1# show flash:
S1# erase startup-config                     ! esborrar la configuració
S1# delete flash:vlan.dat                    ! esborrar les VLAN
S1# reload
```

Per tornar a l'estat de fàbrica cal esborrar la *startup-config* **i** el fitxer `vlan.dat`, i reiniciar.

### Seqüència d'arrencada del commutador

1. **POST**: autodiagnòstic del maquinari (CPU, memòria, ports).
2. **Carregador d'arrencada** (*boot loader*): inicialitza la CPU i el sistema de fitxers de la flaix.
3. Càrrega de l'**IOS**: la imatge indicada a la variable BOOT (`boot system`) o, si no n'hi ha, la primera imatge vàlida de la flaix.
4. L'IOS carrega la **startup-config**. Si no n'hi ha, ofereix el diàleg de configuració inicial.

Si l'IOS no arrenca, el carregador d'arrencada dona una línia d'ordres per recuperar l'equip (`switch:`), on es pot inicialitzar la flaix, carregar una imatge per Xmodem o TFTP, o saltar-se la configuració per recuperar contrasenyes.

## 3.6 Configuració estàtica i dinàmica de la taula d'adreces MAC

### Entrades dinàmiques

Les aprèn el commutador sol, a partir de la MAC d'origen de les trames, i caduquen per envelliment:

```text
S1# show mac address-table
          Mac Address Table
-------------------------------------------
Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
  10    0050.7966.6800    DYNAMIC     Gi0/3
  10    0050.7966.6801    DYNAMIC     Gi0/4
  99    00d0.ba11.2201    DYNAMIC     Gi0/24
S1# show mac address-table dynamic interface gi0/3
S1# show mac address-table count
S1# show mac address-table aging-time
S1(config)# mac address-table aging-time 600
S1# clear mac address-table dynamic
```

Si diverses MAC apareixen al mateix port, al darrere hi ha un altre commutador, un concentrador, un telèfon IP amb un PC o un servidor amb màquines virtuals. Si una MAC canvia de port contínuament (*MAC flapping*), sol indicar un bucle o una duplicació.

### Entrades estàtiques

Les configura l'administrador, no caduquen i tenen prioritat sobre les dinàmiques:

```text
S1(config)# mac address-table static 0050.7966.6800 vlan 10 interface gigabitethernet0/3
S1# show mac address-table static
```

Serveixen per fixar on és un servidor crític o per evitar l'inundació de certes adreces. Si l'equip es mou de port, deixarà de rebre trànsit fins que s'actualitzi l'entrada.

!!! warning "Desbordament de la taula"
    La taula té una mida limitada. Un atacant que envia milers de trames amb MAC d'origen falses (*MAC flooding*) l'omple i força el commutador a inundar tot el trànsit, que així pot capturar. La **seguretat del port** limita el nombre de MAC per port i és la contramesura bàsica.

## Complements per als criteris d'avaluació

### Connexió de commutadors (criteri 3.1)

- **Estacions**: a ports d'accés, amb cable directe.
- **Entre commutadors**: per ports d'enllaç de pujada (*uplink*) de més velocitat, sovint per fibra amb transceptors SFP. Amb cable de coure: creuat en teoria, directe si els equips tenen Auto-MDIX.
- **Redundància**: diversos enllaços entre commutadors, controlats per STP perquè no facin bucles, o agrupats en un **EtherChannel** (diversos enllaços físics que es comporten com un de lògic: LACP, IEEE 802.1AX).
- **Apilament**: cables específics que uneixen diversos commutadors en un sol equip lògic.

### Indicadors LED (criteri 3.2)

Els noms varien segons el model; en un Catalyst 2960 típic:

| LED | Significat |
| --- | --- |
| **SYST** | Apagat: sense alimentació. Verd: funcionament normal. Ambre: alimentat però amb un error (POST fallit) |
| **RPS** | Estat de la font d'alimentació redundant |
| **Botó Mode** | Canvia què mostren els LED dels ports: **STAT** (estat), **SPEED** (velocitat), **DUPLX** (dúplex), **PoE** |
| **Port en mode STAT** | Apagat: sense enllaç. Verd: enllaç. Verd intermitent: activitat. Ambre: port bloquejat (per exemple, per STP mentre convergeix) o desactivat. Verd i ambre alternats: errors a l'enllaç |
| **Port en mode SPEED** | Apagat: 10 Mbit/s. Verd: 100 Mbit/s. Verd intermitent: 1000 Mbit/s |
| **Port en mode DUPLX** | Verd: full dúplex. Apagat: semidúplex |

Cal consultar sempre la guia d'instal·lació del model concret.

### Seguretat del port (criteri 3.6)

La **seguretat del port** limita quines MAC i quantes poden fer servir un port d'accés:

```text
S1(config)# interface range fastethernet0/1 - 20
S1(config-if-range)#  switchport mode access
S1(config-if-range)#  switchport port-security
S1(config-if-range)#  switchport port-security maximum 2
S1(config-if-range)#  switchport port-security mac-address sticky
S1(config-if-range)#  switchport port-security violation restrict
S1# show port-security
S1# show port-security interface fastethernet0/1
S1# show interfaces status err-disabled
```

- Les MAC permeses poden ser **estàtiques** (escrites a mà), **dinàmiques** (apreses i perdudes en reiniciar) o **sticky** (apreses i afegides a la *running-config*; es conserven si es desa la configuració).
- Modes de violació:

| Mode | Descarta el trànsit no permès | Avisa (syslog, SNMP, comptador) | Apaga el port |
| --- | --- | --- | --- |
| **protect** | Sí | No | No |
| **restrict** | Sí | Sí | No |
| **shutdown** (per defecte) | Sí | Sí | Sí: estat *err-disabled* |

Per recuperar un port en *err-disabled*: corregir la causa i fer `shutdown` i `no shutdown` a la interfície, o configurar la recuperació automàtica (`errdisable recovery cause psecure-violation`).

### Actualització del sistema operatiu (criteri 3.7)

1. Comprovar la versió actual, el model i la memòria (`show version`, `show flash:`), i triar una versió recomanada pel fabricant per a aquell model, consultant-ne les notes de versió.
2. Fer una còpia de la configuració i de la imatge actual.
3. Copiar la imatge nova a la flaix, per TFTP, SCP, FTP o USB: `copy tftp: flash:`.
4. Verificar la integritat comparant el hash amb el publicat: `verify /md5 flash:<imatge>` (o SHA-512, segons el model).
5. Indicar la imatge d'arrencada (`boot system flash:<imatge>`), desar i reiniciar en una finestra de manteniment.
6. Comprovar la versió nova (`show version`) i el funcionament.

En equips amb IOS XE, a més del mode *bundle* hi ha el mode **install** (`install add file … activate commit`), que és el recomanat.

### Ordres de seguiment d'incidències (criteri 3.8)

| Ordre | Per a què |
| --- | --- |
| `show interfaces` | Estat (*up/down*), velocitat, dúplex, comptadors d'errors |
| `show interfaces status` | Resum de tots els ports: estat, VLAN, velocitat, dúplex |
| `show ip interface brief` | Estat i adreces de les interfícies |
| `show mac address-table` | On són les MAC |
| `show spanning-tree` | Rols i estats STP |
| `show logging` | Missatges del sistema |
| `show cdp neighbors detail` / `show lldp neighbors` | Equips veïns i ports on estan connectats |
| `show version` | Versió, temps en marxa, motiu de l'últim reinici |
| `debug …` | Depuració en temps real (amb compte: consumeix CPU) |

Interpretació dels comptadors de `show interfaces`:

| Comptador | Possible causa |
| --- | --- |
| **CRC** i **input errors** | Cable o connector en mal estat, interferències |
| **Runts** (< 64 bytes) | Col·lisions, problemes de dúplex o de la targeta |
| **Giants** (> 1518 bytes) | MTU diferent, *jumbo frames* no configurades a tot el camí |
| **Late collisions** | **Desajust de dúplex** o cable massa llarg |
| **Output drops** | Congestió del port de sortida |

Problemes típics: enllaç que no s'aixeca (cable, port apagat, *err-disabled*, velocitat fixada diferent), desajust de dúplex, port a la VLAN equivocada, bucle de capa 2.

### El protocol d'arbre d'expansió, STP (criteris 3.9 i 3.10)

#### El problema dels bucles

Per tenir redundància es connecten els commutadors per més d'un camí. Però a la capa 2 les trames no tenen TTL i els commutadors inunden la difusió, de manera que un bucle provoca:

- **Tempestes de difusió**: les difusions circulen indefinidament i es multipliquen fins a saturar la xarxa.
- **Inestabilitat de la taula MAC**: la mateixa MAC apareix alternativament a ports diferents.
- **Trames duplicades** als destinataris.

El **protocol d'arbre d'expansió** (STP, IEEE 802.1D) evita els bucles **bloquejant** de manera lògica els ports redundants, i els reactiva si falla el camí principal.

#### L'algorisme

Els commutadors s'intercanvien missatges **BPDU** i segueixen aquests passos:

1. **Elecció del pont arrel** (*root bridge*): guanya el commutador amb l'**identificador de pont (BID)** més baix. El BID és la **prioritat** (per defecte 32768, configurable en múltiples de 4096) més l'**identificador de VLAN** (*extended system ID*) i la **MAC** del commutador. Per això, amb prioritats per defecte, a la VLAN 1 es veu 32769, i guanya la MAC més baixa (sovint el commutador més antic, que no és el que convé).
2. **Ports arrel**: cada commutador que no és l'arrel tria **un port arrel**, el de menor **cost del camí cap a l'arrel**. Si hi ha empat: el BID més baix del veí, i després l'identificador de port més baix del veí (prioritat + número).
3. **Ports designats**: a cada segment, el port amb el millor camí cap a l'arrel és el **designat** i reenvia. Tots els ports del pont arrel són designats.
4. **Ports alternatius o bloquejats**: els que no són ni arrel ni designats no reenvien trànsit.

Cost de cada enllaç segons la velocitat:

| Velocitat | Cost curt (802.1D-1998) | Cost llarg (802.1t) |
| --- | --- | --- |
| 10 Mbit/s | 100 | 2 000 000 |
| 100 Mbit/s | 19 | 200 000 |
| 1 Gbit/s | 4 | 20 000 |
| 10 Gbit/s | 2 | 2000 |

#### Estats i temporitzadors (802.1D)

| Estat | Reenvia trames | Aprèn MAC | Durada |
| --- | --- | --- | --- |
| Bloqueig | No | No | Fins a 20 s (*max age*) |
| Escolta | No | No | 15 s (*forward delay*) |
| Aprenentatge | No | Sí | 15 s (*forward delay*) |
| Reenviament | Sí | Sí | — |
| Desactivat | No | No | Port apagat |

Amb l'STP clàssic, un port pot trigar fins a **50 segons** a reenviar després d'un canvi. Les BPDU s'envien cada **2 s** (*hello time*).

#### Variants

| Protocol | Estàndard | Característiques |
| --- | --- | --- |
| STP | 802.1D | Un sol arbre per a totes les VLAN; convergència lenta |
| PVST+ | Cisco | Un arbre per VLAN (permet repartir la càrrega) |
| **RSTP** | 802.1w (avui dins de 802.1D-2004) | Convergència ràpida (segons o menys), rols *alternate* i *backup*, ports *edge* |
| **Rapid PVST+** | Cisco | RSTP per VLAN; el mode recomanat en entorns Cisco |
| **MSTP** | 802.1s (avui dins de 802.1Q) | Agrupa VLAN en instàncies; és l'estàndard multifabricant |

#### Configuració i verificació

```text
S1(config)# spanning-tree mode rapid-pvst
S1(config)# spanning-tree vlan 1,10,20 priority 4096       ! o: spanning-tree vlan 1,10,20 root primary
S2(config)# spanning-tree vlan 1,10,20 priority 8192       ! o: root secondary
S1(config)# interface range fastethernet0/1 - 20
S1(config-if-range)#  spanning-tree portfast              ! ports d'equips finals: reenvien de seguida
S1# show spanning-tree
S1# show spanning-tree vlan 10
S1# show spanning-tree summary
```

El pont arrel s'ha de triar a propòsit: normalment el commutador de **distribució o nucli**, al centre de la topologia. `root primary` posa la prioritat a 24576 o a un valor per sota de l'arrel actual. *PortFast* només s'ha d'activar en ports d'equips finals; les proteccions com *BPDU Guard* o *Root Guard* es treballen al mòdul de seguretat en xarxes.

!!! example "Elecció del pont arrel"
    Tres commutadors en triangle, tots els enllaços a 1 Gbit/s (cost 4). SW-A: prioritat 32769, MAC 0000.0c11.1111. SW-B: 32769, 0000.0c22.2222. SW-C: 24577, 0000.0c33.3333.

    - Arrel: **SW-C**, perquè té la prioritat més baixa (la MAC no hi compta).
    - Ports arrel: a SW-A i SW-B, el port connectat directament a SW-C (cost 4 davant de 8).
    - Enllaç SW-A–SW-B: tots dos tenen cost 4 fins a l'arrel; el port designat és el del commutador amb el BID més baix, SW-A (mateixa prioritat, MAC més baixa). El port de **SW-B** cap a SW-A queda **bloquejat**.

## Aprofundiment

### La taula MAC, trama a trama

Commutador acabat d'engegar, amb A al port 1, B al 2 i C al 3. A fa ping a B:

| Trama | Origen → destí | Què aprèn | Què fa |
| --- | --- | --- | --- |
| Petició ARP | A → difusió | A és al port 1 | **Inunda**: 2 i 3 |
| Resposta ARP | B → A | B és al port 2 | Reenvia només a l'1 |
| ICMP *echo* | A → B | Res de nou | Reenvia només al 2 |
| Resposta ICMP | B → A | Res de nou | Reenvia només a l'1 |

C només ha vist la petició ARP. El commutador **aprèn de l'origen i decideix amb la destinació**: no cal cap configuració.

Conseqüències pràctiques:

- Per localitzar un equip es busca la seva MAC: `show mac address-table address 001a.2b3c.4d5e`. Si surt a un port **troncal**, l'equip és en un altre commutador i s'hi repeteix la cerca.
- Un analitzador connectat a un port qualsevol no veu el trànsit dels altres. Cal un port **mirall** (SPAN):

```text
S1(config)# monitor session 1 source interface fastethernet0/5 both
S1(config)# monitor session 1 destination interface fastethernet0/24
```

### Agregació d'enllaços (EtherChannel)

Dos cables entre els mateixos commutadors: STP en bloquejaria un. Amb **EtherChannel** es tracten com un de sol, sumen capacitat i, si en falla un, el trànsit continua per l'altre.

```text
S1(config)# interface range gigabitethernet0/1 - 2
S1(config-if-range)#  channel-group 1 mode active        ! LACP, l'estàndard (802.1AX)
S1(config-if-range)# interface port-channel 1
S1(config-if)#  switchport mode trunk
S1# show etherchannel summary
Group  Port-channel  Protocol    Ports
1      Po1(SU)       LACP        Gi0/1(P)  Gi0/2(P)
```

`SU` vol dir capa 2 i en ús; `P`, que el port és dins del grup. Els dos extrems han de tenir la mateixa velocitat, el mateix mode i les mateixes VLAN.

| Extrem A | Extrem B | Es forma? |
| --- | --- | --- |
| `active` | `active` o `passive` | Sí, LACP |
| `passive` | `passive` | No: cap dels dos comença |
| `on` | `on` | Sí, sense negociació; una errada de cablatge pot fer un bucle |
| `on` | `active` | No |

**Una sola transferència no va més ràpida**: cada conversa s'assigna a un enllaç segons les adreces. Dos enllaços d'1 Gbit/s donen 2 Gbit/s en total per a molts clients, no 2 Gbit/s per a un.

### RSTP: per què convergeix de pressa

L'STP clàssic espera que caduquin uns temporitzadors; RSTP **negocia**:

1. Un port designat proposa a l'altre extrem passar a reenviar.
2. El veí bloqueja momentàniament els altres ports no extrems, per assegurar que no hi ha cap bucle, i ho accepta.
3. L'enllaç passa a reenviar immediatament i el veí repeteix la negociació cap avall.

A més, un port **alternatiu** és un camí de reserva ja calculat: si cau el port arrel, el substitueix a l'instant. Cal que els enllaços entre commutadors siguin *full duplex* (punt a punt) i que els ports d'usuari estiguin marcats com a extrems amb `portfast`.

### Quant triga un bucle a tombar la xarxa

Una sola difusió en un bucle d'1 Gbit/s dona voltes sense parar. Amb trames mínimes, l'enllaç se satura a **1,488 milions de trames per segon**. Cada equip de la xarxa rep aquestes difusions i les ha de processar: per això es bloquegen també els ordinadors i no es pot ni entrar al commutador.

Senyals: tots els LED parpellegen alhora i fixos, CPU del commutador molt alta i missatges de MAC que salta de port:

```text
%SW_MATM-4-MACFLAP_NOTIF: Host 001a.2b3c.4d5e in vlan 10 is flapping between port Fa0/3 and port Fa0/7
```

Actuació: desconnectar un dels dos ports del missatge, i **després** buscar la causa (sovint, un cable amb els dos extrems a la roseta o un commutador petit que algú ha portat).

### Llegir la fitxa d'un commutador

Un model de 24 ports d'1 Gbit/s i 4 de 10 Gbit/s:

- **Capacitat de commutació** necessària perquè no es bloquegi: (24 × 1 + 4 × 10) × 2 = **128 Gbit/s** (×2 per *full duplex*).
- **Taxa de reenviament**: 64 Gbit/s × 1,488 Mpps per cada Gbit/s = **95,2 Mpps**.

Si la fitxa dona valors més baixos, el commutador no pot treballar amb tots els ports a màxima velocitat. També es mira la mida de la taula MAC, el pressupost **PoE** total (no només per port) i els anys d'actualitzacions.

## Exercicis resolts

??? example "1. Quin port es bloqueja?"
    Quatre commutadors en quadrat: A–B, B–C, C–D i D–A, tots a 1 Gbit/s (cost 4). Prioritats: A 4096, la resta 32768. MAC: B acabada en 0b, C en 0c i D en 0d.

    Arrel: **A**. B i D hi arriben directament (cost 4). C hi arriba per B o per D amb cost 8: **empat**, que es desfà pel BID més baix del veí: guanya **B**. El port de C cap a B és el port arrel. A l'enllaç C–D, el designat és D (cost 4 davant de 8), i el port de **C cap a D queda bloquejat**.

??? example "2. Un port en err-disabled"
    `show interfaces status err-disabled` mostra Fa0/8 per `psecure-violation`. Què fas?

    Primer, esbrinar què s'hi ha connectat: `show port-security interface fa0/8` dona la darrera MAC. Si és un equip autoritzat que ha canviat, s'actualitza la MAC permesa. Després, `shutdown` i `no shutdown`. Reactivar el port sense mirar la causa és ignorar un avís de seguretat.

??? example "3. Dominis"
    Un encaminador amb dues interfícies: a una hi ha un commutador amb 10 PC i un concentrador (*hub*) amb 4 PC; a l'altra, un commutador amb 6 PC. Quants dominis hi ha?

    **Difusió**: 2, un per interfície de l'encaminador. **Col·lisió**: al primer commutador, 10 PC + 1 cap al concentrador + 1 cap a l'encaminador = 12; al segon, 6 + 1 = 7. Total, **19**. Els quatre PC del concentrador comparteixen un sol domini.

## Per repassar

??? question "1. Què fa un commutador amb una trama la MAC de destinació de la qual no és a la taula?"
    L'inunda per tots els ports de la mateixa VLAN excepte el d'entrada. Quan el destinatari respongui, n'aprendrà la MAC.

??? question "2. Per què un commutador de capa 2 necessita ip default-gateway?"
    Perquè la seva adreça de gestió pugui respondre a equips d'altres xarxes. No serveix per encaminar el trànsit dels usuaris.

??? question "3. Quina diferència hi ha entre els modes restrict i shutdown de la seguretat del port?"
    Tots dos descarten el trànsit no permès i avisen, però shutdown a més posa el port en err-disabled i el deixa sense servei fins que s'actua.

??? question "4. Un port mostra molts late collisions i CRC. Què revisaries primer?"
    El dúplex dels dos extrems (desajust, normalment per una configuració manual en un costat i automàtica a l'altre) i, després, el cable.

??? question "5. Amb STP per defecte, per què el pont arrel sol ser el commutador més antic?"
    Perquè amb la mateixa prioritat guanya la MAC més baixa, i els equips antics solen tenir adreces MAC més baixes. Per això s'ha de fixar la prioritat a mà.

??? question "6. Quins dos fitxers s'han d'esborrar per deixar un Catalyst com de fàbrica?"
    La startup-config (`erase startup-config`) i la base de VLAN (`delete flash:vlan.dat`), i després reiniciar.

??? question "7. Per què Telnet no és acceptable per gestionar equips?"
    Perquè envia l'usuari, la contrasenya i tota la sessió en text clar: qualsevol que capturi el trànsit els pot llegir. S'ha de fer servir SSH.
