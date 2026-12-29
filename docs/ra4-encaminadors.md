# RA4 · Funcions bàsiques de l'encaminador

> **RA4.** Administra les funcions bàsiques d'un encaminador (router) establint opcions de configuració per a la seva integració a la xarxa.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [4. Configuració i administració bàsica d'encaminadors](teoria/4-encaminadors.md).

!!! abstract "A4 · Encaminadors: rutes estàtiques, DHCP i ACL (18 h, setmanes 14–18)"
    - Configuració bàsica de Cisco 1941, MikroTik i OpenWrt, registre de configuració i recuperació de contrasenya.
    - Rutes estàtiques IPv4/IPv6, per defecte i flotants.
    - DHCP amb reserves i relay (`ip helper-address`) cap al servidor DHCP de 0375; ACL amb nom.
    - Repetició amb AlmaLinux 10 i Ubuntu 26.04 com a encaminador.
    - **Lliurable (Pt4):** encaminament entre les xarxes del pla d'adreces.

## 1. Components d'un encaminador

| Component | Què guarda | Ordre |
| --- | --- | --- |
| CPU | Executa l'IOS | `show version` |
| DRAM | running-config, taula d'encaminament, memòries intermèdies de paquets. Es perd en apagar | `show memory` |
| ROM | Programa d'arrencada (bootstrap) i ROM monitor (ROMMON) | — |
| Flash | Imatge de l'IOS | `show flash:` |
| NVRAM | startup-config i registre de configuració | `dir nvram:` |

Les targetes modulars (EHWIC, HWIC) afegeixen ports: per exemple, la HWIC-1GE-SFP aporta un port SFP. Els ports sèrie (DTE/DCE, V.35) i RDSI dels 1841 i 1941 són tecnologia WAN retirada; només es fan servir per connectar dos encaminadors al laboratori.

## 2. Arrencada i configuració bàsica de l'encaminador

**Seqüència d'arrencada**: autotest del maquinari (POST) → el programa d'arrencada de la ROM llegeix el registre de configuració → carrega l'IOS (de la flash; si no el troba, queda a ROMMON) → carrega la startup-config de la NVRAM (si no n'hi ha, obre el diàleg de configuració inicial).

**LED**: SYS (verd fix, funcionament normal; intermitent, arrencant), ACT (activitat), i a cada port un LED d'enllaç (verd) i d'activitat (intermitent).

```text
Router(config)# hostname R1
R1(config)# enable secret ContrasenyaForta
R1(config)# service password-encryption
R1(config)# banner motd # Accés restringit al personal autoritzat #
R1(config)# interface GigabitEthernet0/0
R1(config-if)# description LAN-USUARIS
R1(config-if)# ip address 192.168.5.1 255.255.255.240
R1(config-if)# ipv6 address 2001:db8:acad:5::1/64
R1(config-if)# no shutdown
R1# show ip interface brief
R1# show running-config
R1# copy running-config startup-config
```

## 3. Registre de configuració i recuperació de la contrasenya

El registre de configuració decideix si l'encaminador llegeix la startup-config en arrencar:

- `0x2102`: arrencada normal, llegeix la startup-config.
- `0x2142`: ignora la startup-config (recuperació de contrasenya).

```text
! Enviar un break durant l'arrencada
rommon 1 > confreg 0x2142
rommon 2 > reset
! Arrenca sense configuració. No acceptar el diàleg inicial.
Router> enable
Router# copy startup-config running-config
Router# configure terminal
Router(config)# enable secret NovaContrasenya
Router(config)# config-register 0x2102
Router(config)# end
Router# copy running-config startup-config
```

Si l'equip no té targeta CompactFlash amb l'IOS, es queda a ROMMON i cal carregar la imatge per TFTP o USB.

## 4. Llegir la taula d'encaminament

Cada entrada porta un codi d'origen i, entre claudàtors, `[distància administrativa/mètrica]`. Davant de dues rutes cap a la mateixa xarxa, guanya la de distància administrativa més baixa.

| Codi | Origen | Distància administrativa |
| --- | --- | --- |
| C / L | Xarxa connectada / adreça local de la interfície | 0 |
| S | Ruta estàtica | 1 |
| O | OSPF | 110 |
| R | RIP | 120 |
| S\* | Ruta per defecte (candidata) | 1 |

```text
R    192.168.5.0/24 [120/2] via 172.16.0.2, 00:00:06, GigabitEthernet0/0/1
O E2 10.0.0.0/8 [110/20] via 192.168.7.1, 00:01:47, GigabitEthernet0/0/0
```

## 5. Rutes estàtiques i ruta per defecte

```text
R1(config)# ip route 192.168.6.0 255.255.255.0 172.16.0.2       ! xarxa concreta
R1(config)# ip route 0.0.0.0 0.0.0.0 172.16.0.2                 ! ruta per defecte (0.0.0.0/0)
R1(config)# ip route 0.0.0.0 0.0.0.0 172.16.1.2 121             ! flotant: només si cau l'anterior
R1(config)# ipv6 unicast-routing
R1(config)# ipv6 route ::/0 2001:db8:acad:1::2                  ! ruta per defecte IPv6
R1# show ip route static
```

La ruta flotant porta una distància administrativa més alta (121) que la del protocol dinàmic o la ruta principal, i només entra a la taula quan aquella desapareix. Amb una ruta per defecte, la taula mostra *Gateway of last resort is 172.16.0.2*.

!!! warning "Posa també la interfície de sortida"
    Una ruta que només diu el salt següent es resol amb la mateixa taula. Si cau l'enllaç i hi ha una ruta per defecte, l'encaminador pot trobar el salt «per Internet», mantenir la ruta i no fer entrar mai la flotant. S'evita amb la ruta completa: `ip route 192.168.6.0 255.255.255.0 GigabitEthernet0/0/1 172.16.0.2`. Es veu passar al [laboratori en un sol PC](laboratori-linux.md#practica-3-rutes-estatiques-i-flotants).

## 6. El TTL a la sortida de ping

Cada encaminador resta 1 al TTL del paquet. Windows comença amb 128 i Linux amb 64: una resposta amb TTL=126 ve d'un equip Windows que és a dos salts. Si el TTL arriba a 0, el paquet es descarta i s'envia un ICMP *Time Exceeded*; això és el que aprofita `traceroute`.

## 7. L'encaminador com a servidor DHCP

```text
R1(config)# ip dhcp excluded-address 192.168.5.1 192.168.5.2      ! passarel·la i commutador
R1(config)# ip dhcp pool GRUP5
R1(dhcp-config)# network 192.168.5.0 255.255.255.240
R1(dhcp-config)# default-router 192.168.5.1
R1(dhcp-config)# dns-server 1.1.1.1
! Reserva: sempre la mateixa IP per a un equip concret
R1(config)# ip dhcp pool PC-PROFE
R1(dhcp-config)# host 192.168.5.10 255.255.255.240
R1(dhcp-config)# client-identifier 0100.d097.1b86.86             ! 01 (Ethernet) + MAC
R1# show ip dhcp binding
```

## 8. DHCP entre xarxes: ip helper-address

Les peticions DHCP són difusions i un encaminador no les reenvia. Si el servidor DHCP és en una altra xarxa, la interfície de l'encaminador que dona a la LAN dels clients les reenvia en unicast al servidor:

```text
R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# ip helper-address 192.168.20.11   ! adreça del servidor DHCP, no un DNS públic
```

Cal que el servidor tingui un àmbit per a cada xarxa i una ruta de tornada cap a totes.

<figure markdown="span">
  [![Els quatre missatges DHCP entre el client, l'encaminador que fa de relay i el servidor d'una altra xarxa](assets/images/dhcp-relay.svg){ width="800" loading=lazy }](assets/images/dhcp-relay.svg)
  <figcaption>Les difusions del client (línia discontínua) s'aturen a R1, que les reenvia al servidor.</figcaption>
</figure>

## 9. Llistes de control d'accés (ACL)

Una ACL és una llista ordenada de regles `permit` o `deny`. L'encaminador les llegeix de dalt a baix i aplica la primera que coincideix. **Al final hi ha sempre un `deny any` implícit**: si cap regla permet un paquet, es descarta.

| Tipus | Número | Filtra per | On es col·loca |
| --- | --- | --- | --- |
| Estàndard | 1–99, 1300–1999 | Adreça d'origen (capa 3) | A prop del destí |
| Ampliada | 100–199, 2000–2699 | Origen, destí, protocol i ports (capes 3 i 4) | A prop de l'origen |

**Màscara comodí (wildcard).** És la resta 255.255.255.255 menys la màscara de xarxa. Un /24 té comodí 0.0.0.255; `host 192.168.10.2` equival a 192.168.10.2 0.0.0.0; `any` equival a 0.0.0.0 255.255.255.255.

Exemple estàndard: bloquejar un equip i permetre la resta de la seva xarxa. L'ordre importa: si el `permit` de la xarxa anés primer, el `deny` no s'aplicaria mai.

```text
R1(config)# ip access-list standard VLAN10-IN
R1(config-std-nacl)# deny host 192.168.10.2
R1(config-std-nacl)# permit 192.168.10.0 0.0.0.255
R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# ip access-group VLAN10-IN in
```

Exemple ampliat: impedir que 192.168.10.2 arribi a la VLAN de servidors (192.168.20.0/24) sense tallar-li la sortida a Internet.

```text
R1(config)# ip access-list extended BLOC-10
R1(config-ext-nacl)# deny ip host 192.168.10.2 192.168.20.0 0.0.0.255
R1(config-ext-nacl)# permit ip any any
R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# ip access-group BLOC-10 in
R1# show access-lists
```

`in` filtra els paquets que entren a l'encaminador per aquella interfície; `out`, els que en surten. Les ACL amb nom (en lloc de número) permeten inserir i esborrar regles concretes i són la forma recomanada.

## 10. Exemple d'ACL ampliada: servidor web només per a la xarxa local

A l'encaminador de la xarxa E, impedir que des de fora s'accedeixi al web 10.0.10.80 però deixar-hi fer ping. Com que és ampliada, es col·loca a prop de l'origen del trànsit que es vol filtrar, a les interfícies que donen a la resta de xarxes:

```text
RE(config)# ip access-list extended WEB-NOMES-LOCAL
RE(config-ext-nacl)# deny tcp any host 10.0.10.80 eq 80
RE(config-ext-nacl)# deny tcp any host 10.0.10.80 eq 443
RE(config-ext-nacl)# permit ip any any                     ! la resta, ping inclòs, passa
RE(config)# interface Serial0/0/0
RE(config-if)# ip access-group WEB-NOMES-LOCAL in
```

El trànsit de la mateixa LAN no passa per l'encaminador i, per tant, no es filtra.

Els enllaços entre encaminadors només necessiten dues adreces: es fan amb /30 (o /31, RFC 3021) d'un bloc privat com 172.16.0.0/12.

### Les ACL d'IPv4 no filtren IPv6

Un equip amb els dos protocols necessita les dues llistes. Si només es posa la d'IPv4, el que es bloqueja per un costat entra per l'altre, i a IPv6 no hi ha cap NAT que ho tapi.

```text
RE(config)# ipv6 access-list WEB-NOMES-LOCAL-V6
RE(config-ipv6-acl)# deny tcp any host 2001:db8:acad:10::80 eq 80
RE(config-ipv6-acl)# deny tcp any host 2001:db8:acad:10::80 eq 443
RE(config-ipv6-acl)# permit ipv6 any any
RE(config)# interface Serial0/0/0
RE(config-if)# ipv6 traffic-filter WEB-NOMES-LOCAL-V6 in     ! a IPv4 és ip access-group
RE# show ipv6 access-list
```

Les ACL d'IPv6 sempre tenen nom i són ampliades, i fan servir prefixos (`/64`) en lloc de màscara comodí. Al final, abans del `deny` implícit, IOS deixa passar el descobriment de veïns (`nd-na` i `nd-ns`); si hi escrius un `deny ipv6 any any` per veure què es llença, **els has de permetre tu abans** o la xarxa cau.

## 11. Linux com a encaminador

Qualsevol Linux amb dues interfícies pot encaminar. Cal activar el reenviament i donar a cada costat les rutes que necessita.

```bash
# Activar el reenviament (i fer-lo persistent)
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/90-router.conf
echo 'net.ipv6.conf.all.forwarding = 1' | sudo tee -a /etc/sysctl.d/90-router.conf
sudo sysctl --system

# Rutes
ip route                                     # taula d'encaminament
sudo ip route add 10.0.20.0/24 via 192.168.150.30    # temporal
```

Per fer persistents les rutes: a Ubuntu, a la secció `routes:` de netplan; a AlmaLinux, amb `nmcli con mod enp2s0 +ipv4.routes "10.0.20.0/24 192.168.150.30"`.

Amb firewalld, les dues interfícies van a zones diferents i una *policy* permet el trànsit entre elles:

```bash
sudo firewall-cmd --permanent --new-policy lan-a-wan
sudo firewall-cmd --permanent --policy lan-a-wan --add-ingress-zone internal
sudo firewall-cmd --permanent --policy lan-a-wan --add-egress-zone external
sudo firewall-cmd --permanent --policy lan-a-wan --set-target ACCEPT
sudo firewall-cmd --reload
```

**Comprovació**: `tcpdump -ni enp2s0 icmp` a l'encaminador mentre un client fa ping cap a una altra xarxa; s'ha de veure el paquet entrar per una interfície i sortir per l'altra. Si arriba però no torna, falta la ruta de tornada a l'altre extrem.

## 12. OpenWrt: un Linux fet encaminador

El DIR-882 del laboratori porta OpenWrt, un Linux pensat per a encaminadors. Les rutes estàtiques, el DHCP (dnsmasq) i el filtratge (zones de tallafoc sobre nftables) es configuren amb LuCI o amb l'ordre `uci`, i el resultat és equivalent al de les seccions 5, 7 i 9. La pàgina [OpenWrt al DIR-882](openwrt-dir882.md) té la instal·lació, els exemples i una comparativa ordre per ordre amb Cisco IOS i MikroTik.

!!! tip "Quan «no va»: Trànsit segur"
    Material opcional. La [L3](https://diegogonzalez48.github.io/Transit-Segur/l3-no-va/) té un arbre per saber fins on ha arribat un paquet, i al [lab 1](https://diegogonzalez48.github.io/Transit-Segur/labs/lab1/) diagnostiques sis avaries amb captures ja fetes: DNS, tallafocs, adreces duplicades, un DHCP fals…

## Autoavaluació

??? question "Què fa el registre de configuració 0x2142?"
    Fa que l'encaminador arrenqui sense llegir la startup-config. Serveix per recuperar la contrasenya.

??? question "Hi ha dues rutes cap a la mateixa xarxa, una estàtica i una d'OSPF. Quina s'instal·la?"
    L'estàtica, perquè té menys distància administrativa (1 davant de 110).

??? question "On col·locaries una ACL estàndard i on una d'ampliada?"
    L'estàndard a prop del destí (només mira l'origen); l'ampliada a prop de l'origen, per descartar el trànsit com més aviat millor.

??? question "Per què un client d'una altra xarxa no rep IP del servidor DHCP sense `ip helper-address`?"
    Perquè les peticions DHCP són difusions i l'encaminador no les reenvia; el helper les converteix en unidifusió cap al servidor.

??? question "Un ping respon amb TTL=126. Què en pots deduir?"
    Probablement és un Windows (comença amb 128) que és a dos salts (dos encaminadors).

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 4a. Interpreta la informació que proporcionen els LEDs de l'encaminador. | 2 |
| 4b. Utilitza diferents mètodes per accedir al mode de configuració de l'encaminador. | 2 i [RA3](ra3-commutadors.md) apartats 1 i 3 |
| 4c. Identifica les etapes de la seqüència d'arrencada de l'encaminador. | 2, 3 |
| 4d. Utilitza les comandes per a la configuració i administració bàsica de l'encaminador. | 2 |
| 4e. Identifica els fitxers que guarden la configuració de l'encaminador i els gestiona mitjançant les comandes corresponents. | 1, 3 |
| 4f\*. Configura rutes estàtiques IPv4 i IPv6, per defecte i flotants. | 5 |
| 4g. Utilitza les comandes proporcionades pel sistema operatiu de l'encaminador que permeten fer el seguiment de possibles incidències. | 4, 6 |
| 4h. Configura l'encaminador com a servidor d'adreces IP dinàmiques. | 7, 8 |
| 4i. Descriu les capacitats de filtratge de trànsit de l'encaminador. | 9 |
| 4j. Utilitza comandes per gestionar llistes de control d'accés. | 9, 10 |
| 4k\*. Interpreta documentació professional en llengua anglesa. | Documentació de Cisco, Red Hat i NetAcad |
| 4l\*. Configura un sistema Linux (AlmaLinux 10.3 i Ubuntu 26.04) com a encaminador amb reenviament i filtratge de trànsit. | 11 |
