# RA3 · Administració de commutadors

> **RA3.** Administra commutadors establint opcions de configuració per a la seva integració a la xarxa.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [3. Configuració i administració de commutadors](teoria/3-commutadors.md).

!!! abstract "A3 · Commutadors gestionats i segurs (18 h, setmanes 9–13)"
    - Accés per consola i SSH, configuració bàsica i VLAN de gestió.
    - Taula MAC, seguretat de port, ports protegits, STP i EtherChannel.
    - Còpies per TFTP, actualització de l'IOS i recuperació per Xmodem als Catalyst XL.
    - **Lliurable (Pt3):** commutadors del bastidor gestionats per SSH i amb SNMPv3, a punt perquè C037 els endureixi.

## 1. Connectar-se per consola des de Linux

El cable de consola USB-sèrie apareix com a `/dev/ttyUSB0` (o `/dev/ttyACM0`). La velocitat per defecte dels equips Cisco és 9600 bauds. Afegir l'usuari al grup `dialout` evita haver d'usar `sudo`.

```bash
sudo dmesg | grep -i tty          # quin dispositiu s'ha creat
sudo usermod -aG dialout $USER     # una sola vegada; cal tornar a iniciar sessió
screen /dev/ttyUSB0 9600           # o: tio /dev/ttyUSB0 -b 9600
```

Per enviar un *break* (necessari per entrar a ROMMON): a PuTTY, clic dret a la finestra → *Special Command* → *Break*; a `screen`, `Ctrl-a b`. A Windows es poden fer servir PuTTY o Tera Term.

## 2. Modes de l'IOS i configuració bàsica del commutador

| Mode | Indicador | Com s'hi entra |
| --- | --- | --- |
| Usuari | `Switch>` | En connectar-se |
| Privilegiat | `Switch#` | `enable` |
| Configuració global | `Switch(config)#` | `configure terminal` |
| Interfície / línia | `Switch(config-if)#`, `Switch(config-line)#` | `interface …`, `line …` |

`?` mostra les ordres disponibles a cada mode i el tabulador completa les paraules. La configuració activa (`running-config`) és a la RAM; la que es carrega en arrencar (`startup-config`) és a la NVRAM en els encaminadors i al fitxer `flash:config.text` en els Catalyst.

```text
Switch(config)# hostname swgrup05
swgrup05(config)# vlan 99
swgrup05(config-vlan)# name GESTIO
swgrup05(config)# interface vlan 99                 ! IP de gestió: millor una VLAN dedicada que la VLAN 1
swgrup05(config-if)# ip address 192.168.5.2 255.255.255.0
swgrup05(config-if)# no shutdown
swgrup05(config)# ip default-gateway 192.168.5.1   ! sense passarel·la no es pot gestionar des d'una altra xarxa
swgrup05# show ip interface brief
swgrup05# copy running-config startup-config       ! o: write memory
swgrup05# show startup-config
swgrup05# show version                              ! model, versió de l'IOS, registre de configuració
swgrup05# show flash:                               ! fitxer .bin de l'IOS, config.text, vlan.dat
```

**Telnet o SSH.** Telnet envia l'usuari i la contrasenya en text clar: a Wireshark es llegeixen directament (*Follow TCP Stream*). Només es configura als Catalyst 2900/3500 XL antics, que no tenen imatge amb SSH, i per demostrar el problema. La resta, SSH (apartat 3).

Eines gràfiques de gestió: Cisco Network Assistant i Configuration Professional ja no tenen suport; els Catalyst actuals es gestionen per línia d'ordres o amb la WebUI de l'IOS XE. Els D-Link DGS-1100 es gestionen per web o amb D-Link Network Assistant.

## 3. Accés remot segur

Els apunts de 2021 configuraven l'accés web (`ip http server`) i el CCP Express als 1841. Avui l'accés de gestió es fa per SSH i el servidor HTTP es desactiva:

```text
Router(config)# hostname R1
R1(config)# ip domain name asix.lab
R1(config)# username admin privilege 15 secret ContrasenyaForta
R1(config)# crypto key generate rsa modulus 2048
R1(config)# ip ssh version 2
R1(config)# line vty 0 4
R1(config-line)# login local
R1(config-line)# transport input ssh
R1(config)# no ip http server
```

## 4. Còpies de seguretat i restauració

TFTP (UDP 69) copia fitxers sense autenticació: només s'ha d'usar dins de la xarxa de gestió. Servidors: `tftpd-hpa` a Linux i Tftpd64 a Windows.

```text
SW# copy flash:c2960x-universalk9-mz.152-7.E5.bin tftp:   ! còpia de l'IOS
SW# copy startup-config tftp:                              ! còpia de la configuració
SW# copy tftp: flash:                                      ! portar un fitxer (nova versió, text) al commutador
SW(config)# boot system flash:c2960x-universalk9-mz.152-7.E5.bin
```

Per saber si hi ha una versió més nova: `show version` dona el model (per exemple WS-C2960X-24PD-L) i la versió; la pàgina de descàrregues de Cisco indica la darrera versió i si el model ja és fora de suport.

**Restauració de fàbrica**: vegeu l'apartat 5. En arrencar sense `config.text`, el commutador obre el diàleg de configuració inicial.

**Commutador sense IOS (*brick*)**. Si s'esborra la imatge (`delete` o `format flash:`), el commutador es queda al mode `switch:` amb només les ordres de la ROM. Es recupera enviant la imatge pel cable de consola amb el protocol Xmodem des de Tera Term (*File → Transfer → XMODEM → Send*):

```text
switch: flash_init
switch: copy xmodem: flash:c3500xl-c3h2s-mz.120-5.WC17.bin
! (enviar el fitxer des de Tera Term)
switch: boot flash:c3500xl-c3h2s-mz.120-5.WC17.bin
```

A 9600 bauds, una imatge d'1,8 MB tarda uns 30 minuts. Alguns models permeten pujar la velocitat de la consola abans de la còpia. Els D-Link DGS-1100 tenen un procediment propi si falla una actualització de microprogramari: cal consultar el manual del model i la revisió de maquinari (B1 o V2 A1).

## 5. Deixar un commutador Catalyst de fàbrica

Amb el botó *Mode* premut en engegar, el Catalyst entra al mode `switch:`. Per esborrar-lo del tot:

```text
switch: flash_init
switch: delete flash:config.text
switch: delete flash:vlan.dat
switch: delete flash:env_vars    ! només si cal restablir variables d'arrencada
switch: boot
```

Per recuperar la contrasenya sense perdre la configuració, en lloc d'esborrar `config.text` es reanomena (`rename flash:config.text flash:config.old`), s'arrenca i es torna a copiar a la running-config.

## 6. Taula MAC i seguretat de port

El commutador aprèn l'adreça MAC d'origen de cada trama i el port per on ha entrat. Si no coneix la MAC de destí, envia la trama per tots els ports de la VLAN (inundació). La taula ARP dels equips relaciona IP amb MAC; la taula MAC del commutador relaciona MAC amb port.

```text
SW# show mac address-table
SW# show mac address-table interface FastEthernet0/2
SW# clear mac address-table dynamic
```

**Atac d'inundació de la taula MAC.** L'eina `macof` (paquet dsniff) envia milers de trames amb MAC falses fins a omplir la taula. Llavors el commutador inunda tot el trànsit i l'atacant el pot capturar. Es fa només en una xarxa aïllada del laboratori, en coordinació amb C038; Packet Tracer no ho simula.

**Seguretat de port.** Limita quantes MAC i quines poden fer servir un port d'accés:

```text
SW(config)# interface FastEthernet0/2
SW(config-if)# switchport mode access              ! sense això: "Command rejected: ... is a dynamic port"
SW(config-if)# switchport port-security
SW(config-if)# switchport port-security maximum 1
SW(config-if)# switchport port-security mac-address sticky   ! aprèn la primera MAC i la desa a la configuració
SW(config-if)# switchport port-security violation shutdown
SW(config-if)# switchport port-security aging time 1
SW# show port-security interface FastEthernet0/2
SW# clear port-security all
```

| Mode de violació | Què fa amb el trànsit no permès | Avisa (syslog, comptador) | Tanca el port |
| --- | --- | --- | --- |
| protect | El descarta | No | No |
| restrict | El descarta | Sí | No |
| shutdown (per defecte) | Port en estat *err-disabled* | Sí | Sí; es reobre amb `shutdown` i `no shutdown` |

La MAC pot ser estàtica (`mac-address 00D0.971B.8686`), apresa dinàmicament (es perd en reiniciar) o *sticky* (apresa i desada).

**Ports protegits.** Dos ports amb `switchport protected` no es poden comunicar directament entre ells, però sí amb la resta (per exemple, amb el troncal o el servidor). Serveix per aïllar clients en una mateixa VLAN.

**Entrades estàtiques, sticky i dinàmiques.** Una entrada estàtica de la taula MAC (`mac address-table static 00d0.971b.8686 vlan 10 interface FastEthernet0/2`) no caduca i no depèn de la seguretat de port. Una MAC *sticky* s'afegeix sola a la running-config, però només sobreviu a un reinici si es desa amb `copy running-config startup-config`. Les MAC estàtiques, sticky i dinàmiques d'un port amb seguretat comparteixen el mateix màxim: amb `maximum 10`, el port no s'apaga fins que arriba l'onzena MAC.

```text
SW# show port-security address
SW# show interfaces status err-disabled
SW(config)# errdisable recovery cause psecure-violation   ! reobrir sol, passat un temps
```

## 7. Velocitat, dúplex, MDIX i LED

```text
SW(config-if)# speed 10                 ! 10, 100, 1000 o auto
SW(config-if)# duplex full              ! full, half o auto
SW(config-if)# mdix auto                ! només funciona amb speed i duplex en auto
SW# show interfaces FastEthernet0/24
SW# show controllers ethernet-controller FastEthernet0/22 phy | include MDIX
```

- **Dúplex complet**: els dos extrems envien alhora; no hi ha col·lisions.
- **Semidúplex**: un sol extrem envia cada vegada i s'aplica CSMA/CD ([RA1](ra1-arquitectures.md), apartat 7).
- **Auto-MDIX**: el port detecta si el cable és directe o creuat i s'adapta. Els Catalyst 2960 el tenen; els 2900/3500 XL no, i entre dos commutadors XL cal un cable creuat.

**Comptadors d'errors** (`show interfaces`): CRC i *runts* indiquen un cable o connector defectuós, o un dúplex mal configurat a l'altre extrem; les col·lisions tardanes (*late collisions*) són el símptoma típic d'un extrem en semidúplex i l'altre en dúplex complet.

**LED.** El botó *Mode* del commutador canvia el que indiquen els LED dels ports: estat de l'enllaç (STAT), dúplex (DUPLX), velocitat (SPEED) o ús (UTIL). En mode STAT: apagat, sense enllaç; verd, enllaç; verd intermitent, trànsit; ambre, port bloquejat per STP o amb errors.

**Ports que no es fan servir**: es tanquen (`shutdown`) i es passen a una VLAN que no s'utilitzi.

## 8. Spanning Tree i EtherChannel

Si hi ha dos camins entre commutadors, les trames de difusió donarien voltes sense fi (tempesta de difusió). **STP** (IEEE 802.1D) i la seva versió ràpida **RSTP** (802.1w) bloquegen els camins sobrants i els reactiven si cau l'enllaç principal. Els Catalyst fan servir **Rapid PVST+**: un arbre per VLAN.

1. **Pont arrel**: el commutador amb l'identificador de pont (*Bridge ID*) més baix, format per la prioritat (32768 per defecte, en múltiples de 4096) i la MAC.
2. **Port arrel**: a cada commutador, el port amb el camí de menys cost cap a l'arrel.
3. **Port designat**: a cada segment, el port que hi envia; la resta queden **alternatius** (bloquejats).

| Velocitat | Cost STP (RSTP) |
| --- | --- |
| 100 Mbit/s | 200 000 (19 a 802.1D) |
| 1 Gbit/s | 20 000 (4) |
| 10 Gbit/s | 2 000 (2) |

```text
SW1(config)# spanning-tree mode rapid-pvst
SW1(config)# spanning-tree vlan 10 priority 4096     ! o: spanning-tree vlan 10 root primary
SW1(config)# interface FastEthernet0/5
SW1(config-if)# spanning-tree portfast              ! ports d'equips finals: passen a enviar de seguida
SW1# show spanning-tree vlan 10
```

Canviar la velocitat d'un enllaç canvia el seu cost i pot fer que se'n bloquegi un altre.

**EtherChannel** agrupa diversos enllaços físics en un de lògic: suma l'amplada de banda i STP no en bloqueja cap. LACP (IEEE 802.3ad) és el protocol estàndard per negociar-lo:

```text
SW1(config)# interface range GigabitEthernet0/1 - 2
SW1(config-if-range)# channel-group 1 mode active     ! LACP
SW1(config)# interface port-channel 1
SW1(config-if)# switchport mode trunk
SW1# show etherchannel summary
```

## 9. DHCP snooping: servidors DHCP falsos (referència; es configura a C037)

Un equip qualsevol pot muntar un servidor DHCP i donar una passarel·la falsa als clients. Amb DHCP snooping, el commutador només accepta respostes DHCP pels ports marcats com a de confiança (on hi ha el servidor legítim o el troncal cap a l'encaminador):

```text
SW(config)# ip dhcp snooping
SW(config)# ip dhcp snooping vlan 10
SW(config)# interface FastEthernet0/7
SW(config-if)# ip dhcp snooping trust          ! servidor legítim
! FastEthernet0/8 queda sense confiança: el seu servidor DHCP ja no arriba a ningú
SW# show ip dhcp snooping binding
```

La taula que construeix (IP, MAC, port) és la que fa servir la DAI per bloquejar respostes ARP falses (`ip arp inspection vlan 10`).

## Autoavaluació

??? question "On es guarda la configuració d'arrencada en un Catalyst?"
    Al fitxer flash:config.text (la running-config és a la RAM). Les VLAN, a flash:vlan.dat.

??? question "Per què es diu que Telnet és insegur? Com ho demostraries?"
    Envia usuari i contrasenya en text clar. Amb Wireshark i Follow TCP Stream es llegeixen directament.

??? question "Un port té `maximum 10` i s'hi connecta una sola MAC desconeguda. Per què no s'apaga?"
    Perquè no arriba al màxim: el port no entra en violació fins a la onzena MAC.

??? question "Quina diferència hi ha entre una MAC sticky i una d'estàtica?"
    La sticky s'aprèn sola i s'escriu a la running-config (cal desar-la perquè sobrevisqui un reinici); l'estàtica s'escriu a mà.

??? question "Com escolliries quin commutador és el pont arrel d'una VLAN?"
    Baixant-ne la prioritat (spanning-tree vlan X priority 4096 o root primary): guanya l'identificador de pont més baix.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 3a. Connecta commutadors entre si i amb les estacions de treball. | 2, 7 |
| 3b. Interpreta la informació que proporcionen els LEDs del commutador. | 7 |
| 3c\*. Utilitza diferents mètodes per accedir al mode de configuració del commutador (consola i SSH) i justifica l'abandonament de Telnet. | 1, 2, 3 |
| 3d. Identifica els fitxers que guarden la configuració del commutador. | 2, 4 |
| 3e. Administra la taula d'adreces MAC del commutador. | 6 |
| 3f. Configura la seguretat del port. | 6 |
| 3g. Actualitza el sistema operatiu del commutador. | 4 |
| 3h. Utilitza les comandes proporcionades pel sistema operatiu del commutador que permeten fer el seguiment de possibles incidències. | 2, 7 |
| 3i. Verifica el funcionament del protocol STP al commutador. | 8 |
| 3j. Modifica els paràmetres que determinen el procés de selecció del «Root Bridge». | 8 |
| 3k\*. Interpreta documentació professional en llengua anglesa. | Documentació de Cisco i NetAcad SRWE |
