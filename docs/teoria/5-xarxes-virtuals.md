# 5. Configuració de xarxes virtuals

!!! abstract "Resultat d'aprenentatge"
    **RA5.** Configura xarxes locals virtuals identificant-ne el camp d'aplicació.

    Criteris d'avaluació: 5.1 avantatges de les VLAN · 5.2 implementació de VLAN · 5.3 diagnòstic d'incidències · 5.4 enllaços troncals · 5.5 encaminament entre VLAN · 5.6 avantatges de l'administració centralitzada de VLAN · 5.7 configuració dels protocols d'administració centralitzada.

    A la pràctica: [Guia del laboratori · RA5](../ra5-vlan.md).

## 5.1 El disseny de xarxes locals en tres capes (nucli, distribució i accés)

Les xarxes d'empresa es dissenyen de manera **jeràrquica**, en capes amb funcions diferents. És el model de referència per a xarxes de campus:

| Capa | Funció | Característiques dels equips |
| --- | --- | --- |
| **Accés** | Connecta els dispositius finals (PC, telèfons, impressores, punts d'accés) | Molts ports, PoE, seguretat del port, VLAN d'accés, control d'accés a la xarxa (802.1X) |
| **Distribució** | Agrega els commutadors d'accés; és la frontera entre la capa 2 i la 3: encaminament entre VLAN, polítiques (ACL, QoS), redundància de passarel·la | Commutadors de capa 3, enllaços de pujada ràpids, redundància |
| **Nucli** (*core*) | Columna vertebral d'alta velocitat entre els blocs de distribució, el centre de dades i la sortida a Internet | Màxim rendiment i disponibilitat; poques funcions que alenteixin el trànsit |

Avantatges del disseny jeràrquic:

- **Escalabilitat**: es poden afegir blocs d'accés i distribució sense tocar el nucli.
- **Redundància**: enllaços i equips duplicats a distribució i nucli.
- **Rendiment**: cada capa fa poques coses i les fa bé.
- **Seguretat**: les polítiques s'apliquen a l'accés i a la distribució.
- **Facilitat de gestió i manteniment**: cada bloc és igual que els altres; els problemes queden acotats.

### Redundància a la capa de distribució

Si la passarel·la de cada VLAN és un sol commutador de distribució, la seva avaria deixa sense sortida tots els equips de la VLAN. Per evitar-ho, es posen dos commutadors de distribució i un **protocol de redundància de primer salt** (FHRP):

- Els dos equips comparteixen una **adreça IP virtual** (i una MAC virtual), que és la que es configura com a passarel·la als clients.
- Un dels dos és l'**actiu** i respon a aquesta adreça; l'altre és en **espera** i, si deixa de rebre els missatges de l'actiu, n'agafa el paper en pocs segons, sense que els clients hagin de canviar res.
- Protocols: **HSRP** (Cisco), **VRRP** (estàndard, RFC 9568, que el 2024 va substituir la 5798) i **GLBP** (Cisco, que a més reparteix la càrrega).

```text
DS1(config)# interface vlan 10
DS1(config-if)#  ip address 192.168.10.2 255.255.255.0
DS1(config-if)#  standby 10 ip 192.168.10.1          ! adreça virtual = passarel·la dels clients
DS1(config-if)#  standby 10 priority 110
DS1(config-if)#  standby 10 preempt
DS2(config)# interface vlan 10
DS2(config-if)#  ip address 192.168.10.3 255.255.255.0
DS2(config-if)#  standby 10 ip 192.168.10.1
```

Els enllaços entre l'accés i la distribució també es dupliquen: STP en bloqueja un ([bloc 3](3-commutadors.md#el-protocol-darbre-dexpansio-stp-criteris-39-i-310)), o s'agrupen en un **EtherChannel** perquè funcionin tots dos alhora.

En xarxes petites o mitjanes, distribució i nucli es fusionen en una sola capa (**nucli col·lapsat**). Als centres de dades actuals se sol fer servir una altra topologia, **fulla-espina** (*spine-leaf*), on cada commutador de fulla es connecta a tots els d'espina i qualsevol camí té el mateix nombre de salts.

## 5.2 Implantació i configuració de xarxes virtuals

### Què és una VLAN

Una **VLAN** (*Virtual LAN*) és un domini de difusió lògic creat dins d'un o diversos commutadors. Els equips d'una VLAN es comporten com si estiguessin en un commutador apart, independentment del lloc on són connectats físicament. Cada VLAN es correspon normalment amb **una subxarxa IP**, i el trànsit entre VLAN ha de passar per un dispositiu de capa 3.

### Avantatges (criteri 5.1)

| Avantatge | Explicació |
| --- | --- |
| **Dominis de difusió més petits** | Menys trànsit de difusió a cada equip i millor rendiment |
| **Seguretat** | Els grups queden aïllats a la capa 2; el trànsit entre ells passa per un punt on es pot filtrar |
| **Flexibilitat** | Els usuaris s'agrupen per funció, no per ubicació; un canvi de departament és un canvi de configuració, no de cablatge |
| **Estalvi** | No cal un commutador per grup |
| **Gestió i qualitat de servei** | Es poden aplicar polítiques per VLAN (per exemple, prioritzar la de veu) |

### Tipus de VLAN

| VLAN | Per a què |
| --- | --- |
| **De dades** (d'usuari) | El trànsit dels usuaris |
| **Per defecte** | La VLAN 1: tots els ports hi són inicialment i no es pot esborrar. Per seguretat, no s'hauria de fer servir per a res |
| **Nativa** | La VLAN del trànsit sense etiqueta en un enllaç troncal ([5.3](#53-definicio-denllacos-troncals-als-commutadors-i-encaminadors-el-protocol-ieee8021q)) |
| **De gestió** | La de les adreces de gestió dels equips de xarxa (SVI, SSH, SNMP) |
| **De veu** | Per als telèfons IP, amb prioritat de QoS |
| **De convidats, IoT, càmeres…** | Grups amb menys confiança |

### Rangs

- **Rang normal**: 1–1005. Les 1002–1005 estan reservades per a tecnologies antigues (Token Ring, FDDI). Es guarden a `vlan.dat`.
- **Rang ampliat**: 1006–4094. Es guarden a la *running-config*. A VTP versions 1 i 2 només es poden fer servir en mode transparent.

El camp de VLAN de l'etiqueta 802.1Q té 12 bits: hi caben 4096 valors, dels quals 0 i 4095 estan reservats.

### Com es planifiquen

Abans de configurar res, es fa un **pla de VLAN** que relacioni cada VLAN amb el seu ús, la seva subxarxa i la seva passarel·la, i que es mantingui igual a tots els commutadors:

| VLAN | Nom | Subxarxa | Passarel·la | Qui hi va |
| --- | --- | --- | --- | --- |
| 10 | USUARIS | 192.168.10.0/24 | .1 | PC dels treballadors |
| 20 | SERVIDORS | 192.168.20.0/24 | .1 | Servidors interns (DNS, DHCP, fitxers) |
| 30 | VEU | 192.168.30.0/24 | .1 | Telèfons IP |
| 40 | CONVIDATS | 192.168.40.0/24 | .1 | Wi-Fi de visitants, només sortida a Internet |
| 99 | GESTIO | 192.168.99.0/24 | .1 | Adreces de gestió dels equips de xarxa |
| 999 | NATIVA-SENSE-US | — | — | Cap: només com a nativa dels troncals |
| 666 | APARCAMENT | — | — | Ports sense ús, apagats |

Criteris habituals: un número de VLAN fàcil de relacionar amb la subxarxa (VLAN 10 → 192.168.10.0/24), noms descriptius, VLAN per a la gestió separada dels usuaris, una VLAN nativa i una d'aparcament sense cap equip, i les polítiques entre VLAN (qui pot parlar amb qui) decidides al mateix temps, perquè s'aplicaran al dispositiu de capa 3.

Les VLAN també es poden assignar de manera **dinàmica**: el commutador decideix la VLAN de cada port segons qui s'hi connecta, a partir de l'autenticació 802.1X contra un servidor RADIUS. Es treballa al mòdul de seguretat en xarxes.

### Configuració

```text
! Crear les VLAN i posar-los nom
S1(config)# vlan 10
S1(config-vlan)#  name USUARIS
S1(config-vlan)# vlan 20
S1(config-vlan)#  name SERVIDORS
S1(config-vlan)# vlan 30
S1(config-vlan)#  name VEU
S1(config-vlan)# vlan 99
S1(config-vlan)#  name GESTIO
S1(config-vlan)# vlan 999
S1(config-vlan)#  name NATIVA-SENSE-US
S1(config-vlan)# exit
! Assignar ports d'accés
S1(config)# interface range fastethernet0/1 - 12
S1(config-if-range)#  switchport mode access
S1(config-if-range)#  switchport access vlan 10
S1(config-if-range)#  switchport voice vlan 30        ! telèfon IP + PC al mateix port
S1(config)# interface range fastethernet0/13 - 16
S1(config-if-range)#  switchport mode access
S1(config-if-range)#  switchport access vlan 20
! Interfície de gestió a la VLAN 99
S1(config)# interface vlan 99
S1(config-if)#  ip address 192.168.99.2 255.255.255.0
S1(config)# ip default-gateway 192.168.99.1
! Verificar
S1# show vlan brief
S1# show interfaces fastethernet0/1 switchport
```

Per esborrar una VLAN: `no vlan 20`. Els ports que hi pertanyien queden **inactius** fins que s'assignen a una altra VLAN. `switchport access vlan` crea la VLAN si no existeix.

### Diagnòstic d'incidències en VLAN (criteri 5.3)

| Símptoma | Causa probable | Comprovació |
| --- | --- | --- |
| Un equip no es comunica amb els de la seva VLAN | Port a la VLAN equivocada; port en mode troncal o *err-disabled* | `show vlan brief`, `show interfaces … switchport` |
| Els ports d'una VLAN estan *inactive* | La VLAN no existeix en aquell commutador (s'ha esborrat o no s'ha creat) | `show vlan brief`, `show interfaces status` |
| Una VLAN no arriba a l'altre commutador, les altres sí | La VLAN no hi existeix o no és a la llista de permeses del troncal | `show interfaces trunk` |
| Missatges de *native VLAN mismatch*, trànsit barrejat entre VLAN | VLAN nativa diferent als dos extrems del troncal | `show interfaces trunk`, `show logging`, CDP |
| L'enllaç entre commutadors no fa de troncal | Un extrem en mode `access`, o tots dos en `dynamic auto` | `show interfaces trunk`, `show dtp interface` |
| Els equips es veuen dins de la VLAN però no surten | Passarel·la incorrecta, subinterfície o SVI mal configurada, falta `ip routing` | `show ip interface brief`, `show ip route` |
| Adreces 169.254.x.x | No arriba la resposta DHCP: falta l'agent de retransmissió a la SVI o subinterfície, o la VLAN no arriba al servidor | `show running-config interface vlan X` |

Mètode: comprovar primer la **capa 1** (enllaç), després l'**assignació de VLAN** dels ports, després els **troncals** (mode, nativa, permeses), i finalment l'**adreçament i l'encaminament entre VLAN**.

!!! warning "Seguretat"
    Configuracions per defecte com DTP actiu o la VLAN nativa igual a la d'usuaris permeten atacs de **salt de VLAN** (*VLAN hopping*). Per això: troncals configurats explícitament amb `switchport nonegotiate`, ports d'accés en mode `access`, VLAN nativa sense ús i ports sense ús apagats i en una VLAN aïllada. Les altres defenses es treballen al mòdul de seguretat en xarxes.

## 5.3 Definició d'enllaços troncals als commutadors i encaminadors. El protocol IEEE802.1Q

### Enllaços troncals

Un **enllaç troncal** (*trunk*) porta el trànsit de **diverses VLAN** per un sol enllaç físic, entre commutadors o entre un commutador i un encaminador (o un servidor de virtualització). Perquè l'altre extrem sàpiga a quina VLAN pertany cada trama, s'hi afegeix una **etiqueta**.

### L'etiqueta 802.1Q

L'estàndard **IEEE 802.1Q** insereix **4 bytes** entre l'adreça MAC d'origen i el camp EtherType:

| Camp | Bits | Funció |
| --- | --- | --- |
| **TPID** | 16 | Valor 0x8100: indica que la trama està etiquetada |
| **PCP** (prioritat, 802.1p) | 3 | Prioritat de qualitat de servei (0–7) |
| **DEI** | 1 | Indica si la trama es pot descartar en cas de congestió |
| **VID** | 12 | Identificador de VLAN (1–4094) |

Com que la trama canvia, el commutador ha de recalcular l'FCS. La mida màxima passa de 1518 a **1522 bytes**.

- La **VLAN nativa** viatja **sense etiqueta**. Ha de ser la mateixa als dos extrems del troncal; si no, les trames d'una VLAN acaben en una altra.
- **ISL** era l'antic protocol propietari de Cisco que encapsulava tota la trama; avui està obsolet.
- **QinQ** (802.1ad) apila dues etiquetes: els operadors el fan servir per transportar les VLAN dels clients dins de les seves.

### DTP i modes dels ports

Cisco fa servir **DTP** (*Dynamic Trunking Protocol*) per negociar automàticament si un enllaç és troncal:

| Mode | Comportament |
| --- | --- |
| `access` | Mai troncal |
| `trunk` | Sempre troncal (i envia DTP) |
| `dynamic desirable` | Intenta fer-se troncal activament |
| `dynamic auto` | Es fa troncal si l'altre ho demana |
| `nonegotiate` (amb `trunk`) | Troncal sense enviar DTP |

Dos ports en `dynamic auto` no fan troncal. La recomanació és **no dependre de DTP**: configurar els troncals com a `trunk` amb `nonegotiate`, i la resta com a `access`.

### Configuració del troncal

```text
S1(config)# interface gigabitethernet0/1
S1(config-if)#  switchport mode trunk
S1(config-if)#  switchport trunk native vlan 999
S1(config-if)#  switchport trunk allowed vlan 10,20,30,99
S1(config-if)#  switchport nonegotiate
S1# show interfaces trunk
Port        Mode         Encapsulation  Status        Native vlan
Gi0/1       on           802.1q         trunking      999
Port        Vlans allowed on trunk
Gi0/1       10,20,30,99
Port        Vlans allowed and active in management domain
Gi0/1       10,20,30,99
Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20,30,99
```

Per afegir o treure VLAN de la llista sense reescriure-la: `switchport trunk allowed vlan add 40` i `… remove 40`. En alguns models més antics cal indicar l'encapsulament abans: `switchport trunk encapsulation dot1q`.

### Encaminament entre VLAN (criteri 5.5)

Cada VLAN és una subxarxa i els equips de VLAN diferents necessiten un dispositiu de capa 3 per comunicar-se. Hi ha tres maneres de fer-ho:

| Mètode | Com | Avantatges | Inconvenients |
| --- | --- | --- | --- |
| **Una interfície física per VLAN** | Cada VLAN arriba a una interfície diferent de l'encaminador | Senzill | No escala: cal un port i un cable per VLAN |
| **Router-on-a-stick** | Un sol enllaç troncal amb una **subinterfície** per VLAN | Barat: un sol port | Tot el trànsit entre VLAN comparteix l'enllaç; l'encaminador fa de coll d'ampolla |
| **Commutador de capa 3** | Una **SVI** per VLAN al commutador, que encamina per maquinari | Rendiment molt alt, poca latència; és el mètode habitual a les empreses | Cal un commutador amb funcions de capa 3 |

**Router-on-a-stick**:

<figure markdown="span">
  [![Esquema de dos commutadors units per un troncal i un encaminador amb una subinterfície per a cada VLAN](../assets/images/vlan-troncals.svg){ width="800" loading=lazy }](../assets/images/vlan-troncals.svg)
  <figcaption>Mateixa VLAN: pel troncal. VLAN diferents: sempre per l'encaminador.</figcaption>
</figure>

```text
R1(config)# interface gigabitethernet0/0
R1(config-if)#  no shutdown
R1(config-if)# interface gigabitethernet0/0.10
R1(config-subif)#  description VLAN 10 USUARIS
R1(config-subif)#  encapsulation dot1Q 10
R1(config-subif)#  ip address 192.168.10.1 255.255.255.0
R1(config-subif)#  ip helper-address 192.168.20.11
R1(config-subif)# interface gigabitethernet0/0.20
R1(config-subif)#  encapsulation dot1Q 20
R1(config-subif)#  ip address 192.168.20.1 255.255.255.0
R1(config-subif)# interface gigabitethernet0/0.99
R1(config-subif)#  encapsulation dot1Q 99
R1(config-subif)#  ip address 192.168.99.1 255.255.255.0
R1(config-subif)# interface gigabitethernet0/0.999
R1(config-subif)#  encapsulation dot1Q 999 native
```

El port del commutador connectat a G0/0 ha de ser **troncal**, amb la mateixa VLAN nativa.

**Commutador de capa 3 amb SVI**:

```text
DS1(config)# ip routing                              ! imprescindible: sense, no encamina
DS1(config)# interface vlan 10
DS1(config-if)#  ip address 192.168.10.1 255.255.255.0
DS1(config-if)#  ip helper-address 192.168.20.11
DS1(config-if)#  no shutdown
DS1(config)# interface vlan 20
DS1(config-if)#  ip address 192.168.20.1 255.255.255.0
DS1(config-if)#  no shutdown
! Port encaminat cap a l'encaminador de sortida
DS1(config)# interface gigabitethernet1/0/48
DS1(config-if)#  no switchport
DS1(config-if)#  ip address 10.0.0.2 255.255.255.252
DS1(config)# ip route 0.0.0.0 0.0.0.0 10.0.0.1
```

Una SVI només està *up/up* si la VLAN existeix i té almenys un port actiu (d'accés o troncal amb la VLAN permesa).

## Complements per als criteris d'avaluació

### Administració centralitzada de VLAN: VTP (criteris 5.6 i 5.7)

En una xarxa amb molts commutadors, crear les mateixes VLAN a tots és feixuc i propens a errors. **VTP** (*VLAN Trunking Protocol*, de Cisco) propaga la base de dades de VLAN pels enllaços troncals dins d'un **domini VTP**.

Avantatges:

- **Coherència**: totes les VLAN tenen el mateix número i nom a tots els commutadors.
- **Menys feina**: es creen una vegada al servidor.
- **Poda** (*VTP pruning*): no s'envia per un troncal el trànsit inundat de les VLAN que no tenen ports actius a l'altre costat.

Modes:

| Mode | Crear i modificar VLAN | Aplicar els anuncis | Reenviar els anuncis |
| --- | --- | --- | --- |
| **Servidor** (per defecte) | Sí | Sí | Sí |
| **Client** | No | Sí | Sí |
| **Transparent** | Sí, només locals | No | Sí (a v2 i v3) |
| **Off** (v3) | Sí, només locals | No | No |

Funcionament: cada canvi incrementa el **número de revisió** de la configuració. Un commutador del mateix domini (i amb la mateixa contrasenya) que rep un anunci amb un número de revisió més alt **substitueix** la seva base de VLAN per la rebuda.

!!! danger "El risc de VTP v1 i v2"
    Si es connecta a la xarxa un commutador usat, amb el mateix nom de domini i un número de revisió més alt, pot sobreescriure la base de VLAN de tots els commutadors, fins i tot si les seves VLAN són poques o cap. Els ports de les VLAN desaparegudes queden inactius i la xarxa s'atura. Abans de connectar un commutador cal posar-lo en mode transparent o canviar-ne el nom de domini (cosa que reinicia el número de revisió a 0).

Versions:

| Versió | Novetats |
| --- | --- |
| VTP v1 | Original; només rang normal |
| VTP v2 | Suport de Token Ring, el mode transparent reenvia anuncis de qualsevol versió |
| **VTP v3** | Un únic **servidor primari** pot modificar la base de dades (s'ha de promoure explícitament), cosa que evita que un commutador nou la sobreescrigui per accident; suport de VLAN del rang ampliat i de VLAN privades; contrasenya oculta; propagació de les instàncies MSTP |

Configuració:

```text
S1(config)# vtp domain EXEMPLE
S1(config)# vtp version 3
S1(config)# vtp mode server
S1(config)# vtp password <contrasenya> hidden
S1# vtp primary vlan                                   ! (des del mode privilegiat, a v3)
S2(config)# vtp domain EXEMPLE
S2(config)# vtp version 3
S2(config)# vtp mode client
S2(config)# vtp password <contrasenya> hidden
S1# show vtp status
S1# show vtp password
```

Els anuncis VTP només viatgen per **enllaços troncals**, i el domini i la contrasenya han de coincidir.

Alternatives a VTP:

- **Mode transparent a tots els commutadors** i creació de les VLAN amb plantilles o eines d'**automatització** (scripts, Ansible, controladors de xarxa). Moltes organitzacions ho prefereixen perquè elimina el risc de propagació accidental i deixa traça dels canvis.
- **MVRP** (*Multiple VLAN Registration Protocol*, IEEE 802.1ak, dins de 802.1Q): l'estàndard obert per propagar VLAN entre fabricants (substitut de l'antic GVRP).

## Aprofundiment

### Una trama que canvia de VLAN, pas a pas

PC-A (VLAN 10, `192.168.10.20`) envia un paquet a PC-B (VLAN 20, `192.168.20.30`). Tots dos són al mateix commutador S1, amb un *router-on-a-stick* R1:

| Tram | Etiqueta 802.1Q | MAC origen → destí | IP origen → destí |
| --- | --- | --- | --- |
| PC-A → S1 (port d'accés) | Cap | A → R1 | .10.20 → .20.30 |
| S1 → R1 (troncal) | **10** | A → R1 | .10.20 → .20.30 |
| R1 → S1 (troncal) | **20** | R1 → B | .10.20 → .20.30 |
| S1 → PC-B (port d'accés) | Cap | R1 → B | .10.20 → .20.30 |

- L'etiqueta només existeix al **troncal**: els PC no la veuen.
- El paquet passa **dues vegades** pel mateix cable. Per això l'enllaç d'1 Gbit/s d'un *router-on-a-stick* s'omple amb 1 Gbit/s de trànsit entre VLAN en cada sentit, sumant totes les VLAN.
- Si PC-A i PC-B fossin a la mateixa VLAN, R1 no hi intervindria.

### Planificar VLAN: un cas complet

Un institut amb 90 equips d'aula, 25 d'administració, 12 servidors, 40 telèfons, fins a 400 mòbils i 15 equips de xarxa:

| VLAN | Nom | Equips | Subxarxa | Adreces | Notes |
| --- | --- | --- | --- | --- | --- |
| 10 | AULES | 90 | 10.60.10.0/24 | 254 | DHCP |
| 20 | ADMIN | 25 | 10.60.20.0/24 | 254 | Accés a gestió acadèmica |
| 30 | SERVIDORS | 12 | 10.60.30.0/24 | 254 | IP fixes |
| 40 | VEU | 40 | 10.60.40.0/24 | 254 | QoS, PoE |
| 50 | WIFI | 400 | 10.60.48.0/22 | 1 022 | Préstecs curts |
| 99 | GESTIO | 15 | 10.60.99.0/24 | 254 | Només des d'ADMIN de sistemes |
| 999 | NATIVA | 0 | — | — | Sense ús |

Criteris: el **número de VLAN coincideix amb el tercer octet** quan es pot, es deixa espai per créixer i les xarxes d'usuari no superen uns quants centenars d'equips. El Wi-Fi necessita un /22 i **ha de començar en un múltiple de 4**: 48, no 50.

La matriu de comunicació és tan important com la taula:

| De / a | AULES | ADMIN | SERVIDORS | GESTIO | Internet |
| --- | --- | --- | --- | --- | --- |
| **AULES** | Sí | No | Només web i DNS | No | Sí |
| **ADMIN** | No | Sí | Sí | No | Sí |
| **WIFI** | No | No | Només DNS | No | Sí |

Separar en VLAN i després encaminar-ho tot sense filtres **no aporta seguretat**: les ACL o el tallafoc són la segona meitat de la feina.

### La VLAN nativa que no coincideix

S1 té la nativa 999 i S2, la 1. El trànsit sense etiqueta que surt d'S1 com a VLAN 999 entra a S2 com a **VLAN 1**: dues VLAN queden unides sense que ningú ho hagi demanat.

```text
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (999), with S2 GigabitEthernet0/1 (1).
```

A més, STP pot bloquejar el port per incoherència. Es corregeix posant la mateixa nativa als dos extrems o etiquetant-la també (`vlan dot1q tag native`).

### Llegir `show interfaces trunk`

```text
Port        Mode         Encapsulation  Status        Native vlan
Gi0/1       on           802.1q         trunking      999

Port        Vlans allowed on trunk
Gi0/1       10,20,99

Port        Vlans allowed and active in management domain
Gi0/1       10,99

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,99
```

Són tres filtres successius, i es busca **on desapareix la VLAN**. Aquí la 20 està permesa però no activa: **no s'ha creat** en aquest commutador (`vlan 20`). Si faltés a la primera llista, caldria `switchport trunk allowed vlan add 20`; si només faltés a la tercera, la bloqueja STP.

!!! warning "La paraula `add`"
    `switchport trunk allowed vlan 30` **substitueix** la llista: les VLAN anteriors deixen de passar i es talla el servei. Per afegir-ne una: `switchport trunk allowed vlan add 30`.

### HSRP: què passa quan cau l'actiu

Amb els temporitzadors per defecte (Hello cada 3 s, espera de 10 s), els clients perden la passarel·la **uns 10 segons**. El que estava en espera agafa l'adreça **i la MAC virtual**, i envia un ARP gratuït perquè els commutadors actualitzin la taula. Els clients no canvien res perquè la seva memòria ARP continua sent bona.

Convé que l'actiu d'HSRP i el **pont arrel de STP siguin el mateix** commutador per a cada VLAN. Si no, el trànsit fa una marrada per l'enllaç entre els dos equips de distribució.

## Exercicis resolts

??? example "1. No hi ha comunicació dins de la VLAN"
    PC1 (S1) i PC2 (S2) són a la VLAN 30 amb adreces correctes i no es fan ping. Els de la VLAN 10 sí. Per on comences?

    El troncal funciona, perquè la VLAN 10 passa. Es mira `show interfaces trunk` als dos commutadors: la 30 pot no estar **permesa** o no estar **creada**. Després, `show vlan brief` per confirmar els ports d'accés. El cable i l'encaminador queden descartats: el primer pel ping de la VLAN 10 i el segon perquè dins d'una VLAN no hi intervé.

??? example "2. La SVI que no s'aixeca"
    `show ip interface brief` mostra `Vlan20 192.168.20.1 up/down`. Per què?

    La VLAN no existeix, o no té cap port actiu. Es crea amb `vlan 20`, i s'hi assigna un port connectat o es permet en un troncal actiu. `no shutdown` no ho arregla: això seria `administratively down`.

??? example "3. Quants dominis de difusió?"
    Tres commutadors units per troncals, amb les VLAN 10, 20 i 30 a tots tres i un router-on-a-stick. Quants dominis de difusió hi ha i a quants commutadors arriba una difusió de la VLAN 20?

    **Tres** amb equips (més el de la nativa, si s'hi connectés algú). Una difusió de la VLAN 20 arriba **als tres** commutadors, encara que en algun no hi hagi cap equip d'aquesta VLAN: per evitar-ho es limita la llista de VLAN permeses a cada troncal.

## Per repassar

??? question "1. Quants dominis de difusió hi ha en un commutador amb 4 VLAN amb ports actius?"
    Quatre: cada VLAN és un domini de difusió.

??? question "2. Per què no s'ha de fer servir la VLAN 1 per a usuaris ni com a nativa?"
    Perquè és la VLAN per defecte de tots els ports i de molts protocols de control: si hi ha usuaris, qualsevol port no configurat hi dona accés, i com a nativa facilita els atacs de salt de VLAN.

??? question "3. Quina informació porta l'etiqueta 802.1Q i quants bytes ocupa?"
    4 bytes: TPID (0x8100), prioritat (3 bits), DEI (1 bit) i identificador de VLAN (12 bits).

??? question "4. A router-on-a-stick, el PC de la VLAN 10 no arriba a la seva passarel·la. Què revises?"
    Que el port del commutador cap a l'encaminador sigui troncal i permeti la VLAN 10, que la subinterfície tingui `encapsulation dot1Q 10` i l'adreça correcta, que la interfície física estigui activada i que la VLAN nativa coincideixi.

??? question "5. Per què un commutador de capa 3 encamina més ràpid que un router-on-a-stick?"
    Perquè encamina per maquinari, a la velocitat dels ports, i no fa passar tot el trànsit entre VLAN per un sol enllaç i per la CPU d'un encaminador.

??? question "6. Què passa si connectes un commutador en mode servidor VTP amb un número de revisió més alt?"
    Amb VTP v1 o v2, si el domini i la contrasenya coincideixen, la seva base de VLAN substitueix la de tota la xarxa. A VTP v3 només el servidor primari pot fer canvis, i això no passa.

??? question "7. Quines tres capes té el disseny jeràrquic i on es fa l'encaminament entre VLAN?"
    Accés, distribució i nucli. L'encaminament entre VLAN es fa normalment a la capa de distribució.
