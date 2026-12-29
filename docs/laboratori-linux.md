# Laboratori en un sol PC: Linux i FRRouting

Tota una xarxa dins d'una màquina virtual: tres encaminadors, dos commutadors, quatre PC, un servidor i «Internet». La muntes, la configures ordre a ordre i un corrector et diu què falta. Serveix per practicar a casa, per preparar el bastidor i per espatllar coses sense por.

!!! info "Què substitueix i què no"
    **No substitueix el bastidor ni Packet Tracer**: aquí no hi ha IOS, ni consola sèrie, ni cables. Els protocols són els mateixos (802.1Q, OSPF, NAT, IPv6), i `vtysh` s'assembla molt a l'IOS.

<figure markdown="span">
  [![Esquema: isp es connecta a r1; r1, r2 i r3 formen un triangle; r1 baixa pel troncal cap a sw1 i sw2, amb pc1 i pc3 a la VLAN 10 i pc2 i pc4 a la VLAN 20; r3 té el servidor web](assets/images/laboratori-linux.svg){ width="800" loading=lazy }](assets/images/laboratori-linux.svg)
  <figcaption>La xarxa sencera, dins d'una sola màquina virtual.</figcaption>
</figure>

| Xarxa | IPv4 | IPv6 |
| --- | --- | --- |
| VLAN 10 (pc1 `.11`, pc3 `.13`) | 192.168.10.0/24 | 2001:db8:7:10::/64 |
| VLAN 20 (pc2 `.12`, pc4 `.14`) | 192.168.20.0/24 | 2001:db8:7:20::/64 |
| Servidor `web` (`.10`) | 192.168.30.0/24 | 2001:db8:7:30::/64 |
| r1 – r2 | 172.16.12.0/30 | 2001:db8:7:12::/64 |
| r1 – r3 | 172.16.13.0/30 | 2001:db8:7:13::/64 |
| r2 – r3 | 172.16.23.0/30 | 2001:db8:7:23::/64 |
| «Internet»: `isp` `.1`, r1 `.2` | 203.0.113.0/24 | 2001:db8:ffff::/64 |

| Equip | eth0 | eth1 | eth2 | eth3 |
| --- | --- | --- | --- | --- |
| r1 | isp | r2 | r3 | sw1 |
| r2 | r1 | r3 | — | — |
| r3 | r1 | r2 | web | — |
| sw1 | r1 | pc1 | pc2 | sw2 |
| sw2 | sw1 | pc3 | pc4 | — |

Els enllaços, el servidor i els PC ja venen amb l'adreça IPv4 posada. La resta és feina teva.

## Preparació

Cal una màquina virtual amb Ubuntu 26.04 i 2 GB de memòria. No ho facis al teu sistema de cada dia: el programa crea interfícies i engega encaminadors.

```bash
sudo apt install frr nftables curl git
sudo systemctl disable --now frr        # el del sistema no ens cal: cada encaminador engega el seu
git clone https://github.com/diegogonzalez48/MP07-Planificacio-administracio-xarxes.git
cd MP07-Planificacio-administracio-xarxes
sudo python3 lab/xarxa.py munta
```

| Ordre | Què fa |
| --- | --- |
| `sudo python3 lab/xarxa.py consola sw1` | Terminal dins d'un equip. Se'n surt amb `exit` |
| `sudo python3 lab/xarxa.py frr r1` | La consola de FRRouting, com la de Cisco: `show ip route`, `configure terminal`… |
| `sudo python3 lab/xarxa.py executa p1.txt` | Aplica un fitxer teu |
| `sudo python3 lab/xarxa.py comprova 1` | Corregeix la pràctica 1 |
| `sudo python3 lab/xarxa.py desmunta` | Ho esborra tot |

!!! warning "Un terminal dins d'un equip continua sent root de la màquina virtual"
    Cada equip té la seva xarxa, però **comparteix els fitxers** amb els altres. Un `rm` a `pc1` és un `rm` de veritat.

En reiniciar la màquina virtual, la xarxa desapareix. Desa les ordres de cada pràctica en un fitxer: és el que entregues, i amb `executa` tornes on eres. `@sw1` vol dir «ordres de Linux a sw1» i `@r1 frr`, «ordres de FRRouting a r1».

Si apliques diverses pràctiques seguides amb `executa`, espera mig minut abans de `comprova`: OSPF triga una mica a posar-se d'acord.

## Pràctica 1. VLAN i troncals

Un commutador nou té tots els ports a la VLAN 1. Posa els PC a la VLAN que els toca. Els tres troncals (sw1 `eth0` cap a r1, sw1 `eth3` i sw2 `eth0` entre ells) han de portar la 10 i la 20 **etiquetades**, i cap més.

Per mirar-ho: `bridge vlan show`. `pvid untagged` és un port d'accés; sense res, la VLAN va etiquetada.

??? success "Solució"
    ```text title="p1.txt"
    @sw1
    # Troncals: cap a r1 (eth0) i cap a sw2 (eth3)
    for p in eth0 eth3; do
      bridge vlan del dev $p vid 1
      bridge vlan add dev $p vid 10
      bridge vlan add dev $p vid 20
    done
    # Accés: pc1 a la 10 i pc2 a la 20
    bridge vlan del dev eth1 vid 1
    bridge vlan add dev eth1 vid 10 pvid untagged
    bridge vlan del dev eth2 vid 1
    bridge vlan add dev eth2 vid 20 pvid untagged

    @sw2
    bridge vlan del dev eth0 vid 1
    bridge vlan add dev eth0 vid 10
    bridge vlan add dev eth0 vid 20
    bridge vlan del dev eth1 vid 1
    bridge vlan add dev eth1 vid 10 pvid untagged
    bridge vlan del dev eth2 vid 1
    bridge vlan add dev eth2 vid 20 pvid untagged
    ```

El corrector envia una difusió des de `pc1` i mira **qui la sent**. És la prova de veritat: que dos PC no es facin ping no demostra que estiguin separats.

## Pràctica 2. Encaminament entre VLAN

És el *router-on-a-stick* de l'[RA5](ra5-vlan.md#3-encaminament-entre-vlan-amb-un-encaminador-router-on-a-stick): una subinterfície de `eth3` per VLAN, amb l'adreça `.1` de cada xarxa. r1 ve amb el reenviament desactivat, com qualsevol Linux.

??? success "Solució"
    ```text title="p2.txt"
    @r1
    ip link add link eth3 name eth3.10 type vlan id 10
    ip link add link eth3 name eth3.20 type vlan id 20
    ip addr add 192.168.10.1/24 dev eth3.10
    ip addr add 192.168.20.1/24 dev eth3.20
    ip link set eth3.10 up
    ip link set eth3.20 up
    sysctl -w net.ipv4.ip_forward=1
    ```

## Pràctica 3. Rutes estàtiques i flotants

Fes que els PC arribin a `web` pel camí directe (r1 – r3). Si aquest enllaç cau, el trànsit ha de passar per r2 sense que ningú toqui res: calen rutes flotants, amb una distància més alta. Pensa en la **tornada**.

!!! warning "La ruta flotant que no entra mai"
    Si a r1 escrius `ip route 192.168.30.0/24 172.16.13.2`, sense la interfície, funciona… fins que cau l'enllaç. Llavors r1 busca com arribar a 172.16.13.2, troba **la ruta per defecte** i dona la ruta per bona: el trànsit intern surt cap a Internet i la flotant no entra mai. Amb la interfície al final (`eth2`), la ruta cau amb l'enllaç. Prova-ho de les dues maneres i mira `show ip route`: hi surt *recursive*.

??? success "Solució"
    ```text title="p3.txt"
    @r1 frr
    ip route 192.168.30.0/24 172.16.13.2 eth2
    ip route 192.168.30.0/24 172.16.12.2 eth1 200
    ip route 172.16.23.0/30 172.16.12.2
    ip route 0.0.0.0/0 203.0.113.1

    @r2 frr
    ip route 192.168.30.0/24 172.16.23.2
    ip route 0.0.0.0/0 172.16.12.1

    @r3 frr
    ip route 0.0.0.0/0 172.16.13.1 eth0
    ip route 0.0.0.0/0 172.16.23.1 eth1 200
    ```

## Pràctica 4. OSPF

Treu les rutes estàtiques (menys la de sortida a Internet de r1) i deixa que OSPF les aprengui:

- Àrea 0, amb la referència de cost a 100 Gbit/s i enllaços punt a punt.
- Les interfícies dels usuaris i del servidor, **passives**: s'anuncien, però no hi surt cap Hello.
- r1 anuncia la ruta per defecte.
- Els veïns s'autentiquen amb **HMAC-SHA-256**. Sense això, qui es connecti a un enllaç pot fer-se passar per encaminador i desviar el trànsit.

??? success "Solució"
    ```text title="p4.txt"
    @r1 frr
    no ip route 192.168.30.0/24 172.16.13.2 eth2
    no ip route 192.168.30.0/24 172.16.12.2 eth1 200
    no ip route 172.16.23.0/30 172.16.12.2
    key chain VEINS
    key 1
    key-string Canvia-aquesta-clau
    cryptographic-algorithm hmac-sha-256
    exit
    exit
    router ospf
    ospf router-id 1.1.1.1
    auto-cost reference-bandwidth 100000
    default-information originate
    exit
    interface eth1
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS
    exit
    interface eth2
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS
    exit
    interface eth3.10
    ip ospf area 0
    ip ospf passive
    exit
    interface eth3.20
    ip ospf area 0
    ip ospf passive

    @r2 frr
    no ip route 192.168.30.0/24 172.16.23.2
    no ip route 0.0.0.0/0 172.16.12.1
    key chain VEINS
    key 1
    key-string Canvia-aquesta-clau
    cryptographic-algorithm hmac-sha-256
    exit
    exit
    router ospf
    ospf router-id 2.2.2.2
    auto-cost reference-bandwidth 100000
    exit
    interface eth0
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS
    exit
    interface eth1
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS

    @r3 frr
    no ip route 0.0.0.0/0 172.16.13.1 eth0
    no ip route 0.0.0.0/0 172.16.23.1 eth1 200
    key chain VEINS
    key 1
    key-string Canvia-aquesta-clau
    cryptographic-algorithm hmac-sha-256
    exit
    exit
    router ospf
    ospf router-id 3.3.3.3
    auto-cost reference-bandwidth 100000
    exit
    interface eth0
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS
    exit
    interface eth1
    ip ospf area 0
    ip ospf network point-to-point
    ip ospf authentication key-chain VEINS
    exit
    interface eth2
    ip ospf area 0
    ip ospf passive
    ```

## Pràctica 5. IPv6 i OSPFv3

Els enllaços i el servidor ja tenen adreça IPv6. Falten les VLAN:

- r1 té la `::1` de cada VLAN i envia **anuncis d'encaminador** (RA), i els PC es fan l'adreça sols (SLAAC).
- OSPFv3 fa per a IPv6 el que OSPFv2 fa per a IPv4: és un altre procés, amb els seus veïns, i també s'autentica.
- Cap a Internet **no hi ha NAT**: `isp` ja sap tornar a 2001:db8:7::/48.

??? success "Solució"
    ```text title="p5.txt"
    @r1
    sysctl -w net.ipv6.conf.all.forwarding=1

    @r1 frr
    ipv6 route ::/0 2001:db8:ffff::1
    router ospf6
    ospf6 router-id 1.1.1.1
    default-information originate
    exit
    interface eth1
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta
    exit
    interface eth2
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta
    exit
    interface eth3.10
    ipv6 address 2001:db8:7:10::1/64
    no ipv6 nd suppress-ra
    ipv6 nd ra-interval 10
    ipv6 nd prefix 2001:db8:7:10::/64
    ipv6 ospf6 area 0
    ipv6 ospf6 passive
    exit
    interface eth3.20
    ipv6 address 2001:db8:7:20::1/64
    no ipv6 nd suppress-ra
    ipv6 nd ra-interval 10
    ipv6 nd prefix 2001:db8:7:20::/64
    ipv6 ospf6 area 0
    ipv6 ospf6 passive

    @r2 frr
    router ospf6
    ospf6 router-id 2.2.2.2
    exit
    interface eth0
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta
    exit
    interface eth1
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta

    @r3 frr
    router ospf6
    ospf6 router-id 3.3.3.3
    exit
    interface eth0
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta
    exit
    interface eth1
    ipv6 ospf6 area 0
    ipv6 ospf6 network point-to-point
    ipv6 ospf6 authentication key-id 1 hash-algo hmac-sha-256 key Canvia-tambe-aquesta
    exit
    interface eth2
    ipv6 ospf6 area 0
    ipv6 ospf6 passive
    ```

L'interval de 10 segons entre RA és per no esperar al laboratori. En una xarxa de veritat es deixa el valor per defecte.

## Pràctica 6. NAT

`isp` no coneix les teves adreces privades. A r1, amb nftables: tothom surt amb l'adreça de r1, i qui des de fora demana `203.0.113.2:8080` arriba al port 80 de `web`. El port 81 de `web` és el d'administració i no es publica.

??? success "Solució"
    ```text title="p6.txt"
    @r1
    nft -f - <<'FI'
    table ip nat {
      chain sortida {
        type nat hook postrouting priority srcnat; policy accept;
        oifname "eth0" ip saddr 192.168.0.0/16 masquerade
      }
      chain entrada {
        type nat hook prerouting priority dstnat; policy accept;
        iifname "eth0" tcp dport 8080 dnat to 192.168.30.10:80
      }
    }
    FI
    ```

## Pràctica 7. Filtratge, també a IPv6

Abans de començar, prova això i pensa què ha passat (canvia l'adreça per la que surt a la primera ordre):

```bash
sudo python3 lab/xarxa.py consola pc1      # i a dins: ip -6 addr show dev eth0
sudo python3 lab/xarxa.py consola isp      # i a dins: curl http://[2001:db8:7:10:…]/
```

Des d'Internet s'entra a `pc1`. El NAT només ho tapava a IPv4 i, a més, **el NAT no és un tallafoc**. Fes les regles a r1, per a tots dos protocols, amb la política «tot tancat»:

| Origen | Pot anar a |
| --- | --- |
| VLAN 10 | Internet, la VLAN 20 i `web` (ports 80 i 81) |
| VLAN 20 | Internet i `web` (només el 80) |
| Internet | `web`, només el 80 |
| Cap a r1 mateix | ICMP, i OSPF **només pels enllaços amb r2 i r3** |

??? success "Solució"
    ```text title="p7.txt"
    @r1
    nft -f - <<'FI'
    table inet filtre {
      chain reenviament {
        type filter hook forward priority filter; policy drop;
        ct state established,related accept
        ct state invalid drop
        icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, parameter-problem } accept
        iifname { "eth3.10", "eth3.20" } icmp type echo-request accept
        iifname { "eth3.10", "eth3.20" } icmpv6 type echo-request accept
        iifname { "eth3.10", "eth3.20" } oifname "eth0" accept
        iifname "eth3.10" oifname "eth3.20" accept
        iifname "eth3.10" ip daddr 192.168.30.10 tcp dport { 80, 81 } accept
        iifname "eth3.10" ip6 daddr 2001:db8:7:30::10 tcp dport { 80, 81 } accept
        iifname "eth3.20" ip daddr 192.168.30.10 tcp dport 80 accept
        iifname "eth3.20" ip6 daddr 2001:db8:7:30::10 tcp dport 80 accept
        iifname "eth0" ip daddr 192.168.30.10 tcp dport 80 ct status dnat accept
        iifname "eth0" ip6 daddr 2001:db8:7:30::10 tcp dport 80 accept
        iifname { "eth1", "eth2" } oifname { "eth1", "eth2" } accept
      }
      chain entrada {
        type filter hook input priority filter; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        icmp type echo-request accept
        meta l4proto ipv6-icmp accept
        iifname { "eth1", "eth2" } meta l4proto ospf accept
      }
    }
    FI
    ```

!!! danger "No bloquegis tot l'ICMPv6"
    A IPv4, sense ICMP les coses van malament; a IPv6, **no van**. El descobriment de veïns (l'ARP d'IPv6), els RA i l'avís de «paquet massa gran» són ICMPv6.

## Pràctica 8. Avaries

Amb les set pràctiques fetes i `comprova` tot en verd:

```bash
sudo python3 lab/xarxa.py avaria            # espatlla una cosa a l'atzar, i no diu quina
sudo python3 lab/xarxa.py comprova          # els símptomes
sudo python3 lab/xarxa.py avaria --quina    # la resposta: mira-la després
```

Espera un minut abans de comprovar: hi ha avaries que triguen a fer-se notar, com a la vida real. Apunta, per ordre: **què falla i què no**, de quina capa sembla, quina ordre ho ha demostrat i com ho has arreglat. Un `FALTA` pot ser la conseqüència d'una avaria que és en un altre equip.

| Capa | Mira |
| --- | --- |
| 2 | `bridge vlan show` als commutadors; `ip neigh` als PC |
| 3 | `ip route get …` a l'equip que envia i al que respon; `show ip ospf neighbor`, `show ipv6 ospf6 neighbor` |
| 4 i tallafoc | `nft list ruleset`, `conntrack -L` (paquet `conntrack`), `curl -v` |
| Qualsevol | `tcpdump -ni eth0` a cada salt: on deixa de veure's el paquet? |

## Què s'ha provat

Les solucions d'aquesta pàgina s'executen soles, cada mes i a cada canvi, en un Ubuntu 26.04 net. Es comprova que cada pràctica falla abans de la solució i passa després, i que el corrector detecta totes les avaries. El corrector és per a tu: com que s'executa a la teva màquina, no serveix de nota.
