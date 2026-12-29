import base64
import copy
import hashlib
import json
import math
import mimetypes
import os
import platform
import random
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
BASE = Path(__file__).resolve().parent
SAIDAS = BASE / 'saidas'
ESTADO_PATH = BASE / 'estado.json'
PORT = int(os.environ.get('ARISFODELES_PORT', '3010'))
COMFY = os.environ.get('COMFYUI_URL', 'http://127.0.0.1:8188').rstrip('/')
POLL_SECS = float(os.environ.get('ARISFODELES_POLL_SECS', '5'))
_P = ['pt}usLAHoBs(>x!L4AlUDz*6J37O5{91NGjH-HDS+;Sa#JB9Als3cMz=_KuiY*d|+`f8_}JPCUFlYeoG^o)#|p8V@%-8~+NGo8NK', '``m{n@^uoxQ+Dg<(_pbr@eVD{4ZV=;x2dWvOaNQ}Kaa-ny||a&D0y3x30~LcQ$Z+j!I#q`Nw5c(K;u@`LkvUP(-sriKEB@bXPe%u', '7)w7?l9MlHHqem1+(5QIPTMp!7Z=5AnR}0p!-|6~tI;oTz6c{qHK=99s>gle=m)k%$q6&eF<4bScQ*lrHChuq`>5RRHL2M6k93vY', '&gs_!#khzqV1TZFH*&<jk>O81&(Y?mT=je<IlkCcp?7rp2J-(cA8G41AnkH@`>~E`7I23rt@r&ctV$IH`LOMOFRwSQVW}X>Ad+!?', 'h(qYG4w|Z9uKX!fx^QfR@fpO>lin<l0PkM<V;|tV;1@YDmX_$I2yE){LQSJUSN9M2aTt5vK^r|2Y+ZLwf2C#v*fQLJqNy@rj`b|I', '7E2v_;}(UKy#Wr|e$!~Q@9X<aO4?16|IX_U?@R+z)yG`W>i5z%aLhcoYcBb!10Rqn(xQ)`!X~OGDCnt{%8y%qP}&}q#dsmCn-4c*', 'a@;J@_^Q|}G@@Y43Ft-_eJ1-ckX*OfSmgFO<2jy=4CVqJVx$5da3Aerfe(b+B3w#cCXEC|fOXkyFw^EJsdRt)^tQpt|6n7@QG7|W', '`9l82hQNX)-<E^s9oHGTT+a?<s=O*JV3Qlsb&UFTU#=MV$1HV@kXHQZv~^b24h6xBnw~d6SFNS*-Oi|wgh_<DfHAmHx#z4F_FA!m', 'xJ+e;BgjyCiUgIMCQ<Ni%s%Zv<gtb0z#oj4BD_1-vpXC~c=qtS%329OxjLU{=qN$cfCIuc2c(ou@6@xJ9&Nb2bChdx{9kcu6b5+@', 'KJLD2p-g1d=>8T)feH*BQ42pn?4Sh$GdP6D*7KHOBf(!W5R7KrauhHgC>Dfc(={P2!@>ybWt3d7H5?4zgb@PB^e3hSAa=j;gew~#', '>z7`kQLi^g{1yNHGI2V#2hYfsbv4VsPYnUnAamPXePyq$oX?VO@01gP^O`2&?v28Popo<25tuQ?Kq1cXwxGr%g%A~NG5jaCzWnb$', '{FE|Ax}$Jyz6ZWaP3*2Z@XJO=vwDJAZS@!&35{+ld+OB5Po+sa0BpULOb32`zd=h#+QSI?{Js1A*gnD{)ux#l1^-XZhQ?4ONV|F4', 'cNfrhCS8W~2`#dP25d!xU&MN}WNhjkLZf)Iesj{i4$kk(Q{l&(qw1L!LF$<bky;joxkdsRrSwpCEd=F1Ar17aJA*w%)JMT#0#rqc', '|I5zy&6bhhNwd+?eUzXznt))VOgoy8Dv42{LXB&F!#JM)$6dR{?T6I=!&ltYc0;)GwTdxDcuul#u14q4H$`|&u=FswvgG1tGj<2o', '_Nx_<9E&u=jqH!&{?JXQonlsmIrRBuPACu-)><O{W(6p~z6VCkoHb^25ELZ4l)#<q{mW|PB9caCF$xI*amCq`XYT8H@#qn7^E7YT', 'IGnK4Jfu03KX%>!Qs>|cQHY+5=qWmQ%#PccVo!+?7znfQSjU8f)DidJK;?!?Op18!=uNrps%j;^My3HwOMsEr?ECtJ0u+a8wnjl7', 'r-sXp3nBTWDUHP#E8^m|8aJw2|C*qTK(trTwExvy3_TV?c=%G|DxbL5<~uSqIGiRI)8JtwHr83Y9i~ZBBolK1ewQ7c)~IHQGPzb%', 'I%3_`vS$inxG2tzn5>#4+^7a}7G*l@mcxQYH(;5XYyH}t2Cppcj;x5nBDr{LzEr98g(8;@Vq4c6hM5Vxx9u3NC3S#qQjTLY?!GTw', '1-WLHWMx*_8?KSFi;<KaCD9^Yg>u11#0~-GV2Y!?jUZCs@$|62@K-5B_#WE`!zW`yt0i}OIVqfkz8x8zx2D%E9Fjh<98qrWaFgVq', 'kdvL2vEssqCT6D$caUvNM7g>ow^t_vh6kt54kbZY|I9%q<*`N(Mh4RJVF}bs7CF{)U|}`6q({zo92bi>m^Nsc#kk^y9&)_QyhSyx', '%z(7`#NiIOb1Akz;b5{w5jrRPJl%8r0>hWg3a-$)9E)}I41o_nviSLGL#kj?M@H*q3B*|}zFx?lbP{QG=(6_nLB7^H8ACh8yB@x7', '7oBYbq}W@#q4>&Ao>TDc({JI?nBiTcZ4Ji7yV8lh+_|Q@NjdIxYFGEta-Ksa_aO^LpgOp}>;5C28lLNOuIAX=<xj}?J&L%g)~P85', 'GN*RVK)>J4<+H1tipH8ao$pyKWy6#s&&%Le)}Zc-jY=#lVy&i<NVv(aI$feev`x2w?~p9KNFar@{Y4mpo$v&0Zkwp^C~JL<?q=;m', 'WM$(-33+j>2Hi6;EkH@OttMte>{xfu*m4^BoxFnAlajryP1FVgEKEVrP7P9_mRYrtTgnUbZUNb|#vpkbQpK!Mm%|=5trpr^Cr<N7', 'fS4m@KA``;L!!lqjCZc6kjoROa@_camgdL4ol)wI&x?ZYb{Rsu&71&-RY9$&NKM!$<h8P8j`|b']
_Q = ['pu25)SGGw+r~|Ep1fZ%%<F&$o&-txVDYtwsyW*%G@=R!;XNhew5*joH!A7E(DjjfYsnoLmQmm58q`At$W*)24Kg-`deX4eg@~m;*', '6?zH8-No7Q<8vtfZzVtx(>nI#P_VpMFHWip8tb2H(Zt@EsGvHk8-~Jz^kr;`6U}Vgz_I#+I>Z!Y=L-4sMOK^wTCos>l(E!nizaJk', 'p^_<1fkDuK1k5nTS{#vyZ`!hR+YRvO>eiq$VOy!cwqG<|X=)wg^)9pQSw^L6yeL^~AES-|>Er=KoQd9NBp?^WHeGyr$`0S+5WUC|', 'JPx$6=5HOgfh+UVDrrnS-hz(0JhA38r)vSaQ9bP=7=Zl2$<P=GebpM-Gr!BtLgpw)I_Nd`9Qe(20-&mWL&7fVy<cu#{wGL984WgA', '|1XKwNeR&qt56(^>ETA+w-y>%j?9n`FS7_h16x<Tcp#5k$cr;BT$I-sOsQo6JkB{;*+&NtmXXg1r2-3Cn=A$;)fE54i04-U-5;#m', 'T&$5Qag<l-?9Yw05s*q=q_9<>gb=a>G2E2%J7BA0375ub7=^9}p|9L$&j&Ha(HLP(OTTk)FUBxPAXA&@j15uvv)$ZMV6F6zFN|aB', 'NbOj?=s&kR4w)+heywGjahR>618g(J-yuYypG%2Y+KkfGFM|h9tIM=})#i6&vkPe}mjIaq``71zz}<E97(HFRlMRv2O>2o$4i>1c', 'w37f#vGj9aHaACU&i@9|R-*a`;fEOdh1P6}`Bdlyw^q}k|KgKRCXldkCr2N?vW0}mMb3JF7588JSet2jC%xjS&=r>d`j>H80Ms4Q', '-wmzpA0g%OB(HU1(yN^xi<Ve3!~9iFD2!8I*L-eJD*h$(c>Dshxyo!RvNE^Qy2zG3yt=r&v@*)yA4;_nGjl(Kp#8ybRbk#HukXUt', 'akI5Cwx)YM-`WQyt(xY8-EW?{BT@NR^l1%_WZ>F2q?cmkIv&m}m1oMiKq@s;8b>_?E)Ef>$ulK1R8ElHa7uaQQQ|LN)qH?(7vghz', 'C@P-ttOYR(;Pm3xPqUIfxCz(Fb=owpX8WtaU%v5KD3?7URpy&mwSr<ZwZzxvVTg~Ew^!JzYpLdiovn2nTK3)=+iTOlo5?0B^6G^b', 'T2&?dA4ibCp1;m<mOOG`IUdD%zYfrZCX;MMG_p#*4Z!(JJ@#;Dnl?UT<ngvSkYCv$ogVzv45H?^u|>fYG>J>ZsL~`M=KLmnNx5l*', '{&XV-d2ni5w~;%1inIOc(G8ICt`*mE83;X}B_3hmsk#E3$pzqR90Lq8;G;=mKdzW%R2m%KW&l$3n&gjBX#']
_F = ['pu2T-=eKaQs)G~b)K(>%tVH;O{EPx8rp5@JURe0T#gWsl9I!Btn3t+Ec@;Q#KmCV%!#W!F%;~MGjE{tQ;Tt~|r4qD70p3$ltt<F+', '<1ihRo>DNmuYS7%#ZR`l<F&E5(L4Q1i~Bw7r)iNDDz|nI2P#&*Q@&9Lh^MUWu!2?cNXC$3Q`*H`OJT1-H<2Nyhj(!UpK0uo6Hz%J', 'd6P2wTSs5~#eS?{vJn1gEk0}1DsBrM^hGDb(k>Rp(UDcGo)|+vpDXdu^QxwzL1beyX=;X+W0;%JI#?E56<6jnMj!b8-0s=ST$Gz*', 'mp^VlqU}3l>o~uyxXdF9+jCqD0#eQzMQCc#GL7G}D&j!)-MDQ|wkSv){A>5V8$f@!l2Omj5h)R&L?B>TfXdq@tfcU)S68Cz`~my>', '##J2wfF<=b^o(ZL(QF!-8<piGNL(K5lOQ;0^Y_P<cn$MW<6-fYA9h^|Ad*1>Y8M9QfdkM>YvT_3NTqcP+Q5x0#M+Zp@jGEg)(+TQ', '&WsFjbEx1u&n`k1L_PNC?|Sy|0*<6IQpJ<?M=|*fvWbR@_+{X~&R<wk2>Tz!YO4+0{n)Z_ai&yAU#czr_bt&A12A}rWPF1Ck{KhG', 'WZt2T&wl<YFf6|r+DT3HOCSJlSS)e`3E$<Ndri%MkL&b%K7FzZ4?>AU%R-m}=9om~s(?`rRCAMbJDC3vremhqm>di!@gmRyCS&mr', '<Fg0>i*X>6%3*pT&Ijx*Q%AW0#p%AR@zq_yqahI))Fmxhb;<CS=@=bOJb)6{g5V5|Qg8e2%!}(pniSX=yWPH)9H6J2xaZ3!E7Fr;', 'wFMh6j2TAnUxv8g@zpT3;}cQCKtjh6p_38|5lcpQR$%9Hjz`U{AWy_{qYm}gyT)v^e*GsNiTZ@R#6S*LZ3gdQe|dB_Jgk*Vup_&@', 'CA%W#p5@0`7mM#AyDCU4NsLk}wh+dwIUcPE9i_l@&s{Bk=xyanUH8)$;>xaN&!qvHz7!(P1RUESOJPQ=*r*dmrWH2BHPC$aLE97Z', '>h8<=_oZ!|Df4t7i-dR)A+&88?jV&%y@{2Q8^I){x->2WX98wA+0Px(8TF7TA$Pn}4B;vQU1jidhV{3&P2q#t$1P<wYf&w{=G8zm', 'H?oy0%Sv2$-BYh60D~?6xfFxX33c4sCN}lu^3@JEa~AbK&&J+1Y}oiGHa$5gor@`~4F;&EJPEEOYVUy;vZ3VOid~m{u7Bd?<fq!*', 'wmys|E30eW4)6@MOtuK0%Jq3pswo9lk1Opx1N|HTfU<UBQ`8I>X7-P8BssxjR4&aAt2$?Xj3w9LdZG*%!JgsdGHxrP`3M5etW`kP', 'u=PKZzZcVrmER*cizoXzMUB<)$bEiPm@>gFu0<=WPJ?RmrVzBWDz(`j{Ezf`&{cd@lnDUx+oAYL&h$H&p82zq26)Qvb(|WN9(EhS', 'a!c{PReUj1Os9n~_r7s;FJ@rbdS`R|RP4K{v1tSM=_#vS<7NFbnc$raPhl1SpF-rj4EDJ7<JHAmmgpS@R}jkiD8X(`3)eu=%ZarB', ';<wjF3wMLG=b3ltj2bf&Cc6taRsf<)Fiq1ymv<s*h#Y_Q4fVpQ@C6g6!fL60mikGn31ZR({ktf=s@A`UG+&LSTxP6(`ud(@ur$p|', 'x2PKerv5ONu`XVWl)(^SL&1X9vt?_OFxvptx6VM^5u?Qhwj0Wd_z$J+NKV>Xtqi62Yl6B{z2k2(Ttxn4+$?ftup{+{nN*&KboONX', 'oD3v#nRR~%*^rE%D?~EFR9@an8^(Fie8CDT+P;JuHqu9m(C35FPrx82hkUyIpM3M;xgfG}Km+o*c3Q-~>H8JCU$w;h?KRmV^A>E1', 'xJ}WZeS|z~B_|NETKo9aU$V~S7{{*+YVe=0e}aw%ToaeSK3hM;1vnT~oSF#TZ8>-?;an!RY>tl6(PQhM8rpDrqy(rZQ$bDJ6|e@p', 'SaNDl8IqjsfqDCbUO$tWUE(fOK7-*@E@eHjr1q?*{A#hDYe2@)H!0tZ?Aw^rTKoE3aJ2If(>`z;uv`Sq8eG;MV?{3One4gi>J%h0', 'sPSRUPLd+T4OZ^w3Yq!Ki+b`_2{=9M3)=6lEr%D=bR)%X+pFu;dxvwC%oBdGB^CSg6*8x&i5ar(IXBjWLu(({8R3p7NpX$Pyy|yL', 'G=747pMUg##BMr!&(bupk?mgSGj|V8{R3*eF|q=CMjIP@p|1JuDWvngCg4B$P<7~LYuSM_jw6#h#`Ll6%_K|=B|pDF6@dVP`P}qD', 'Dqu#Po9P00ipa=Aza>yrCq(4_uC1-Y*r#eQUb?=1rgA}H0y068pE=z0vW4(<N58ncceLkN_`$NnL)ZDQvGpl|sqrj5U5D{sLN~fg', '!DRUTMV{^8g$T{Q)&l~%hW0!tf3#>z|IcS!h8=f&RDdWmi}lt~DA$Uwp|$s)Kzh-}K`cW>oloj7nM-#;5e95%BR8st9CQme1OLDv', '<~>amo!lA{lo$dagCkMFUlu<IJ&Il|om7Fl>>T;dNo?N7W}qM7a%=uuM-PJfLk=f2y*Q~OI&JH&9QhC8pT6sXP=}+sr5yjZN{5y>', '-1>&PT2g0{!T|_mH~7kpTj*CY>?=ay970}5E#<HZ4_R{uHJ9thf!5-qt^#~^tj|8_N8fk#ue0*i&SJj5VO$9{r>tS$hjrG;z(->r', 'zB%XPakQ2Gh+2?y)uT&GJAa!(j_ND6PmH8loo{EW&I(t-)r~-3*1HV5p!B1HM5yE8)fK5a_8k9QA$e9m%n}VlS6d0sv5U?OkbhlE', 'C7p>3RRVB$5Fk%$(bM~jwgRukvjmllMyh?Rh9TA*T~FRcRL2no3|J2PuMV!^)$a$Hsy8*9!F(iHM?RZV`fsPE>>GkWBQ629^v`ii', '=l%VUf~HB~I}lYp9;LKelQ3;x>hMlG#UaMxuM^=lZ7)Y157Z%8AwT!K|7JkIifL0yrK=ReYuGa8J$+S0jqPn!u&weBHV~ca!ELdR', 'pT2n%-JjH9L&4$qqTiaRJ|bWVeZhB+nhvOJT6YP(j&fsbX+rC6h~VtD?MfNr<HaOMBPkJi#{3e30otdf^frb^yR~On{X}2YUBco;', '==WoXZF}hR==nJy$M)o!z2+EA?)BP^`cdZs#=0E}vCe`?Otm#(|F<dEZ0MxpGBOywkwI<?JKBV_f}OuE0x+HeqoqodKPc{L!d9GN', '0%@rvqL-GPK1o2s3%6fyQ-ebNc5Z_a-Y#LIt1KHmFYEEhq(T|Aa+QTh9yN4|^-6Vy10@`9u|$lIW|=ruF;?tiqhc(*@0ZC{l;Ow2', 'W6#zg4K7D+o!mRFKSe9UWFS$)$#(dWHi{p^25v3yu=y!^nF`&gS%C%8!iMu-n2GvR!%zbOS*E!H(_tNKhQN*UOmypPDt(I#@Ka&7', '6h<8GbA0hqmqyppc<0-L?O9G9V3|ZSNr8$<Bkuoj3hljo3oF5~8(=joR1yW>W%5(?C+4SZM~>-W==+=a&?y<>aj(d{HVqS1y?M@H', '63B)5nj$s)P|U~H;!WzC%|l;0<)reu1|wcS85PX6WWJ<6J6E#T+w3*4Q9%s8wpou1HAY<@UT*#omC(U(W=$JX-y7D|BXTD}qP)iX', 'ofVNBe@*b{bC>6}Mdo9(BlxI?yOy_cjDeo2w~?B&z}%C^q`=rx3s)_G78ZY_=db#`mtq^8vM-6O55M?<&TzD{UI>t;vcxE^WNe*4', 'eyM5DdMKcoVF7}SDomZMShGsni26c5_#Ab}o&nM`m4*u3*na|AO`u4^uTLraOsN~iQo{l{4AGg*|HbH9EY%94`n9M=Ijt{N4OEe(', 'G+UA1{^s(0)S9P~)jbML4ccKW0GBsUDS@|?B%50H1JtPO2`}If)M|+TETaA{vLeI#o{El)`gMw9;pFpM<VHf^VN4GTDh9>U7Xd);', 'mb3kKoGdxQL?v0b5^EZInZsi2e2Tzf@np&AwG&{-j&u*g`T{gG`_Rh)2y)DIqbQ`$U8i=mM_m}@LB?Pmm-1K|7J6SgiXna*mO?!f', 'zL~g{q3IXSV<U#TpwW17Vu)`{o>*v2FUIM|US%Jgoe@>I3l3T3Yg56r6EG5-fl0sM9<7%)6ux!e2QHqZQnE&&OXp?3DK=Y0{i~I$', 'H(1#G)sG<<gDa;{ValyecV+TWA>LCw5%mIGl7EyOf*3N`Ai`?hQJ$38Ies$qR`Aye?BbWn#W1cKZ-T}|b6Zu?;XOus3t=2jjxjss', '|8}RKAw(78^&IdTH;c6$Wha?BMX;4-kMT5q(u}teh6|4^9Z+K86)hTUsADQg-w9jRDF']
_I = ['pu0tRRjYA2tb=cpR?pKTm*85p0T1`tk}&bx#wjm>RF}Q~s*|-#vfQOxg^f)r69khaB5Q9g4hj(EJsap~F;eE8Wkv6ETWdz}VrJX=', 'HF}WT3zjfj^mJgtCYHBly*hEESYuJh8jUk*nUH2J9i@La?6=xuB`g5GdP8lfRsacKw#OyyGhp{4eW3a5x*eA4Qps4tuHHbQwldA9', '!&*k-4X@O()K9==G}TjZDSE@3$-e=l`6j}@`rxs3M2H6M9!;kRC5+yWTZ6I5-SCTMw76AABmVt(jR|(Z%j(|Owb?rZC%6>Fxq=fT', 'DpUIHTJ#7pKrtZgmrRNB$NrCRWomW3L{+A&#3?9!mkQr~R>sT5qgr^bp%{Zy*qzf4kfbt3U#8hJS3XmDw7<sx;^N*44KYU;Mrn{s', '#g)@jviZ+Q*kh`U=pSnLPxy1=3t}>$omM^y8c`LFBRl0Gbx{rOn&al-hR~tVyIX~Y@^mKL+|Dh6)44P(N@87~T|8w$Dbpbe95#v|', ')AP1RITZVy1LQ%#tb_sj<St{};c@)Ve51E5#;z%yYp3qwmiWJx264p3Qv%x}VC4&a^RCGIi_{!&1`(2}J6^9|_C=VPfJbO`S6Hzn', 'lLA1wk2Di3Z&*R4w>PkGo4Y-Ctx8qSS*lgCx-(OC{i8<S@3PrLCjE4w(^bt-cu%zRQFL)}e4?#OkZ4UOAmLSX$^XtrRiT!q?y{=<', 'G*OOcSl_k`A%*&XMntpP6M`#p&e#WO<$Vs7{}#9*?JVXPDi-W(J&1Fm0X%9Hl)8+qCXC#TFMnF|^r#|!id61gso4i-Eu*fdYu1E{', '-N5R`xO{W)0ax1RA#;`o0YmW&R@pxbQDtF`##D=xf^nEz09=D%T|oc*NJbmX6?u9|rsHkdcd<aB#$EU|_03#$OYGH}aHJeLXPqO!', 'xS|~F5wd^<1gf`d3fXRPKgeUl7XxA5DX-hxES<*kO$*}-$8?i=!+uNYzvEB$lYdba?xeyiX>*|gSX~B=I)7z2lICFx-fr)dgHu-w', 'ZFRQ=u>TKA!(nF%G%;`tWpUF8_LyuBf%Z=+gwi9bve6i?7@^A};jRM#uCQ?~3#GnS!=)84C(0jN{HmLk1`Sztc<h&f;hs8y{eE&>', 'I5M>G@=!iiDZc>lyHuBa$k?-o!CfKYM(aby85Gyr3W4?-S`B!)xN=KSnW(%WeTv%RxP0XK>+4RWod^kaZXwQYhwT^G|4h?K${;ll', 'qKG^-g*FHsbO`0;#M{n4X2GSwKeoAx9+9k)t@1uP8?gU=*)<PqO(&FJ!NNC>ABuh|XxO{b$LBZZosqBt$3IV0;hvGRw2$X&#}T9-', 'CJ0TQ0uoF%hc|%)`*7GBaS!O0%y2mLi|O)^o7?GEL!b8st^CH>T)lGQcGicjn4ZUDyGCVNfRz6vGkTHTg3xvKXf9wG^*aDH#gjA0', 'me8$KFn2H&6W55br~DF<(jv%VyCjHjfK&oijw0lB(J7Ics3BTA!PQwx{mN9&3sBd?wGd)C=R@n0`o^0%!_%a}!bBmc+{r?_^=5+P', 'sUT7?jB)c3IN0_)(plhHHtwZo-2;vEq;OW^A+Z~-)|E@ep-4DEi7A-88MtYU(CK&e5cU?qyC3pI1EI#ha4svKO=3vP70#rZCugrl', 'vt+HuZo~d(XrAQ=mS94ZV|jF$ZjPrGz`cURXBYsKFyMQ)yl&F{^U1Y4&*m{vN<I*BGxfD5CPYAd*dEd>nk&m7UwT+10x6hcgU}25', 'oV1nv*A6N8p%Bi_8W~7V9Y0C%PPzn{&6xZMrH8P8=SSWl%9$xk_V%p)TBz0-1RS>};9hca%o;c2QxV``*gY<=5l+g*zfL};?%$~N', 'IjOwznkSn_esT|f8KA7BQBjgyHrqf~z~Sa5']
_K = ['pt~J<(Ux#RsG#zXH7??vnW=)Q4bJ{wD4}oJFq3e*E^6w9>0>oZ#B`A?!mh=0q22;=b8sU=Q|S*GW*=hEHX1KpWMKm0c5{Lb?n?zb', 'kY&G-MTR)RYy_?m+n7x8&9S@;OD!H#zF%-pI;9$sgBK@3f2-DqaO?a8^UB1Ke;UZYdhAT-NqC4^Dt<A;_cohj5D8iVCG@@<&iw=W', '9Ni$7H$PHuNSgoX9$p<J0*H)RKy%gu)g<O=TYdhiMt>=(yAut110r}u=9wTm|1e0MKLYVindwe@j3P)`i!h;r*FkHmdV*$Ru|gA;', 'dprwJ4C(i5#*z<vw!evk<xIj%fY%ucWbMv|`kd$Y%d+qG$#7Q(2F3MPk;Hl~Q4B|A1sZpLw3)i%2wGq5HME*Ra+-ArS4mU%rC~R!', '+`EMY-C(beW067%#5=^=T+j5@OO{Dl7365rC?@A+M7;_#Ey-{1n8QM&2ht4nYq>hH?-)XT^pXT)!13SjM@ujvwl<O#g;_<GVqD&>', '8;6vwb0w@|fOh&%y%t_YWBAN^U9<jy0m~dwM^P40=gq|_KBcJ~yYQLNTfT#WGH88{Hs)ub;u&d(iz4?a1*Ia3C&}1NglHWcXl!rb', '?z3ZYAyFF(Yt6mv`SR(JrXEiw9B|Uue-dT<^e)ZA#hm<cfg=C1&G(ju%`0lrOlW_Er3?qp0G#%RImigmDOg<7U1)J8T~Xb&r(zC9', '5#(asubO$|0&AU(Up&z(L|0g6(1Z#3wd67Y!fX~(4oVgCc1mp{fsv^TekT=_B?NV|BZJL>nN-`ywC!}DQx2G@f0B(lYNDJ0PKFOK', '@w0I}Bm(@^q9q<=>Yv)oZF?{)>m@v-?=~sXKsCXP_2mM)Ae(Gr=P7~{OweRp1m71y&YeAbJnu%|!RK-cf4$N3W?mel0RQs=+^H1E', '8roR3cz%Knj;6I5RbURiNFqxLQ(DIG4P9lI+lb{nGa+Cg*N!hRvy!gA!_Jm#JwLmADS@-GiAq~<X7+hYaCr~X$%y2}2N9V5pJ_$b', 'XnMKdmdZ%HnjWM8b2;{sn2tK13Q3C5cV5iJmP$O3K$}eIGMyI})p23*39{-k2I`aFR_%@q6gcJlg8(@k=|kb7tJA>_B_dmUb7Dgw', 'c*Kdv2UhO']
def _k():
    return hashlib.sha256(b'arisfodeles-publico-v1').digest()
def _d(s):
    k = _k()
    return bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(s)))).decode()
def _blob_template():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_P)))))
    return json.loads(zlib.decompress(data))
def _blob_qwen():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_Q)))))
    return json.loads(zlib.decompress(data))
def _blob_flow():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_F)))))
    return json.loads(zlib.decompress(data))
def _blob_inpaint():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_I)))))
    return json.loads(zlib.decompress(data))
def _blob_krea2():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_K)))))
    return json.loads(zlib.decompress(data))
FPS = 16
SEG_FRAMES = 81
ADVANCE = 76
OVERLAP = SEG_FRAMES - ADVANCE
MIN_POR_SEGMENTO = 22
RESOLUCOES = {'baixa': (0.25, 12), 'media': (0.5, 22), 'alta': (0.75, 34)}
MARGENS = {'apertada': -20, 'normal': 0, 'folgada': 20}
FECHAMENTO_MASCARA = 12
REPARO_PRETO_GERADO = 0.03
REPARO_CLARO_ORIGINAL = 0.2
REPARO_NUCLEO = 3
QWEN_MODELOS = {_d('jY+**#<$95*$;o<KRf'): ('unet_name', _d('sZhN^r?JLk+ZYv<L`%(9v~BGM*J9W(&X)')), _d('n`@DO#<$95*$)'): ('clip_name', _d('sZhN^xvs}ugdb<nUK`jc^Hab)?kUkE)Ps%')), _d('j%J-><+;yi&H'): ('vae_name', _d('sZhN^)v?B7+Zbn+L`%PM;aB-P{C$ae$dH?E?xTCfw^ge'))}
QWEN_NOS = [_d('jY+**#<$95*$;o<KRf'), _d('iBP>k!?ns~*-r`N3mJ%F'), _d('j6$GW&$h^I*cfTh4-~0t;Z?(Hs{')]
PROMPT_FOTO_PADRAO = _d('ibAME>$}b($Q50O4-}Mc@>hl~^&#Flo0yX;rmuL{ze4E|s;|O!)Ll%^4_cRK?Ni8k{65e+o6VGF`=M}z<_Y+H@2JOP-xwIr4+y|;=v~S@x-QT&!rk3v^|CeDwo9Q8;=S1-)EHUAP+Ep&<5!A#@-5aSm(h-3^Qbk#w@JMNs;k3o$q`(_7zxZL;XunOwrt!#-hzoIy0LWMt5ft3;<4LtkX=mA109HTpi{^_x+LB?--6v{@3mo;xl6PU=)K2n(i#}k1zMDE<r2|0_bt(P-Gh>5y83+Exj?-gwDyZh*%(NN1r&^aphnI-x;)S%-re18=%;w!wm|d`>AA*d&KwxV1RacGtP;gF^*Gl))t1pK_@{Q=zg4$d<h+L>&=g<K9utmWpi{^_x;)o7&z{|X|Gr_vszUfl__xL)fD~264Ij}tt`g!lx+2gco0^zz>gHkIy$82l<G;de-4Phj1s8#7r$L54`!Cvio0*(q=;}4pw?m-=s;j_j(oq=G3l5ZM??Hw(=xp9O!qJj#x~_1<_*bx2`LW1j&|OT`3lo%dt`g-n|1HsX&YzHK=&f+l_*An-<n)Vd(_Ku)9uALa^B#sb^=#HT(B0i-_2zfkyk7WD_^gX#(gaV>4+w=P?_7p4|305J)RlxKx{GweyHEIA;=PM;*A!NV9v_%<^+3aQx+~2#(x2UG^rAJzutut1<h|H&oDyD#Ruhe8=U10!x-Hx#)PjyH@}p;#uTQr_@A%1W*aR5P1R0ES<Xgx-x;WP|o0ptu|LQfsu~e~5=Dmw--3d+A3l_k4??A&UwrtEc)|B0N_orvVs86>+@A%tl(+O9H1Qm&N<sODN^=#cT+JuR6x}bd8tU{^-s<y-;-4sg27!Q+g<yM9^=xonB+JcE<`Q~Qbu}Sm~`mn@y(+^$71{0HW=~0L')
FOTO_RESOLUCOES = (512, 640, 768)
FOTO_RESOLUCAO_PADRAO = 640
FOTO_STEPS_FIXO = 25
FOTO_STEPS_PADRAO = FOTO_STEPS_FIXO
FOTO_STEPS = FOTO_STEPS_FIXO

def _f0(valor):
    try:
        valor = int(float(valor))
    except (TypeError, ValueError):
        return FOTO_RESOLUCAO_PADRAO
    return valor if valor in FOTO_RESOLUCOES else FOTO_RESOLUCAO_PADRAO

def _f1(valor=None):
    return FOTO_STEPS_FIXO

def _f2(resolucao, steps=None, **_legado):
    area = (_f0(resolucao) / 512.0) ** 2
    return max(30, int(FOTO_STEPS_FIXO * area * 14.0))
KREA2_FORMATOS = {'pago': (768, 1344), 'feed': (832, 1040)}
KREA2_FORMATO_PADRAO = 'pago'
KREA2_CENAS = 4
KREA2_STEPS = 8
KREA2_SEGUNDOS_POR_CENA = 90
KREA2_NOS = [_d('jcJ{G#<$95*$)'), _d('n`@DO#<$95*$)'), _d('j%J-><+;yi&H'), _d('lt`*h#<$95*$;Kd4j+t2?q1&'), _d('n`@DO-o4Xy`4d~n4j%'), _d('n@F}x<E+AM(iB#}Fdvd=&qvY'), _d('ol2-%^OVYV*%M6e2OEcC'), _d('lXSU4`n1k)'), _d('j%J-}@4Lii*#'), _d('i$<<W!?ns~*#')]
KREA2_LORA_PERSONAGEM_PADRAO = _d('xm2-8xb?tr*&GUq85@RT^jF9#^*+o')
KREA2_LORA_SEGUNDA_PADRAO = _d('mUNzY)sxw0-A`xB1t_6d<wBnZ?0%6X+LxGr|EOl!s#E')
KREA2_FORCA_PERSONAGEM_PADRAO = 0.6
KREA2_FORCA_SEGUNDA_PADRAO = 0.7
KREA2_MODELOS_BASE = [(_d('jcJ{G#<$95*$)'), 'unet_name', _d('vsJxLxQE|&&L3C!3<}s-^HIk&|0t0p+LxGr|EOl!s#E')), (_d('n`@DO#<$95*$)'), 'clip_name', _d('sZhN^xvs}uh#zOc8bZHx<5S8!{$k8F-IR%L^tF1#s{')), (_d('j%J-><+;yi&H'), 'vae_name', _d('sZhN^)v?B7+Zboj3m?vO;Z(yd|02vd$$|'))]
KREA2_MODELOS = KREA2_MODELOS_BASE + [(_d('lt`*h#<$95*$;Kd4j+t2?q1&'), 'lora_name', KREA2_LORA_PERSONAGEM_PADRAO), (_d('lt`*h#<$95*$;Kd4j+t2?q1&'), 'lora_name', KREA2_LORA_SEGUNDA_PADRAO)]

def _f3(valor, padrao, permitir_nenhuma=False):
    if valor is None and permitir_nenhuma:
        return None
    nome = str(valor or '').strip()
    if not nome:
        return padrao
    if permitir_nenhuma and nome.lower() in ('nenhuma', 'none', '-'):
        return None
    if not nome.lower().endswith('.safetensors') or '/' in nome or '\\' in nome or nome.startswith('.'):
        raise ValueError('LoRA inválida. Escolha um arquivo .safetensors da lista.')
    return nome

def _f4(valor, padrao, rotulo='LoRA'):
    texto = str(valor if valor is not None else '').strip().replace(',', '.')
    if not texto:
        return float(padrao)
    try:
        forca = float(texto)
    except ValueError:
        raise ValueError(f'Força da {rotulo} inválida. Use um número entre 0 e 1,5.')
    if not 0.0 <= forca <= 1.5:
        raise ValueError(f'Força da {rotulo} fora da faixa. Use um número entre 0 e 1,5.')
    return forca

def _f5(fields=None):
    fields = fields or {}
    return (_f3(fields.get('lora_personagem'), KREA2_LORA_PERSONAGEM_PADRAO), _f4(fields.get('forca_personagem'), KREA2_FORCA_PERSONAGEM_PADRAO, 'LoRA da personagem'), _f3(fields.get('lora_segunda', KREA2_LORA_SEGUNDA_PADRAO), KREA2_LORA_SEGUNDA_PADRAO, permitir_nenhuma=True), _f4(fields.get('forca_segunda'), KREA2_FORCA_SEGUNDA_PADRAO, 'segunda LoRA'))

def _f6(valor):
    formato = str(valor or '').strip().lower() or KREA2_FORMATO_PADRAO
    if formato not in KREA2_FORMATOS:
        raise ValueError('Formato inválido. Escolha pago ou feed.')
    return formato

def _f7(n_cenas):
    try:
        n_cenas = int(n_cenas)
    except (TypeError, ValueError):
        n_cenas = 1
    return KREA2_SEGUNDOS_POR_CENA * max(1, n_cenas)
_lock = threading.Lock()

def _f8(duration_secs, selected=None, resolucao='media'):
    total = max(1, int(round(float(duration_secs) * FPS)))
    segments = []
    start = 0
    while True:
        cap = min(SEG_FRAMES, total - start)
        segments.append({'skip': start, 'cap': cap})
        if start + cap >= total:
            break
        start += ADVANCE
    if selected is None:
        selected = list(range(1, len(segments) + 1))
    if resolucao not in RESOLUCOES:
        resolucao = 'media'
    megapixels, min_por_segmento = RESOLUCOES[resolucao]
    return {'total_frames': total, 'segments': segments, 'selected_segments': list(selected), 'resolucao': resolucao, 'megapixels': megapixels, 'min_por_segmento': min_por_segmento, 'estimativa_min': 18 + len(selected) * min_por_segmento, 'estimativa_total_min': 18 + len(segments) * min_por_segmento}
AVISO_SEM_ANTERIOR = 'sem o segmento anterior: pode dar salto na emenda/identidade'

def _f9(plan, selected=None):
    if selected is None:
        selected = plan.get('selected_segments') or list(range(1, len(plan['segments']) + 1))
    selected = set(selected)
    slots = []
    for i, s in enumerate(plan['segments']):
        n = i + 1
        sel = n in selected
        sem_anterior = bool(sel and n > 1 and (n - 1 not in selected))
        slots.append({'n': n, 'skip': s['skip'], 'cap': s['cap'], 'inicio_s': round(s['skip'] / FPS, 2), 'fim_s': round((s['skip'] + s['cap']) / FPS, 2), 'selected': sel, 'status': 'aguardando' if sel else 'ignorado', 'sem_anterior': sem_anterior, 'aviso': AVISO_SEM_ANTERIOR if sem_anterior else None, 'arquivo': None})
    return slots
STEPS_POR_SEGMENTO = 6
PCT_ENVIANDO = 1.0
PCT_GERANDO_INICIO = 2.0
PCT_GERANDO_FIM = 92.0
PCT_BAIXANDO = 95.0
PCT_JUNTANDO = 98.0
PCT_TETO = 97.0

def _f10(workflow, selected):
    blocks, _shared = _f37(workflow)
    mapa = {}
    for pos, block in enumerate(blocks[:len(selected)]):
        for nid in block['nodes']:
            node = workflow[nid]
            if node.get('class_type') == _d('lXSU4`n1k)'):
                steps = (node.get('inputs') or {}).get('steps')
                mapa[str(nid)] = (pos, int(steps) if isinstance(steps, (int, float)) and steps > 0 else STEPS_POR_SEGMENTO)
    return mapa

class ProgressTracker:

    def __init__(self, selected, samplers):
        self.selected = list(selected)
        self.samplers = dict(samplers)
        self.steps_por_pos = [STEPS_POR_SEGMENTO] * len(self.selected)
        for pos, steps in self.samplers.values():
            if 0 <= pos < len(self.steps_por_pos):
                self.steps_por_pos[pos] = steps
        self.total_passos = sum(self.steps_por_pos) or 1
        self.passos = 0.0
        self.segmento_pos = None
        self.fonte = None
        self._lock = threading.Lock()

    def _passos_antes(self, pos):
        return sum(self.steps_por_pos[:pos])

    def handle_message(self, msg):
        if not isinstance(msg, dict):
            return False
        tipo = msg.get('type')
        data = msg.get('data') or {}
        if tipo == 'progress_state':
            nodes = data.get('nodes') or {}
            mudou = False
            for nid, estado in nodes.items():
                if str(nid) not in self.samplers or not isinstance(estado, dict):
                    continue
                if estado.get('state') == 'finished':
                    mudou |= self.handle_message({'type': 'executed', 'data': {'node': nid}})
                elif estado.get('value') is not None:
                    mudou |= self.handle_message({'type': 'progress', 'data': {'node': nid, 'value': estado.get('value'), 'max': estado.get('max')}})
            return mudou
        node = data.get('node')
        if node is None or str(node) not in self.samplers:
            return False
        pos, steps = self.samplers[str(node)]
        with self._lock:
            antes = (self.passos, self.segmento_pos)
            if tipo == 'progress':
                try:
                    value = float(data.get('value') or 0)
                    maximo = float(data.get('max') or steps)
                except (TypeError, ValueError):
                    return False
                frac = min(1.0, max(0.0, value / maximo)) if maximo else 0.0
                equiv = self._passos_antes(pos) + frac * self.steps_por_pos[pos]
                self.passos = max(self.passos, equiv)
                self.segmento_pos = pos
            elif tipo == 'executing':
                self.segmento_pos = pos
                self.passos = max(self.passos, float(self._passos_antes(pos)))
            elif tipo == 'executed':
                self.segmento_pos = pos
                self.passos = max(self.passos, float(self._passos_antes(pos) + self.steps_por_pos[pos]))
            else:
                return False
            self.fonte = 'websocket'
            return (self.passos, self.segmento_pos) != antes

    def snapshot(self):
        with self._lock:
            return {'passos': round(self.passos, 3), 'total_passos': self.total_passos, 'segmento_pos': self.segmento_pos, 'fonte': self.fonte}

def _f11(job, now=None):
    now = time.time() if now is None else now
    status = job.get('status')
    plano = job.get('plano') or {}
    selected = job.get('selected_segments') or plano.get('selected_segments') or []
    total_segs = len(plano.get('segments') or []) or len(selected)
    estimativa_s = int((plano.get('estimativa_min') or len(selected) * MIN_POR_SEGMENTO) * 60)
    iniciado = job.get('iniciado_em')
    terminado = job.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    if iniciado is not None:
        elapsed = max(0.0, (terminado or now) - iniciado)
    else:
        elapsed = 0.0
    ws = job.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    pos = ws.get('segmento_pos')
    if status == 'pronto':
        percent, etapa = (100.0, 'pronto')
    elif status in ('erro', 'cancelado'):
        percent = float((job.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'enviando arquivos')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando segmentos')
    elif status == 'juntando':
        percent, etapa = (PCT_JUNTANDO, 'juntando segmentos')
    elif status == 'gerando':
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac
            if estimativa_s:
                piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
                percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s) if estimativa_s else 0.0
            percent = min(PCT_TETO, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
        if pos is not None and selected:
            etapa = f'gerando segmento {pos + 1} de {len(selected)}'
            if len(selected) > 1 or selected[0] != 1:
                etapa += f' (SEG{selected[pos]})' if pos < len(selected) else ''
        else:
            etapa = 'gerando'
    else:
        percent, etapa = (0.0, status or '')
    if status == 'pronto':
        restante = 0
    elif percent > 3 and elapsed > 10 and (status in ('gerando', 'baixando', 'juntando')):
        restante = max(0, int(elapsed * (100.0 - percent) / percent))
    else:
        restante = max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'segmento_pos': pos, 'segmentos_selecionados': len(selected), 'segmentos_total': total_segs, 'fonte': fonte}

class CheckTracker:

    def __init__(self, sam3_ids):
        self.sam3 = {str(i) for i in sam3_ids}
        self.passos = 0.0
        self.total_passos = 0
        self.fonte = None
        self._lock = threading.Lock()

    def handle_message(self, msg):
        if not isinstance(msg, dict):
            return False
        tipo = msg.get('type')
        data = msg.get('data') or {}
        itens = []
        if tipo == 'progress' and str(data.get('node')) in self.sam3:
            itens = [(data.get('value'), data.get('max'))]
        elif tipo == 'progress_state':
            for nid, estado in (data.get('nodes') or {}).items():
                if str(nid) in self.sam3 and isinstance(estado, dict):
                    itens.append((estado.get('value'), estado.get('max')))
        mudou = False
        with self._lock:
            for value, maximo in itens:
                try:
                    value, maximo = (float(value or 0), float(maximo or 0))
                except (TypeError, ValueError):
                    continue
                if maximo > self.total_passos:
                    self.total_passos = int(maximo)
                    mudou = True
                if value > self.passos:
                    self.passos = value
                    mudou = True
            if itens:
                self.fonte = 'websocket'
        return mudou

    def snapshot(self):
        with self._lock:
            return {'passos': self.passos, 'total_passos': self.total_passos, 'fonte': self.fonte}

def _f12(check, now=None):
    now = time.time() if now is None else now
    status = check.get('status')
    iniciado = check.get('iniciado_em')
    terminado = check.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = max(60, int((check.get('duracao') or 5) * 10))
    ws = check.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'máscara conferida')
    elif status in ('erro', 'cancelado'):
        percent = float((check.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'enviando arquivos')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando a máscara')
    else:
        etapa = 'conferindo a máscara (tracking SAM3)'
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac
            piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
            percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s)
            percent = min(PCT_GERANDO_FIM, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
    restante = 0 if status == 'pronto' else max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'fonte': fonte}

def _f13(check):
    if not check:
        return check
    check = dict(check)
    check['progresso'] = _f12(check)
    return check

class FotoTracker:

    def __init__(self, sampler_ids, total_passos=FOTO_STEPS_PADRAO, passos_fixos=True):
        self.samplers = {str(i) for i in sampler_ids}
        self.passos = 0.0
        self.total_passos = _f1(total_passos) if passos_fixos else int(total_passos)
        self.fonte = None
        self._lock = threading.Lock()

    def handle_message(self, msg):
        if not isinstance(msg, dict):
            return False
        tipo = msg.get('type')
        data = msg.get('data') or {}
        itens = []
        if tipo == 'progress' and str(data.get('node')) in self.samplers:
            itens = [(data.get('value'), data.get('max'))]
        elif tipo == 'progress_state':
            for nid, estado in (data.get('nodes') or {}).items():
                if str(nid) in self.samplers and isinstance(estado, dict):
                    itens.append((estado.get('value'), estado.get('max')))
        elif tipo == 'executed' and str(data.get('node')) in self.samplers:
            itens = [(self.total_passos, self.total_passos)]
        mudou = False
        with self._lock:
            for value, maximo in itens:
                try:
                    value, maximo = (float(value or 0), float(maximo or 0))
                except (TypeError, ValueError):
                    continue
                if maximo:
                    self.total_passos = int(maximo)
                if value > self.passos:
                    self.passos = value
                    mudou = True
            if itens:
                self.fonte = 'websocket'
        return mudou

    def snapshot(self):
        with self._lock:
            return {'passos': self.passos, 'total_passos': self.total_passos, 'fonte': self.fonte}

def _f14(foto, now=None):
    now = time.time() if now is None else now
    status = foto.get('status')
    iniciado = foto.get('iniciado_em')
    terminado = foto.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = _f2(foto.get('resolucao'), foto.get('steps'))
    ws = foto.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'foto pronta')
    elif status in ('erro', 'cancelado'):
        percent = float((foto.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'enviando as fotos')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando a foto')
    else:
        etapa = 'colocando a modelo no cenário do frame'
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac
            piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
            percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s)
            percent = min(PCT_GERANDO_FIM, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
    restante = 0 if status == 'pronto' else max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'fonte': fonte}

def _f15(foto):
    if not foto:
        return foto
    foto = dict(foto)
    foto['progresso'] = _f14(foto)
    return foto

class Krea2Tracker:

    def __init__(self, sampler_ids, passos_por_cena=KREA2_STEPS):
        self.samplers = {str(i) for i in sampler_ids}
        self.passos_por_cena = int(passos_por_cena)
        self.total_passos = self.passos_por_cena * max(1, len(self.samplers))
        self._por_no = {}
        self.fonte = None
        self._lock = threading.Lock()

    def handle_message(self, msg):
        if not isinstance(msg, dict):
            return False
        tipo = msg.get('type')
        data = msg.get('data') or {}
        itens = []
        if tipo == 'progress' and str(data.get('node')) in self.samplers:
            itens = [(str(data.get('node')), data.get('value'))]
        elif tipo == 'progress_state':
            for nid, estado in (data.get('nodes') or {}).items():
                if str(nid) in self.samplers and isinstance(estado, dict):
                    itens.append((str(nid), estado.get('value')))
        elif tipo == 'executed' and str(data.get('node')) in self.samplers:
            itens = [(str(data.get('node')), self.passos_por_cena)]
        mudou = False
        with self._lock:
            for nid, value in itens:
                try:
                    value = float(value or 0)
                except (TypeError, ValueError):
                    continue
                value = min(float(self.passos_por_cena), max(0.0, value))
                if value > self._por_no.get(nid, 0.0):
                    self._por_no[nid] = value
                    mudou = True
            if itens:
                self.fonte = 'websocket'
        return mudou

    def snapshot(self):
        with self._lock:
            return {'passos': sum(self._por_no.values()), 'total_passos': self.total_passos, 'fonte': self.fonte}

def _f16(krea2, now=None):
    now = time.time() if now is None else now
    status = krea2.get('status')
    iniciado = krea2.get('iniciado_em')
    terminado = krea2.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    cenas = krea2.get('cenas') or []
    estimativa_s = _f7(len(cenas) if cenas else 1)
    ws = krea2.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'fotos prontas')
    elif status in ('erro', 'cancelado'):
        percent = float((krea2.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'preparando as cenas')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando as fotos')
    else:
        etapa = 'gerando as fotos'
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac
            piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
            percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s)
            percent = min(PCT_GERANDO_FIM, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
    restante = 0 if status == 'pronto' else max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'fonte': fonte}

def _f17(krea2):
    if not krea2:
        return krea2
    krea2 = dict(krea2)
    krea2['progresso'] = _f16(krea2)
    return krea2

def _f18(explicito=True):
    return 240 if explicito else 150

def _f19(flow, now=None):
    now = time.time() if now is None else now
    status = flow.get('status')
    iniciado = flow.get('iniciado_em')
    terminado = flow.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = _f18(flow.get('explicito', True))
    ws = flow.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'Preparar Flow pronto')
    elif status in ('erro', 'cancelado'):
        percent = float((flow.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'enviando o frame')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando máscara, guia e prompt')
    else:
        etapa = 'cobrindo com cropped + short e montando guia e prompt' if flow.get('explicito', True) else 'montando máscara, guia e prompt'
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + 55.0 * frac
            piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
            percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s)
            percent = min(PCT_GERANDO_FIM, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
    restante = 0 if status == 'pronto' else max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'fonte': fonte}

def _f20(flow):
    if not flow:
        return flow
    flow = dict(flow)
    flow['progresso'] = _f19(flow)
    return flow

def _f21():
    return 180

def _f22(inpaint, now=None):
    now = time.time() if now is None else now
    status = inpaint.get('status')
    iniciado = inpaint.get('iniciado_em')
    terminado = inpaint.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = _f21()
    ws = inpaint.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'inpaint pronto')
    elif status in ('erro', 'cancelado'):
        percent = float((inpaint.get('progresso') or {}).get('percent') or 0)
        etapa = status
    elif status == 'enviando':
        percent, etapa = (PCT_ENVIANDO, 'enviando a foto com a máscara')
    elif status == 'baixando':
        percent, etapa = (PCT_BAIXANDO, 'baixando as opções')
    else:
        etapa = 'gerando as opções do inpaint'
        if ws.get('fonte') == 'websocket' and ws.get('total_passos'):
            frac = min(1.0, float(ws.get('passos') or 0) / ws['total_passos'])
            percent = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac
            piso = PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * min(1.0, elapsed / estimativa_s)
            percent = max(percent, min(PCT_GERANDO_FIM, piso))
        else:
            fonte = 'estimativa'
            frac = min(1.0, elapsed / estimativa_s)
            percent = min(PCT_GERANDO_FIM, PCT_GERANDO_INICIO + (PCT_GERANDO_FIM - PCT_GERANDO_INICIO) * frac)
    restante = 0 if status == 'pronto' else max(0, int(estimativa_s - elapsed))
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'fonte': fonte}

def _f23(inpaint):
    if not inpaint:
        return inpaint
    inpaint = dict(inpaint)
    inpaint['progresso'] = _f22(inpaint)
    return inpaint

def _f24(job):
    if not job:
        return job
    job = dict(job)
    job['progresso'] = _f11(job)
    return job

def _f25(client_id):
    u = urllib.parse.urlparse(COMFY)
    scheme = 'wss' if u.scheme == 'https' else 'ws'
    host = u.hostname or '127.0.0.1'
    port = u.port or (443 if scheme == 'wss' else 80)
    return (scheme, host, port, f'/ws?clientId={urllib.parse.quote(client_id)}')

def _f26(sock, host, port, path):
    key = base64.b64encode(os.urandom(16)).decode()
    req = f'GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'
    sock.sendall(req.encode())
    buf = b''
    while b'\r\n\r\n' not in buf:
        chunk = sock.recv(4096)
        if not chunk:
            raise ConnectionError('ComfyUI fechou no handshake do websocket')
        buf += chunk
        if len(buf) > 65536:
            raise ConnectionError('handshake do websocket grande demais')
    head, resto = buf.split(b'\r\n\r\n', 1)
    if b' 101' not in head.split(b'\r\n', 1)[0]:
        raise ConnectionError(f'websocket recusado: {head.splitlines()[0]!r}')
    esperado = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
    if esperado.encode() not in head:
        raise ConnectionError('Sec-WebSocket-Accept nao confere')
    return resto

def _f27(f, n, resto):
    data = resto[:n]
    resto = resto[n:]
    while len(data) < n:
        chunk = f.read(n - len(data))
        if not chunk:
            raise ConnectionError('websocket fechado')
        data += chunk
    return (data, resto)

def _f28(f, resto=b''):
    head, resto = _f27(f, 2, resto)
    fin = bool(head[0] & 128)
    opcode = head[0] & 15
    masked = bool(head[1] & 128)
    length = head[1] & 127
    if length == 126:
        raw, resto = _f27(f, 2, resto)
        length = struct.unpack('>H', raw)[0]
    elif length == 127:
        raw, resto = _f27(f, 8, resto)
        length = struct.unpack('>Q', raw)[0]
    mask = b''
    if masked:
        mask, resto = _f27(f, 4, resto)
    payload, resto = _f27(f, length, resto) if length else (b'', resto)
    if masked:
        payload = bytes((b ^ mask[i % 4] for i, b in enumerate(payload)))
    return (fin, opcode, payload, resto)

def _f29(sock, opcode, payload=b''):
    mask = os.urandom(4)
    head = bytes([128 | opcode])
    if len(payload) < 126:
        head += bytes([128 | len(payload)])
    elif len(payload) < 65536:
        head += bytes([128 | 126]) + struct.pack('>H', len(payload))
    else:
        head += bytes([128 | 127]) + struct.pack('>Q', len(payload))
    masked = bytes((b ^ mask[i % 4] for i, b in enumerate(payload)))
    sock.sendall(head + mask + masked)

class _SocketReader:

    def __init__(self, sock):
        self.sock = sock
        self.buf = b''

    def read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                break
            self.buf += chunk
        data, self.buf = (self.buf[:n], self.buf[n:])
        return data

class ComfyWSListener:

    def __init__(self, client_id, tracker, on_update):
        self.client_id = client_id
        self.tracker = tracker
        self.on_update = on_update
        self.connected = threading.Event()
        self.failed = threading.Event()
        self._stop = threading.Event()
        self._sock = None
        self._thread = None

    def start(self, wait_secs=2.5):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self.connected.wait(wait_secs)
        return self.connected.is_set() and (not self.failed.is_set())

    def stop(self):
        self._stop.set()
        if self._sock is not None:
            try:
                self._sock.close()
            except Exception:
                pass

    def _run(self):
        try:
            scheme, host, port, path = _f25(self.client_id)
            sock = socket.create_connection((host, port), timeout=5)
            if scheme == 'wss':
                sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            self._sock = sock
            resto = _f26(sock, host, port, path)
            self.connected.set()
            sock.settimeout(None)
            f = _SocketReader(sock)
            fragmentos = b''
            while not self._stop.is_set():
                fin, opcode, payload, resto = _f28(f, resto)
                if opcode == 8:
                    break
                if opcode == 9:
                    _f29(sock, 10, payload)
                    continue
                if opcode in (1, 0):
                    fragmentos += payload
                    if not fin:
                        continue
                    texto, fragmentos = (fragmentos, b'')
                    try:
                        msg = json.loads(texto.decode('utf-8', 'replace'))
                    except Exception:
                        continue
                    if self.tracker.handle_message(msg):
                        self.on_update(self.tracker.snapshot())
        except Exception:
            self.failed.set()
        finally:
            self.connected.set()
            if self._sock is not None:
                try:
                    self._sock.close()
                except Exception:
                    pass

def _f30():
    return _blob_template()

def _f31(node):
    return str((node.get('_meta') or {}).get('title') or '')

def _f32(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], (str, int))

def _f33(tpl):
    erros, avisos, contagem = ([], [], {})
    if not isinstance(tpl, dict):
        return {'ok': False, 'erros': ['O arquivo não é um JSON de workflow válido.'], 'avisos': [], 'contagem': {}, 'segmentos': 0}
    if 'nodes' in tpl and isinstance(tpl.get('nodes'), list):
        return {'ok': False, 'erros': ['Esse arquivo está no formato visual (UI) do ComfyUI, não no formato API. Exporte de novo pelo menu do workflow usando a opção de exportar em formato API (veja o COMO-USAR.txt).'], 'avisos': [], 'contagem': {}, 'segmentos': 0}
    for node in tpl.values():
        if isinstance(node, dict) and node.get('class_type'):
            contagem[node['class_type']] = contagem.get(node['class_type'], 0) + 1
    if not contagem:
        erros.append('Nenhum nó encontrado. Isso não parece um workflow exportado em formato API.')
    criticos = {_d('lt{Tt!?ns~*#'): 'nó da imagem de referência (LoadImage)', _d('j&F-_#<$95>J(hU1p'): 'nó do vídeo original (VHS_LoadVideo)', _d('lXSU4`n1k)'): _d('lXSU4`n1k)'), _d('j&F-_+_BGR(>_<q2osKC'): 'nó que salva o vídeo (VHS_VideoCombine)'}
    for cls, nome in criticos.items():
        if not contagem.get(cls):
            erros.append(f'Faltando: {nome}. Confira se exportou o workflow certo, já com a fila vazia.')
    positivos = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('n`@DO-o4Xy`4d~n4j%') and ('positive' in _f31(n).lower())]
    if not positivos:
        avisos.append("Não achei o CLIPTextEncode com título contendo 'Positive'; o campo de prompt da interface não terá efeito.")
    replace = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('h*hyd<E+AT**{mv1|NZG') and ('replace' in _f31(n).lower())]
    if not replace:
        avisos.append('Não achei o PrimitiveBoolean com título REPLACE; o botão Replacement/Animation não terá efeito.')
    if not contagem.get(_d('k4Cn9$(iC#=n`(u4j+#')):
        avisos.append(_d('mgIXts=3H&*%TPbsmZ`l;av3^+XeFj)Tfkh|EVsPyGXW4<EqLc&lnhF!&;4E^Iyq%^=!yE$(oyI^|3YOn`V(?r|N|'))
    segs = _f34(tpl)
    combines_total = contagem.get(_d('j&F-_+_BGR(>_<q2osKC'), 0)
    segmento_unico = combines_total == 1
    if combines_total > 1 and (not segs):
        avisos.append(_d('mgIXts=3H&*%TPW1s8&D?pM`$`6JSI)t-=Ux|LS<k!$J#*`4fchh0m;2U>}A^Ie8Gx+T#g-h-QJ`J*-18-%wH>9@sk*&0p4N*R)F;XsBq>1@n9)P;^K{-ZU;y+E}}<gCOZ-3Uy`2OE@b<5SB#^f=mi'))
    return {'ok': not erros, 'erros': erros, 'avisos': avisos, 'contagem': contagem, 'segmentos': len(segs) or (1 if segmento_unico else 0), 'slots_dinamicos': bool(segs) or segmento_unico}

def _f34(tpl):
    achados = []
    for nid, node in tpl.items():
        if not isinstance(node, dict) or node.get('class_type') != _d('j&F-_+_BGR(>_<q2osKC'):
            continue
        texto = _f31(node) + ' ' + str((node.get('inputs') or {}).get('filename_prefix', ''))
        m = re.search('SEG(?:MENTO)?\\s*-?\\s*(\\d+)', texto, re.I)
        if m:
            achados.append((int(m.group(1)), str(nid)))
    return [nid for _, nid in sorted(achados)]

def _f35(tpl, start_id, stop_at_previous=False):
    seen, stack = (set(), [str(start_id)])
    while stack:
        nid = stack.pop()
        if nid in seen or nid not in tpl:
            continue
        seen.add(nid)
        node = tpl[nid]
        for name, v in (node.get('inputs') or {}).items():
            if stop_at_previous and name == 'previous_frames' and (node.get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#')):
                continue
            if _f32(v):
                stack.append(str(v[0]))
    return seen

def _f36(tpl, start_id):
    filhos = {}
    for nid, node in tpl.items():
        for v in (node.get('inputs') or {}).values():
            if _f32(v):
                filhos.setdefault(str(v[0]), set()).add(str(nid))
    seen, stack = (set(), [str(start_id)])
    while stack:
        nid = stack.pop()
        if nid in seen:
            continue
        seen.add(nid)
        stack.extend(filhos.get(nid, ()))
    return seen

def _f37(tpl):
    combines = _f34(tpl)
    if not combines:
        todos = [str(nid) for nid, n in tpl.items() if isinstance(n, dict) and n.get('class_type') == _d('j&F-_+_BGR(>_<q2osKC')]
        combines = todos if len(todos) == 1 else []
    if len(combines) == 1:
        closure = _f35(tpl, combines[0], stop_at_previous=True)
        loads = [nid for nid in closure if tpl[nid].get('class_type') == _d('j&F-_#<$95>J(hU1p')]
        if len(loads) == 1:
            por_segmento = _f36(tpl, loads[0]) & closure | {loads[0]}
            return ([{'combine': combines[0], 'nodes': por_segmento}], closure - por_segmento)
    closures = [_f35(tpl, cid, stop_at_previous=True) for cid in combines]
    contagem = {}
    for closure in closures:
        for nid in closure:
            contagem[nid] = contagem.get(nid, 0) + 1
    shared = {nid for nid, c in contagem.items() if c > 1}
    blocks = [{'combine': cid, 'nodes': closure - shared} for cid, closure in zip(combines, closures)]
    return (blocks, shared)

def _f38(title, seg_n, skip=None):

    def troca(m):
        return f'{m.group(1)}{seg_n}'
    title = re.sub('(SEG(?:MENTO)?\\s*-?\\s*)\\d+', troca, title, flags=re.I)
    if skip is not None:
        title = re.sub('(skip\\s*)\\d+', f'\\g<1>{skip}', title, flags=re.I)
    return title

def _f39(tpl, block):
    for nid in block['nodes']:
        if tpl[nid].get('class_type') == _d('j%J-}@4Lii*#'):
            return nid
    images = (tpl[block['combine']].get('inputs') or {}).get('images')
    return str(images[0]) if _f32(images) else None

def _f40(tpl, source_block, prev_vae_id, seg_n, seg_plan):
    numericos = [int(nid) for nid in tpl if str(nid).isdigit()]
    proximo = max(numericos) + 1 if numericos else 1
    ordenados = sorted(source_block['nodes'], key=lambda n: (0, int(n)) if str(n).isdigit() else (1, str(n)))
    id_map = {}
    for nid in ordenados:
        while str(proximo) in tpl or str(proximo) in id_map.values():
            proximo += 1
        id_map[nid] = str(proximo)
        proximo += 1
    for nid, novo_id in id_map.items():
        node = copy.deepcopy(tpl[nid])
        for name, v in (node.get('inputs') or {}).items():
            if _f32(v) and str(v[0]) in id_map:
                node['inputs'][name] = [id_map[str(v[0])], v[1]]
        if _f31(node):
            node.setdefault('_meta', {})['title'] = _f38(_f31(node), seg_n, seg_plan['skip'])
        tpl[novo_id] = node
    if prev_vae_id is not None:
        for novo_id in id_map.values():
            if tpl[novo_id].get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#'):
                tpl[novo_id].setdefault('inputs', {})['previous_frames'] = [prev_vae_id, 0]
    return {'combine': id_map[source_block['combine']], 'nodes': set(id_map.values())}

def _f41(tpl, prefixo):
    n = 1
    while f'{prefixo}{n}' in tpl:
        n += 1
    return f'{prefixo}{n}'

def _f42(tpl, mask_link, prefixo):
    tomask = _f41(tpl, prefixo + 'tomask')
    tpl[tomask] = {'class_type': _d('kxIEp?~KGx-40U'), 'inputs': {'image': list(mask_link), 'channel': 'red'}, '_meta': {'title': 'Margem: mascara colorida -> binaria'}}
    inv = _f41(tpl, prefixo + 'inv')
    tpl[inv] = {'class_type': _d('kx8yf_^jq*&lU'), 'inputs': {'mask': [tomask, 0]}, '_meta': {'title': 'Margem: pessoa = 1'}}
    return [inv, 0]

def _f43(tpl, binaria, prefixo):
    fecha = _f41(tpl, prefixo + 'fecha')
    tpl[fecha] = {'class_type': _d('pH;V5$GO;P'), 'inputs': {'mask': binaria, 'expand': FECHAMENTO_MASCARA, 'tapered_corners': True}, '_meta': {'title': f'Limpeza da mascara: fechar buracos (+{FECHAMENTO_MASCARA}px)'}}
    volta = _f41(tpl, prefixo + 'volta')
    tpl[volta] = {'class_type': _d('pH;V5$GO;P'), 'inputs': {'mask': [fecha, 0], 'expand': -FECHAMENTO_MASCARA, 'tapered_corners': True}, '_meta': {'title': f'Limpeza da mascara: voltar ao tamanho (-{FECHAMENTO_MASCARA}px)'}}
    return [volta, 0]

def _f44(tpl, mask_link, expand, prefixo):
    binaria = _f43(tpl, _f42(tpl, mask_link, prefixo), prefixo)
    limpa = binaria
    if expand:
        grow = _f41(tpl, prefixo + 'grow')
        tpl[grow] = {'class_type': _d('pH;V5$GO;P'), 'inputs': {'mask': binaria, 'expand': int(expand), 'tapered_corners': True}, '_meta': {'title': f'Margem da mascara ({expand:+d}px)'}}
        binaria = [grow, 0]
    size = _f41(tpl, prefixo + 'size')
    tpl[size] = {'class_type': _d('pF*r==ef*h?-WA9'), 'inputs': {'image': list(mask_link)}, '_meta': {'title': 'Margem: tamanho da mascara'}}
    branco = _f41(tpl, prefixo + 'branco')
    tpl[branco] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 16777215}, '_meta': {'title': 'Margem: fundo branco'}}
    azul = _f41(tpl, prefixo + 'azul')
    tpl[azul] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 255}, '_meta': {'title': 'Margem: pessoa azul'}}
    comp = _f41(tpl, prefixo + 'comp')
    tpl[comp] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': [branco, 0], 'source': [azul, 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': binaria}, '_meta': {'title': 'Mascara colorida limpa (com margem)'}}
    return ([comp, 0], binaria, limpa)

def _f45(tpl, imagem, canal, prefixo, titulo):
    nid = _f41(tpl, prefixo)
    tpl[nid] = {'class_type': _d('kxIEp?~KGx-40U'), 'inputs': {'image': list(imagem), 'channel': canal}, '_meta': {'title': titulo}}
    return [nid, 0]

def _f46(tpl, mascara, valor, prefixo, titulo):
    nid = _f41(tpl, prefixo)
    tpl[nid] = {'class_type': 'ThresholdMask', 'inputs': {'mask': list(mascara), 'value': valor}, '_meta': {'title': titulo}}
    return [nid, 0]

def _f47(tpl, mascara, prefixo, titulo):
    nid = _f41(tpl, prefixo)
    tpl[nid] = {'class_type': _d('kx8yf_^jq*&lU'), 'inputs': {'mask': list(mascara)}, '_meta': {'title': titulo}}
    return [nid, 0]

def _f48(tpl, destino, fonte, operacao, prefixo, titulo):
    nid = _f41(tpl, prefixo)
    tpl[nid] = {'class_type': 'MaskComposite', 'inputs': {'destination': list(destino), 'source': list(fonte), 'x': 0, 'y': 0, 'operation': operacao}, '_meta': {'title': titulo}}
    return [nid, 0]

def _f49(tpl, mascara, expand, prefixo, titulo):
    nid = _f41(tpl, prefixo)
    tpl[nid] = {'class_type': _d('pH;V5$GO;P'), 'inputs': {'mask': list(mascara), 'expand': int(expand), 'tapered_corners': True}, '_meta': {'title': titulo}}
    return [nid, 0]

def _f50(tpl, *, gerado, original, mascara_pessoa, prefixo):
    p = prefixo + 'rep'
    escuro = None
    for canal in ('red', 'green', 'blue'):
        m = _f45(tpl, gerado, canal, p + 'g' + canal[0], f'Reparo: gerado canal {canal}')
        m = _f46(tpl, m, REPARO_PRETO_GERADO, p + 'gt' + canal[0], 'Reparo: gerado claro (acima do preto)')
        m = _f47(tpl, m, p + 'gi' + canal[0], 'Reparo: gerado quase preto neste canal')
        escuro = m if escuro is None else _f48(tpl, escuro, m, 'multiply', p + 'gm', 'Reparo: gerado quase preto (3 canais)')
    claro = None
    for canal in ('red', 'green', 'blue'):
        m = _f45(tpl, original, canal, p + 'o' + canal[0], f'Reparo: original canal {canal}')
        m = _f46(tpl, m, REPARO_CLARO_ORIGINAL, p + 'ot' + canal[0], 'Reparo: original claro neste canal')
        claro = m if claro is None else _f48(tpl, claro, m, 'add', p + 'om', 'Reparo: original claro (algum canal)')
    pessoa = _f46(tpl, mascara_pessoa, 0.5, p + 'pessoa', 'Reparo: dentro da pessoa')
    reparo = _f48(tpl, escuro, claro, 'multiply', p + 'ec', 'Reparo: preto novo sobre claro')
    reparo = _f48(tpl, reparo, pessoa, 'multiply', p + 'ecp', 'Reparo: fragmento dentro da pessoa')
    nucleo = _f49(tpl, reparo, -REPARO_NUCLEO, p + 'encolhe', 'Reparo: nucleo solido (encolhe)')
    nucleo = _f49(tpl, nucleo, REPARO_NUCLEO, p + 'volta', 'Reparo: nucleo solido (volta)')
    nucleo = _f49(tpl, nucleo, 16, p + 'alcance', 'Reparo: alcance da mancha')
    mancha = _f49(tpl, reparo, 2, p + 'borda', 'Reparo: mancha com borda')
    reparo = _f48(tpl, nucleo, mancha, 'multiply', p + 'mancha', 'Reparo: mancha solida inteira')
    reparo = _f49(tpl, reparo, 6, p + 'fecha', 'Reparo: fechar bolinhas (+6px)')
    reparo = _f49(tpl, reparo, -6, p + 'desfecha', 'Reparo: fechar bolinhas (-6px)')
    feather = _f41(tpl, p + 'feather')
    tpl[feather] = {'class_type': _d('o<g}>;=S2V-40U'), 'inputs': {'mask': reparo, 'left': 3, 'top': 3, 'right': 3, 'bottom': 3}, '_meta': {'title': 'Reparo: borda suave 3'}}
    return [feather, 0]

def _f51(tpl, *, gerado, original, mascara, prefixo, replace=True):
    size = _f41(tpl, prefixo + 'fsize')
    tpl[size] = {'class_type': _d('pF*r==ef*h?-WA9'), 'inputs': {'image': list(gerado)}, '_meta': {'title': 'Final: tamanho do gerado'}}
    orig = _f41(tpl, prefixo + 'forig')
    tpl[orig] = {'class_type': 'ImageScale', 'inputs': {'image': list(original), 'upscale_method': 'lanczos', 'width': [size, 0], 'height': [size, 1], 'crop': 'disabled'}, '_meta': {'title': 'Final: frames originais no tamanho'}}
    mimg = _f41(tpl, prefixo + 'fmimg')
    tpl[mimg] = {'class_type': _d('l}4*X-nZg!-5Om'), 'inputs': {'mask': list(mascara)}, '_meta': {'title': 'Final: mascara -> imagem'}}
    mscale = _f41(tpl, prefixo + 'fmscale')
    tpl[mscale] = {'class_type': 'ImageScale', 'inputs': {'image': [mimg, 0], 'upscale_method': 'bilinear', 'width': [size, 0], 'height': [size, 1], 'crop': 'disabled'}, '_meta': {'title': 'Final: mascara no tamanho'}}
    mbin = _f41(tpl, prefixo + 'fmbin')
    tpl[mbin] = {'class_type': _d('kxIEp?~KGx-40U'), 'inputs': {'image': [mscale, 0], 'channel': 'red'}, '_meta': {'title': 'Final: mascara binaria'}}
    base = list(gerado)
    if replace:
        feather = _f41(tpl, prefixo + 'ffeather')
        tpl[feather] = {'class_type': _d('o<g}>;=S2V-40U'), 'inputs': {'mask': [mbin, 0], 'left': 6, 'top': 6, 'right': 6, 'bottom': 6}, '_meta': {'title': 'Final: borda suave 6'}}
        comp = _f41(tpl, prefixo + 'fcomp')
        tpl[comp] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': [orig, 0], 'source': list(gerado), 'x': 0, 'y': 0, 'resize_source': False, 'mask': [feather, 0]}, '_meta': {'title': 'Final: gerado sobre o original (sem preto da margem)'}}
        base = [comp, 0]
    reparo = _f50(tpl, gerado=base, original=[orig, 0], mascara_pessoa=[mbin, 0], prefixo=prefixo)
    final = _f41(tpl, prefixo + 'freparo')
    tpl[final] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': base, 'source': [orig, 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': reparo}, '_meta': {'title': 'Final: reparar fragmentos pretos dentro da pessoa'}}
    return [final, 0]

def _f52(tpl, *, video_name, ref_name, replace, margem='folgada'):
    expand = MARGENS.get(margem, MARGENS['folgada'])
    tpl = copy.deepcopy(tpl)
    coloridas = [nid for nid, n in tpl.items() if n.get('class_type') == _d('i)5K*#_H&8&=N|*4mW{x>i')]
    if not coloridas:
        raise ValueError(_d('j6$_v=DFWzoDN;eN-3j8$$pd?^&rqC-j%Rw>8&r8wnn!P?zxL{-49uZ2^EfE<v`CXx-FkN+Jc^H=%+g'))
    colorida = coloridas[0]
    keep = _f35(tpl, colorida)
    tpl = {nid: n for nid, n in tpl.items() if nid in keep}
    load_video = None
    for node in tpl.values():
        cls, inputs = (node.get('class_type'), node.setdefault('inputs', {}))
        if cls == _d('j&F-_#<$95>J(hU1p'):
            inputs['video'] = video_name
            inputs['frame_load_cap'] = 0
            inputs['skip_first_frames'] = 0
            load_video = node
        elif cls == _d('lt{Tt!?ns~*#'):
            inputs['image'] = ref_name
        elif cls == _d('h*hyd<E+AT**{mv1|NZG') and 'replace' in _f31(node).lower():
            inputs['value'] = bool(replace)
    if load_video is None:
        raise ValueError('Template sem VHS_LoadVideo.')
    load_id = next((nid for nid, n in tpl.items() if n is load_video))
    mascara_final, binaria, _limpa = _f44(tpl, [colorida, 0], expand, 'check_')
    size = _f41(tpl, 'check_size')
    tpl[size] = {'class_type': _d('pF*r==ef*h?-WA9'), 'inputs': {'image': [colorida, 0]}, '_meta': {'title': 'Check mask: tamanho'}}
    ciano = _f41(tpl, 'check_ciano')
    tpl[ciano] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 51455}, '_meta': {'title': 'Check mask: ciano'}}
    overlay = _f41(tpl, 'check_overlay')
    tpl[overlay] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': [load_id, 0], 'source': [ciano, 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': binaria}, '_meta': {'title': 'Check mask: area regenerada'}}
    blend = _f41(tpl, 'check_blend')
    tpl[blend] = {'class_type': _d('kxIEp@0!PF(is'), 'inputs': {'image1': [load_id, 0], 'image2': [overlay, 0], 'blend_factor': 0.45, 'blend_mode': 'normal'}, '_meta': {'title': 'Check mask: ciano translucido'}}
    stitch = _f41(tpl, 'check_stitch')
    tpl[stitch] = {'class_type': _d('kxIEp?~C7S$R1D'), 'inputs': {'image1': [blend, 0], 'image2': mascara_final, 'direction': 'right', 'match_image_size': True, 'spacing_width': 0, 'spacing_color': 'white'}, '_meta': {'title': 'Check mask: original | mascara'}}
    combine = _f41(tpl, 'check_combine')
    tpl[combine] = {'class_type': _d('j&F-_+_BGR(>_<q2osKC'), 'inputs': {'frame_rate': FPS, 'loop_count': 0, 'filename_prefix': 'arisfodeles-check/mascara', 'format': 'video/h264-mp4', 'pix_fmt': 'yuv420p', 'crf': 19, 'save_metadata': False, 'trim_to_audio': False, 'pingpong': False, 'save_output': True, 'images': [stitch, 0]}, '_meta': {'title': 'Check mask: salvar preview'}}
    keep = _f35(tpl, combine)
    return {nid: n for nid, n in tpl.items() if nid in keep}

def _f53(tpl, *, video_name, ref_name, prompt, seed, replace, plan, selected=None, resolucao='media', margem='folgada'):
    if selected is None:
        selected = plan.get('selected_segments') or list(range(1, len(plan['segments']) + 1))
    selected = sorted(set((int(n) for n in selected)))
    tpl = copy.deepcopy(tpl)
    needed = len(plan['segments'])
    blocks, _shared = _f37(tpl)
    if blocks and needed < len(blocks):
        keep = set()
        for block in blocks[:needed]:
            keep |= _f35(tpl, block['combine'])
        tpl = {nid: n for nid, n in tpl.items() if nid in keep}
        blocks = blocks[:needed]
    elif blocks and needed > len(blocks):
        source = blocks[1] if len(blocks) > 1 else blocks[0]
        while len(blocks) < needed:
            seg_n = len(blocks) + 1
            prev_vae = _f39(tpl, blocks[-1])
            blocks.append(_f40(tpl, source, prev_vae, seg_n, plan['segments'][seg_n - 1]))
    for idx, block in enumerate(blocks[:needed]):
        seg = plan['segments'][idx]
        for nid in block['nodes']:
            node = tpl[nid]
            cls = node.get('class_type')
            inputs = node.setdefault('inputs', {})
            if _f31(node) and (not re.search('SEG(?:MENTO)?\\s*-?\\s*\\d+', _f31(node), re.I)):
                node.setdefault('_meta', {})['title'] = f'{_f31(node)} — SEG{idx + 1}'
            if cls == _d('j&F-_#<$95>J(hU1p'):
                inputs['skip_first_frames'] = seg['skip']
                inputs['frame_load_cap'] = seg['cap']
            elif cls == _d('k4Cn9$(iC#=n`(u4j+#'):
                inputs['length'] = seg['cap']
            elif cls == _d('j&F-_+_BGR(>_<q2osKC'):
                inputs['filename_prefix'] = f'arisfodeles/SEG{idx + 1}'
                inputs['frame_rate'] = FPS
                inputs.pop('audio', None)
                vae = _f39(tpl, block)
                if vae is not None:
                    inputs['images'] = [vae, 0]
                node.setdefault('_meta', {})['title'] = f'SALVAR SEGMENTO {idx + 1} (16fps, sem RIFE)'
    if blocks:
        selected_set = set(selected)
        for n in selected:
            if n > 1 and n - 1 not in selected_set:
                for nid in blocks[n - 1]['nodes']:
                    if tpl[nid].get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#'):
                        tpl[nid].get('inputs', {}).pop('previous_frames', None)
        keep = set()
        for n in selected:
            keep |= _f35(tpl, blocks[n - 1]['combine'])
        tpl = {nid: node for nid, node in tpl.items() if nid in keep}
    expand = MARGENS.get(margem, MARGENS['folgada'])
    if blocks:
        composites = {}
        for n in selected:
            wan = combine = None
            for nid in blocks[n - 1]['nodes']:
                node = tpl.get(nid)
                if not node:
                    continue
                if node.get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#'):
                    wan = node
                elif node.get('class_type') == _d('j&F-_+_BGR(>_<q2osKC'):
                    combine = node
            if wan is None:
                continue
            link = wan.get('inputs', {}).get('pose_video_mask')
            if not _f32(link):
                continue
            novo, binaria, limpa = _f44(tpl, link, expand, f'margem{n}_')
            wan['inputs']['pose_video_mask'] = novo
            if combine is not None:
                gerado = combine.get('inputs', {}).get('images')
                original = wan.get('inputs', {}).get('pose_video')
                if _f32(gerado) and _f32(original):
                    mascara = limpa if expand > 0 else binaria
                    final = _f51(tpl, gerado=gerado, original=original, mascara=mascara, prefixo=f'margem{n}_', replace=bool(replace))
                    combine['inputs']['images'] = final
                    composites[gerado[0]] = final
        if composites:
            for node in tpl.values():
                if node.get('class_type') != _d('k4Cn9$(iC#=n`(u4j+#'):
                    continue
                prev = node.get('inputs', {}).get('previous_frames')
                if _f32(prev) and prev[0] in composites:
                    node['inputs']['previous_frames'] = composites[prev[0]]
    for node in tpl.values():
        if not isinstance(node, dict):
            continue
        cls, inputs = (node.get('class_type'), node.setdefault('inputs', {}))
        if cls == _d('lt{Tt!?ns~*#'):
            inputs['image'] = ref_name
        elif cls == _d('j&F-_#<$95>J(hU1p'):
            inputs['video'] = video_name
        elif cls == _d('lXSU4`n1k)'):
            inputs['seed'] = int(seed)
        elif cls == _d('n`@DO-o4Xy`4d~n4j%') and 'positive' in _f31(node).lower():
            if prompt:
                inputs['text'] = prompt
        elif cls == _d('h*hyd<E+AT**{mv1|NZG') and 'replace' in _f31(node).lower():
            inputs['value'] = bool(replace)
        elif cls == 'ResizeImageMaskNode' and inputs.get('resize_type') == 'scale total pixels':
            inputs['resize_type.megapixels'] = RESOLUCOES.get(resolucao, RESOLUCOES['media'])[0]
    return tpl

def _f54():
    return _blob_qwen()

def _f55(grafo, nome):
    for nid, node in grafo.items():
        for valor in (node.get('inputs') or {}).values():
            if _f32(valor) and str(valor[0]) not in grafo:
                raise ValueError(f'Workflow {nome} com ligação quebrada no nó {nid}.')

def _f56(tpl, cena_name=None, identidade_name=None, prompt='', seed=42, resolucao=FOTO_RESOLUCAO_PADRAO, steps=FOTO_STEPS_PADRAO, **_legado):
    if not cena_name:
        raise ValueError('Envie o frame do vídeo.')
    if not identidade_name:
        raise ValueError('Envie a foto da modelo.')
    tpl = copy.deepcopy(tpl)
    por_titulo = {}
    for nid, node in tpl.items():
        titulo = _f31(node)
        if titulo.startswith('1 -'):
            por_titulo['cena'] = nid
        elif titulo.startswith('2 -'):
            por_titulo['identidade'] = nid
        elif 'PROMPT TROCA' in titulo or node.get('class_type') == _d('j6$GW&$h^I*cfTh4-~0t;Z?(Hs{'):
            por_titulo.setdefault('encode', nid)
    faltando = [k for k in ('cena', 'identidade', 'encode') if k not in por_titulo]
    if faltando:
        raise ValueError(_d('k4UOS?6kynoGeem1X_t{<6X-s_9@Fafzgv{_2zWdutKp9') + ', '.join(faltando) + '.')
    tpl[por_titulo['cena']]['inputs']['image'] = cena_name
    tpl[por_titulo['identidade']]['inputs']['image'] = identidade_name
    encode_id = por_titulo['encode']
    encode = tpl[encode_id]
    texto = (prompt or '').strip() or PROMPT_FOTO_PADRAO
    encode['inputs']['prompt'] = texto.replace('<image3>', '<image2>')
    encode['inputs'].setdefault('negative_prompt', '')
    encode['inputs']['resolution'] = _f0(resolucao)
    encode['inputs']['images.image_1'] = [por_titulo['cena'], 0]
    encode['inputs']['images.image_2'] = [por_titulo['identidade'], 0]
    for campo in [c for c in encode['inputs'] if c.startswith('images.image_') and c not in ('images.image_1', 'images.image_2')]:
        encode['inputs'].pop(campo, None)
    cache_id = next((nid for nid, n in tpl.items() if n.get('class_type') == _d('iBP>k!?ns~*-r`N3mJ%F')), None)
    for node in tpl.values():
        if node.get('class_type') == _d('lXSU4`n1k)'):
            if cache_id is not None:
                node['inputs']['model'] = [cache_id, 0]
            node['inputs']['positive'] = [encode_id, 0]
            node['inputs']['negative'] = [encode_id, 1]
            node['inputs']['latent_image'] = [encode_id, 2]
            node['inputs']['seed'] = int(seed)
            node['inputs']['steps'] = _f1(steps)
    saves = [nid for nid, n in tpl.items() if n.get('class_type') == _d('i$<<W!?ns~*#')]
    if not saves:
        raise ValueError(_d('k4UOS?6kynoGeem1X`0~?Gp7k>?!s-+Lo9l'))
    keep = _f35(tpl, saves[0])
    grafo = {nid: n for nid, n in tpl.items() if nid in keep}
    _f55(grafo, _d('iBP>k'))
    return grafo

def _f57(object_info, **_legado):
    if not isinstance(object_info, dict) or not object_info:
        return []
    faltando = []
    for cls in QWEN_NOS:
        if cls not in object_info:
            faltando.append(f'nó {cls} (pacote do Qwen-Image 2.1 não instalado?)')
    for cls, (campo, modelo) in QWEN_MODELOS.items():
        info = object_info.get(cls)
        if not isinstance(info, dict):
            continue
        requerido = (info.get('input') or {}).get('required') or {}
        opcoes = requerido.get(campo)
        lista = opcoes[0] if isinstance(opcoes, (list, tuple)) and opcoes else None
        if isinstance(lista, list) and modelo not in lista:
            faltando.append(f'modelo {modelo}')
    return faltando

def _f58():
    return _blob_krea2()

def _f59(grafo):
    cenas = {}
    for nid, node in grafo.items():
        if node.get('class_type') != _d('i$<<W!?ns~*#'):
            continue
        m = re.search('CENA\\s*(\\d+)', _f31(node), re.I)
        if m:
            cenas[str(nid)] = int(m.group(1))
    return cenas

def _f60(tpl, prompts=None, seed=42, formato=KREA2_FORMATO_PADRAO, lora_personagem=KREA2_LORA_PERSONAGEM_PADRAO, forca_personagem=KREA2_FORCA_PERSONAGEM_PADRAO, lora_segunda=KREA2_LORA_SEGUNDA_PADRAO, forca_segunda=KREA2_FORCA_SEGUNDA_PADRAO, **_legado):
    formato = _f6(formato)
    textos = [str(p or '').strip() for p in list(prompts or [])]
    textos = (textos + [''] * KREA2_CENAS)[:KREA2_CENAS]
    preenchidas = [i for i, texto in enumerate(textos) if texto]
    if not preenchidas:
        raise ValueError('Escreva pelo menos um prompt de cena para gerar.')
    tpl = copy.deepcopy(tpl)
    encodes, saves = ({}, {})
    for nid, node in tpl.items():
        titulo = _f31(node)
        m = re.fullmatch('CENA\\s*(\\d+)', titulo.strip(), re.I)
        if m and node.get('class_type') == _d('n`@DO-o4Xy`4d~n4j%'):
            encodes[int(m.group(1))] = nid
        m = re.search('SALVA CENA\\s*(\\d+)', titulo, re.I)
        if m and node.get('class_type') == _d('i$<<W!?ns~*#'):
            saves[int(m.group(1))] = nid
    faltando = [f'cena {i + 1}' for i in preenchidas if i + 1 not in encodes or i + 1 not in saves]
    if faltando:
        raise ValueError('Workflow Krea 2 incompleto: nao achei ' + ', '.join(faltando) + '.')
    lora_personagem = _f3(lora_personagem, KREA2_LORA_PERSONAGEM_PADRAO)
    lora_segunda = _f3(lora_segunda, KREA2_LORA_SEGUNDA_PADRAO, permitir_nenhuma=True)
    forca_personagem = _f4(forca_personagem, KREA2_FORCA_PERSONAGEM_PADRAO, 'LoRA da personagem')
    forca_segunda = _f4(forca_segunda, KREA2_FORCA_SEGUNDA_PADRAO, 'segunda LoRA')
    loras = [(nid, node) for nid, node in tpl.items() if node.get('class_type') == _d('lt`*h#<$95*$;Kd4j+t2?q1&')]
    if len(loras) != 2:
        raise ValueError('Workflow Krea 2 incompleto: esperava as duas LoRAs encadeadas.')
    primeira = next((nid for nid, node in loras if tpl.get(str((node.get('inputs') or {}).get('model', [None])[0]), {}).get('class_type') == _d('jcJ{G#<$95*$)')), loras[0][0])
    segunda = next((nid for nid, _ in loras if nid != primeira))
    tpl[primeira]['inputs']['lora_name'] = lora_personagem
    tpl[primeira]['inputs']['strength_model'] = forca_personagem
    if lora_segunda is None:
        for node in tpl.values():
            modelo = (node.get('inputs') or {}).get('model')
            if isinstance(modelo, list) and str(modelo[0]) == str(segunda):
                node['inputs']['model'] = [str(primeira), modelo[1]]
        del tpl[segunda]
    else:
        tpl[segunda]['inputs']['lora_name'] = lora_segunda
        tpl[segunda]['inputs']['strength_model'] = forca_segunda
    largura, altura = KREA2_FORMATOS[formato]
    for node in tpl.values():
        if node.get('class_type') == _d('ol2-%^OVYV*%M6e2OEcC'):
            node['inputs']['width'] = largura
            node['inputs']['height'] = altura
    keep = set()
    for i in preenchidas:
        cena = i + 1
        tpl[encodes[cena]]['inputs']['text'] = textos[i]
        ancestrais = _f35(tpl, saves[cena])
        for nid in ancestrais:
            if tpl[nid].get('class_type') == _d('lXSU4`n1k)'):
                tpl[nid]['inputs']['seed'] = int(seed) + i
                tpl[nid]['inputs']['steps'] = KREA2_STEPS
        keep |= ancestrais
    grafo = {nid: n for nid, n in tpl.items() if nid in keep}
    _f55(grafo, 'Krea 2')
    return grafo

def _f61(object_info):
    if not isinstance(object_info, dict) or not object_info:
        return []
    lista = _f69(object_info, _d('lt`*h#<$95*$;Kd4j+t2?q1&'), 'lora_name')
    if not isinstance(lista, list):
        return []
    return sorted({str(nome) for nome in lista if str(nome).lower().endswith('.safetensors')})

def _f62(object_info, lora_personagem=KREA2_LORA_PERSONAGEM_PADRAO, lora_segunda=KREA2_LORA_SEGUNDA_PADRAO, **_legado):
    if not isinstance(object_info, dict) or not object_info:
        return []
    faltando = []
    for cls in KREA2_NOS:
        if cls not in object_info:
            faltando.append(f'nó {cls}')
    modelos = list(KREA2_MODELOS_BASE)
    for nome in (_f3(lora_personagem, KREA2_LORA_PERSONAGEM_PADRAO), _f3(lora_segunda, KREA2_LORA_SEGUNDA_PADRAO, permitir_nenhuma=True)):
        if nome:
            modelos.append((_d('lt`*h#<$95*$;Kd4j+t2?q1&'), 'lora_name', nome))
    for cls, campo, modelo in modelos:
        lista = _f69(object_info, cls, campo)
        if isinstance(lista, list) and modelo not in lista:
            faltando.append(f'modelo {modelo}')
    return list(dict.fromkeys(faltando))
FLOW_NOS_BASE = [_d('lt{Tt!?ns~*#'), _d('jZ3Uu>$K8#)gDXZ4-SQ7^j*{m=p)HK-;|F'), _d('i$cFb&b{Af-w9XMDHV-n>0HA-#X5}'), _d('o<g}>;=S2V-40U'), _d('l}4*X-nZg!-5Om'), _d('i$<<W!?ns~*#'), _d('oN$O;@2J^r-xy2O1qc'), _d('l4OTy&5i9{-5E{'), _d('h*iB=<GtKN(gX'), _d('kxIEp@0!PF(is'), _d('h*hyd<E+AT*)B}g0~Ci!^<L62_9f9W'), _d('i&Lsb<iF@`(jHmU4-|oO<p')]
FLOW_NOS_EXPLICITO = [_d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), _d('n`@DO-o4Xy`4d~n4j%'), _d('j%J-|<h#UX**jO&BNUKk>0Ht'), _d('n?|-l^8'), _d('n@F}>__xPQ*$H&W3m%1a'), _d('n@F}>__xPQ*$H{q8Wx#G<V43e`6=4'), _d('lXSU4`n1k)'), _d('j%J-}@4Lii*#'), _d('h*hyd<E+AT**{mv1|NZG'), _d('n@F`u^NZYT$R1GX1s;U'), _d('kxIEp@0-ML%o0n^9v`h{^I5|^')]
FLOW_MODELOS = {_d('jZ3Uu>$K8#)gDXZ4-SQ7^j*{m=p)HK-;|F'): ('model_name', _d('t3tm*rKrwu&k|Pn6BUeT_6o~%=_%NG%Y^')), _d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'): ('ckpt_name', _d('vQocD@2bUP$q8WVH3)%V?o-q@@nXz2-IR%L^tF1#s{')), _d('n@F}>__xPQ*$H&W3m%1a'): ('control_net_name', _d('yGXWM__xPw*$EZI3lxritwF*e_F>09)q<3Hw6%25y;HqG`M23|'))}
FLOW_DETECTORES = {'bbox_detector': _d('p-8kq@`uMP(-T(T'), 'pose_estimator': _d('yioN+=7-*4(;ip&SwhrU;z5&l?jy}K(}JFP^R{7_s8a')}
FLOW_JOYCAPTION_MODELO = _d('l1QO!>!{yr(-Row4-SDR&s@WKvIXvA<f*PA')
FLOW_JOYCAPTION_GGUF = _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSXKx2k#9u15A|+wAmO?^9pE9~=')
FLOW_JOYCAPTION_MMPROJ = _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSLA`>=GIwMwX6<+6rv(-~dMM;y^Hu2sP-`~')
FLOW_SAIDAS = {'7': 'mascara', '18': 'guia', '32': 'frame'}

def _f63(dados):
    if not dados or len(dados) < 24:
        return None
    try:
        if dados[:8] == b'\x89PNG\r\n\x1a\n' and dados[12:16] == b'IHDR':
            w, h = struct.unpack('>II', dados[16:24])
            return (w, h) if w and h else None
        if dados[:6] in (b'GIF87a', b'GIF89a'):
            w, h = struct.unpack('<HH', dados[6:10])
            return (w, h) if w and h else None
        if dados[:2] == b'BM':
            w, h = struct.unpack('<ii', dados[18:26])
            return (abs(w), abs(h)) if w and h else None
        if dados[:4] == b'RIFF' and dados[8:12] == b'WEBP':
            tipo = dados[12:16]
            if tipo == b'VP8X':
                w = 1 + int.from_bytes(dados[24:27], 'little')
                h = 1 + int.from_bytes(dados[27:30], 'little')
                return (w, h)
            if tipo == b'VP8L':
                bits = int.from_bytes(dados[21:25], 'little')
                return ((bits & 16383) + 1, (bits >> 14 & 16383) + 1)
            if tipo == b'VP8 ':
                w = struct.unpack('<H', dados[26:28])[0] & 16383
                h = struct.unpack('<H', dados[28:30])[0] & 16383
                return (w, h) if w and h else None
            return None
        if dados[:2] == b'\xff\xd8':
            i = 2
            while i + 9 < len(dados):
                if dados[i] != 255:
                    i += 1
                    continue
                marcador = dados[i + 1]
                if marcador in (192, 193, 194, 195, 197, 198, 199, 201, 202, 203, 205, 206, 207):
                    h, w = struct.unpack('>HH', dados[i + 5:i + 9])
                    return (w, h) if w and h else None
                if marcador in (216, 217) or 208 <= marcador <= 215:
                    i += 2
                    continue
                tamanho = struct.unpack('>H', dados[i + 2:i + 4])[0]
                if tamanho < 2:
                    return None
                i += 2 + tamanho
    except (struct.error, IndexError):
        return None
    return None

def _f64(largura, altura):
    if not largura or not altura:
        return ''
    divisor = math.gcd(int(largura), int(altura))
    proporcao = f'{int(largura) // divisor}:{int(altura) // divisor}'
    if abs(largura - altura) <= 0.02 * max(largura, altura):
        rotulo = 'square'
    elif altura > largura:
        rotulo = 'vertical portrait'
    else:
        rotulo = 'horizontal landscape'
    return f'{rotulo} orientation ({proporcao}, {int(largura)}x{int(altura)})'
FLOW_LEGENDA_BASE = "Describe this image as ONE English image-generation prompt, maximum 170 words, for recreating the exact same scene with the model from the reference photos. Call her only 'the model': never give her a name and never describe her identity, face, hair color, skin tone, ethnicity, jewelry, accessories, tattoos or piercings. Describe ONLY what is actually visible in this image; never invent or assume anything. State exactly: the camera angle; the exact crop, which body parts are visible and which are cut off by the frame edge (only say a body part is cut off if it truly touches the edge; if her whole head is inside the frame, say the head is fully inside the frame; if the feet are not visible, say feet are outside the frame and do not describe shoes); her pose and weight shift; the position of EACH arm and EACH hand separately (viewer left and viewer right), including where each hand touches or rests - if both hands are in her hair, say both hands are in her hair; the position of each leg; her head direction and tilt; whether her eyes are open or closed - if closed, say eyes closed and do not describe any gaze; her facial expression; any contact with walls, furniture or objects ONLY if she is clearly touching them, never invent leaning; wet skin, water droplets, steam or sweat when visible; the setting, background, lighting direction and photographic style. Never transcribe text or logos on clothing; write only 'printed lettering'. Do not estimate camera distance in numbers. Output the prompt only: no notes, no questions, no dialogue, no explanation."
FLOW_LEGENDA_EXPLICITO = ' This image is already covered for safety: describe her clothing exactly as a simple opaque solid black cropped top and opaque solid black lycra gym shorts, and never mention nudity or exposed body parts.'
FLOW_LEGENDA_COMUM = ' Describe her clothing exactly as visible: type, sleeves, neckline, colors and fit. Do not invent or substitute any other clothing.'

def _f65(explicito=True, orientacao=''):
    texto = FLOW_LEGENDA_BASE
    texto += FLOW_LEGENDA_EXPLICITO if explicito else FLOW_LEGENDA_COMUM
    if orientacao:
        texto += f' The image has {orientacao}; this is a known fact, so do not state or guess the orientation yourself and never contradict it.'
    else:
        texto += ' Do not state or guess the image orientation.'
    return texto

def _f66(explicito=True, orientacao=''):
    linhas = ['Use the first image ONLY as a pose and framing guide: it may be a white silhouette mask on black background or a composite guide image. It shows the exact body position, silhouette, camera framing and scene layout to recreate. Do not render the white silhouette, the black background, colored skeleton lines or any guide marks in the final image.', "Use the model's reference images ONLY for her identity and body: same face, hair, skin tone and body proportions as the woman in the reference photos. Keep nothing from any other woman.", 'Recreate the scene described in the prompt below, with the model in the exact pose, expression and framing of the guide, same clothing, setting, lighting and photographic style.']
    if orientacao:
        linhas.append(f'Keep the {orientacao} of the guide image.')
    if explicito:
        linhas.append('Keep a simple opaque solid black cropped top and opaque solid black lycra gym shorts.')
    linhas.append('Photorealistic photo, natural skin texture, no text, no watermark.')
    return '\n'.join(linhas) + '\n\nPROMPT:\n'

def _f67():
    return _blob_flow()

def _f68(tpl, *, frame_name, explicito=True, seed=42, largura=None, altura=None):
    tpl = copy.deepcopy(tpl)
    for nid in ('2', '7', '9', '12', '13', '18', '32', '35'):
        if nid not in tpl:
            raise ValueError(f'Workflow Foto Flow incompleto: falta o nó {nid}.')
    tpl['2']['inputs']['image'] = frame_name
    orientacao = _f64(largura, altura)
    if '12' in tpl:
        tpl['12']['inputs']['custom_prompt'] = _f65(explicito=explicito, orientacao=orientacao)
        tpl['12']['inputs']['temperature'] = 0.1
        tpl['12']['inputs']['max_new_tokens'] = 260
    if '20' in tpl:
        tpl['20']['inputs']['value'] = _f66(explicito=explicito, orientacao=orientacao)
    if explicito:
        tpl['34']['inputs']['value'] = True
        tpl['30']['inputs']['seed'] = int(seed)
    else:
        for node in tpl.values():
            for campo, valor in list(node.get('inputs', {}).items()):
                if isinstance(valor, list) and valor and (str(valor[0]) == '35'):
                    node['inputs'][campo] = ['2', 0]
        for nid in [str(n) for n in range(22, 32)] + ['34', '35', '36']:
            tpl.pop(nid, None)
    keep = set()
    for nid in ('7', '13', '18', '32'):
        keep |= _f35(tpl, nid)
    grafo = {nid: n for nid, n in tpl.items() if nid in keep}
    for nid, node in grafo.items():
        for valor in node.get('inputs', {}).values():
            if isinstance(valor, list) and valor and (str(valor[0]) not in grafo):
                raise ValueError(f'Workflow Foto Flow com ligação quebrada no nó {nid}.')
    return grafo

def _f69(object_info, cls, campo):
    info = object_info.get(cls)
    if not isinstance(info, dict):
        return None
    entradas = info.get('input') or {}
    for grupo in ('required', 'optional'):
        opcoes = (entradas.get(grupo) or {}).get(campo)
        if isinstance(opcoes, (list, tuple)) and opcoes and isinstance(opcoes[0], list):
            return opcoes[0]
    return None

def _f70(object_info, explicito=True):
    if not isinstance(object_info, dict) or not object_info:
        return []
    faltando = []
    nos = FLOW_NOS_BASE + (FLOW_NOS_EXPLICITO if explicito else [])
    for cls in nos:
        if cls not in object_info:
            if cls == _d('l4OTy&5i9{-5E{'):
                faltando.append(_d('w&ZIMz?<|%`zU_+3m%pysCdaB*)7i_(w>tm-GM;x_(>a#<@myE&k0$}3m%U+sQ'))
            elif cls == _d('oN$O;@2J^r-xy2O1qc'):
                faltando.append(_d('w&ZIM&X4<W*$qm_2_KVm??8re-W%^Y$duhq>9Ty=xl^}Ys<vpM(_K-?84iJK;a16Jvj'))
            elif cls in (_d('jZ3Uu>$K8#)gDXZ4-SQ7^j*{m=p)HK-;|F'), _d('i$cFb&b{Af-w9XMDHV-n>0HA-#X5}')):
                faltando.append(_d('w&ZIM') + cls + _d('_z!_##+QUk(G6L|9$K(w<5`9`S?|zy(w~lh`>J%(w;1s'))
            else:
                faltando.append(f'nó {cls}')
    for cls, (campo, modelo) in FLOW_MODELOS.items():
        if cls in (_d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), _d('n@F}>__xPQ*$H&W3m%1a')) and (not explicito):
            continue
        lista = _f69(object_info, cls, campo)
        if isinstance(lista, list) and modelo not in lista:
            faltando.append(f'modelo {modelo}')
    if _d('oN$O;@2J^r-xy2O1qc') in object_info:
        for campo, modelo in FLOW_DETECTORES.items():
            lista = _f69(object_info, _d('oN$O;@2J^r-xy2O1qc'), campo)
            if isinstance(lista, list) and modelo not in lista:
                faltando.append(_d('yh5x>>8!+XoH=jz1qp>G') + modelo)
    if _d('l4OTy&5i9{-5E{') in object_info:
        lista = _f69(object_info, _d('l4OTy&5i9{-5E{'), 'model')
        if isinstance(lista, list) and FLOW_JOYCAPTION_MODELO not in lista:
            faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h*') + FLOW_JOYCAPTION_GGUF + _d('_z$RE@2k#soB') + FLOW_JOYCAPTION_MODELO + ')')
            faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h?y1>ORmtn*') + FLOW_JOYCAPTION_MMPROJ)
        for campo in ('mmproj', 'mmproj_name', 'clip_mmproj'):
            lista_mm = _f69(object_info, _d('l4OTy&5i9{-5E{'), campo)
            if isinstance(lista_mm, list) and FLOW_JOYCAPTION_MMPROJ not in lista_mm:
                faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h?y1>ORmtn*') + FLOW_JOYCAPTION_MMPROJ)
    return list(dict.fromkeys(faltando))

def _f71(history_entry):
    outputs = history_entry.get('outputs') or {}
    imagens = {}
    for nid, chave in FLOW_SAIDAS.items():
        for item in (outputs.get(nid) or {}).get('images') or []:
            if isinstance(item, dict) and item.get('filename'):
                imagens[chave] = item
                break
    texto = _f72(outputs.get('13') or {})
    if not texto:
        for node_out in outputs.values():
            texto = _f72(node_out or {})
            if texto:
                break
    return (imagens, texto)

def _f72(node_out):
    if isinstance(node_out, str):
        return node_out.strip()
    if isinstance(node_out, (list, tuple)):
        partes = [_f72(v) for v in node_out]
        return '\n'.join((p for p in partes if p)).strip()
    if not isinstance(node_out, dict):
        return ''
    for chave in ('text', 'string', 'value', 'caption'):
        if chave in node_out:
            texto = _f72(node_out[chave])
            if texto:
                return texto
    return ''
PROMPT_INPAINT_PADRAO = _d('w@I{Cs<Fj!)fruf9ukEo?Nik<|0tg}$&{QYx~*{2s0Y1S@2b*v)D%|0N)?rJ^IO6^x;WP|o1C0@@#bLIyHB}6?Y++~oE}%o8Wx3f<zC-;^exmf-_e9*@2GN?xkIf({`l!|-3L+20~?Mf_g%|4^kAPg+Jl%Y__T1>t5d5F{juL_oC{IZ0~m~Apj^)>>LA)Am(i1c{-ZU*w^ge^rufNY&KMZf0TYfZph3$v^*Gme-JP6#_M>LS_*An-<n)Vn(-U38N*s)4^b*HA{v*;d)!p5A^Qdy#y$7~V{;k<#&|Ox>93PA;pi{^=?jzDZ*pQKD<K}kRs#U#A{`lW*&JI_LN(qQ&_E*Ar>N(6L!qJOj>92R%y$kqE|Ek@4oE%Kg1|O7e;}XO+{xy?#)sT;Q^|3X<xlXHFruf`z*ccek0}7KXphnIx`6r(-(u0sI?x}mzya%jD<G;gkkX=^DN)CZ@^j*m+wrtTjo05@a?yh{;zX!Qns=3E*kX=^B9uJac>=M;7^CF)k-ie8R=%YE7yh5x_<Fw9ZoDNgY1X_@2@>kV$x;)o7&z_HN`>K4!tWLWFs;$R%&KwxS4-SED>{r5dx<B4J-qDU=^Qbk#w@JMZ>#K`))EF4l9|)3Y^<2U*^edkv(3q1ay0vuMy$7^L?Xcf#(i#}X1RlU-?_S9(x;WZ8%ao65?z3mp_(rP_{;<v>%oSJD1y;ax<x|Tw|3A!k*`1hW{^nxetWWq`;=PM;$q!1%9~6Xc?p1~=@g>m')
PROMPT_INPAINT_NEGATIVO_PADRAO = _d('@I|pi<F>*$jZ+PdMq0>p_gl*<?<LD^ir>j1w&p$6v`DN+<F?E=jZ+McMq0>Y@>kU=pnZ{JlHJ{D=%+cBs7AJ1<Gt7}oDosU4Ih$j<sODV`!3Bs*xlWD?zD8qs|)x{<*v?f*%=tc7$1Rj^g)Vw`6<yP)PtCBw&rHtu}Szz<+RUnkX=vJ0~CvE<w1&h`99h<$dryJy0vuCzfQJDs;j_j(oq=74;GYS<Py~~^CFXX-<Xbn^|WErya%>U{JqC6oESjU7#qN8;Y7nVwrtBb&xMj?w&rHqu}b(&<-F1^oDNgY1QeMk>{r1mwrtWe$(ERJx~g!|s|)x^|EtbsoE%EZ8CJk!<y6Tl_bJ<V(~y&I>FPDqxkLC)<hkE%(F7ES4+4~R;S$O)_b$wPo06P)?x}j%^ars+=B?Ov&Kyk61r*FD!*%a<x;)c1$c2<>y0w1awhQ=8=B?Rq#Zeg03l4>K?Nih;wrtBX!-df+>aTm<_*An-<n)Vh*%=tr0TYfZpis&z=_HeP$b^$=@3ecG_(QQt?7i7%(g_&U0TYfV^j*k2wrt!u*Pf3n_pfH#xl_AGruf}!&lFnA4_c6B^ij@rx<A@B*4^D>`>J{')
PROMPT_INPAINT_NEGATIVO_ROUPA = '(transparent clothing:1.5), (see-through fabric:1.5), (sheer fabric:1.4), ghost clothing, faded fabric, naked, nude, bare skin where the garment should be, (gap in the garment:1.5), (uncovered center:1.5), (two separate pieces:1.5), (skin in the middle:1.5), split garment, opening in the middle, exposed center, censored, skin folds, wrinkles, melted skin, distorted anatomy, extra limbs, deformed hands, cartoon, illustration, CGI, plastic skin, blurry, watermark, text, color mismatch, visible patch, seam, halo'
_TERMOS_ROUPA = ('roupa', 'vestido', 'camiseta', 'camisa', 'blusa', 'calca', 'calça', 'short', 'saia', 'biquini', 'biquíni', 'sutia', 'sutiã', 'calcinha', 'lingerie', 'cropped', 'top ', 'tecido', 'vestir', 'vestida', 'clothing', 'clothes', 'dress', 'shirt', 'blouse', 'pants', 'skirt', 'bikini', 'bra ', 'panties', 'fabric', 'garment', 'wearing', 'outfit', 'jeans', 'moletom', 'jaqueta', 'casaco', 'pijama', 'uniforme')

def _f73(texto):
    t = ' ' + texto.lower() + ' '
    return any((termo in t for termo in _TERMOS_ROUPA))
INPAINT_NOS = [_d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), _d('lt{Tt!?ns~*#'), _d('pH;V5$GO;P'), _d('o<g}>;=S2V-40U'), _d('n`@DO-o4Xy`4d~n4j%'), _d('kx8gd<F?;V(-~dMDHV=m=|;~s^d-?S'), _d('j%J-|<h#UX**jO&BNUKk>0Ht'), _d('ibAML>#XNv$QV}BC>xYy=l'), _d('lXSU4`n1k)'), _d('j%J-}@4Lii*#'), _d('n@F@k_?60b-xY3^'), _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), _d('i$<<W!?ns~*#')]
INPAINT_CHECKPOINT = _d('v{I{E<G#{S_$74dIXt&m;X=b9(*o}n^1rD<)PXz2xk0^K@3z=&&JF')
INPAINT_CHECKPOINT_ROUPA = _d('vQocD@2bUP$q8WVH3)%V?o-q@@nXz2-IR%L^tF1#s{')
INPAINT_PASSOS = 30

def _f74():
    return _blob_inpaint()

def _f75(tpl, *, imagem_name, prompt='', negativo='', seed=42):
    tpl = copy.deepcopy(tpl)
    for nid in ('1', '3', '6', '7', '10', '11', '12', '13', '14', '15', '17', '18', '19'):
        if nid not in tpl:
            raise ValueError(f'Workflow Inpaint incompleto: falta o nó {nid}.')
    tpl['3']['inputs']['image'] = imagem_name
    texto = (prompt or '').strip()
    if texto and _f73(texto):
        texto = texto + ', (one single continuous opaque solid fabric garment:1.5) fully covering the entire masked area including the center, unbroken fabric across the middle with no opening and no skin showing in the center, thick real fabric with visible weave texture, folds and seams, worn naturally on the body, correct anatomy, same lighting and color temperature as the photo, seamless blend, photorealistic, ultra detailed'
        negativo_padrao = PROMPT_INPAINT_NEGATIVO_ROUPA
    else:
        negativo_padrao = PROMPT_INPAINT_NEGATIVO_PADRAO
    vestir = bool(texto and _f73(texto))
    if vestir and (negativo or '').strip():
        negativo = (negativo or '').strip() + ', (gap in the garment:1.5), (uncovered center:1.5), (two separate pieces:1.5), (skin in the middle:1.5), split garment, opening in the middle, exposed center'
    if vestir:
        tpl['1']['inputs']['ckpt_name'] = INPAINT_CHECKPOINT_ROUPA
        del tpl['19']
        tpl['20'] = {'class_type': _d('j%J-|<h#UX**jO&BNUKk>0Ht'), 'inputs': {'pixels': ['3', 0], 'vae': ['1', 2], 'mask': ['7', 0], 'grow_mask_by': 6}}
        tpl['17']['inputs']['samples'] = ['20', 0]
        tpl['12']['inputs']['positive'] = ['10', 0]
        tpl['12']['inputs']['negative'] = ['11', 0]
        tpl['12']['inputs']['cfg'] = 6.0
        tpl['12']['inputs']['denoise'] = 1.0
    tpl['10']['inputs']['text'] = texto or PROMPT_INPAINT_PADRAO
    tpl['11']['inputs']['text'] = (negativo or '').strip() or negativo_padrao
    tpl['12']['inputs']['seed'] = int(seed)
    for nid, node in tpl.items():
        for valor in node.get('inputs', {}).values():
            if isinstance(valor, list) and valor and (str(valor[0]) not in tpl):
                raise ValueError(f'Workflow Inpaint com ligação quebrada no nó {nid}.')
    return tpl

def _f76(object_info, prompt=''):
    if not isinstance(object_info, dict) or not object_info:
        return []
    faltando = []
    for cls in INPAINT_NOS:
        if cls not in object_info:
            if cls == _d('n@F@k_?60b-xY3^'):
                faltando.append(_d('w&ZIM$+yRC&M;Zi2@<w7pc?HH)Faz6$kCI?IjJ?@wp6T6=DE*pgH!'))
            elif cls in (_d('pH;V5$GO;P'), _d('o<g}>;=S2V-40U')):
                faltando.append(f'nó {cls} (Impact Pack não instalado?)')
            else:
                faltando.append(f'nó {cls}')
    lista = _f69(object_info, _d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), 'ckpt_name')
    if isinstance(lista, list):
        if INPAINT_CHECKPOINT not in lista:
            faltando.append(f'modelo {INPAINT_CHECKPOINT}')
        if _f73(prompt or '') and INPAINT_CHECKPOINT_ROUPA not in lista:
            faltando.append(f'modelo {INPAINT_CHECKPOINT_ROUPA} (necessario para vestir no Inpaint)')
    return list(dict.fromkeys(faltando))

def _f77(history_entry):
    outputs = history_entry.get('outputs') or {}
    imagens = []
    for item in (outputs.get('15') or {}).get('images') or []:
        if isinstance(item, dict) and item.get('filename'):
            imagens.append(item)
    return imagens

def _f78(plan, selected):
    selected = sorted(set((int(n) for n in selected)))
    if not selected or selected != list(range(selected[0], selected[0] + len(selected))):
        return None
    frames = sum((plan['segments'][n - 1]['cap'] for n in selected)) - OVERLAP * (len(selected) - 1)
    inicio = plan['segments'][selected[0] - 1]['skip'] / FPS
    return (inicio, frames / FPS, frames)

def _f79(video_path, original_path, inicio_s, duracao_s, dest):
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        return (None, 'Não mantive o áudio original: ffmpeg não encontrado no PATH. O vídeo foi entregue sem áudio.')
    cmd = [ffmpeg, '-y', '-v', 'error', '-i', str(video_path), '-ss', f'{inicio_s:.3f}', '-t', f'{duracao_s:.3f}', '-i', str(original_path), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-movflags', '+faststart', str(dest)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except Exception as e:
        return (None, f'Não mantive o áudio original ({e}). Vídeo entregue sem áudio.')
    if r.returncode != 0 or not dest.exists():
        return (None, 'Não mantive o áudio original (o vídeo original pode não ter faixa de áudio). Vídeo entregue sem áudio.')
    return (dest, None)

def _f80(path, timeout=10):
    with urllib.request.urlopen(COMFY + path, timeout=timeout) as r:
        return r.read()

def _f81():
    try:
        data = json.loads(_f80('/system_stats', timeout=4))
        return {'online': True, 'detalhe': data.get('system', {})}
    except Exception as e:
        return {'online': False, 'erro': str(e)}

def _f82(filename, content, content_type='application/octet-stream'):
    boundary = '----scail2' + uuid.uuid4().hex
    body = b''

    def part(name, value, fname=None, ctype=None):
        nonlocal body
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'.encode()
        if fname:
            body += f'; filename="{fname}"'.encode()
        body += b'\r\n'
        if ctype:
            body += f'Content-Type: {ctype}\r\n'.encode()
        body += b'\r\n' + (value if isinstance(value, bytes) else str(value).encode()) + b'\r\n'
    part('image', content, fname=filename, ctype=content_type)
    part('type', 'input')
    part('overwrite', 'true')
    body += f'--{boundary}--\r\n'.encode()
    req = urllib.request.Request(COMFY + '/upload/image', data=body, method='POST', headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    name = data.get('name') or filename
    sub = data.get('subfolder') or ''
    return f'{sub}/{name}' if sub else name

def _f83(workflow, client_id):
    payload = json.dumps({'prompt': workflow, 'client_id': client_id}).encode()
    req = urllib.request.Request(COMFY + '/prompt', data=payload, method='POST', headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode('utf-8', 'replace')[:2000]
        raise RuntimeError(f'O ComfyUI recusou o workflow (HTTP {e.code}). Detalhe: {detalhe}')

def _f84(path, obj=None, timeout=15):
    payload = json.dumps(obj or {}).encode()
    req = urllib.request.Request(COMFY + path, data=payload, method='POST', headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}

def _f85(prompt_id):
    erros = []
    if prompt_id:
        try:
            _f84('/queue', {'delete': [prompt_id]})
        except Exception as e:
            erros.append(str(e))
    try:
        _f84('/interrupt')
    except Exception as e:
        erros.append(str(e))
    if prompt_id:

        def _repetir():
            for _ in range(60):
                time.sleep(5)
                try:
                    fila = json.loads(_f80('/queue', timeout=10))
                except Exception:
                    return
                rodando = [item[1] for item in fila.get('queue_running') or [] if isinstance(item, (list, tuple)) and len(item) > 1]
                if prompt_id not in rodando:
                    return
                try:
                    _f84('/interrupt', {'prompt_id': prompt_id})
                except Exception:
                    pass
        threading.Thread(target=_repetir, daemon=True).start()
    return erros

def _f86(prompt_id):
    try:
        return json.loads(_f80(f'/history/{urllib.parse.quote(prompt_id)}', timeout=15))
    except Exception:
        return {}

def _f87(history_entry):
    videos = []
    for node_out in (history_entry.get('outputs') or {}).values():
        if not isinstance(node_out, dict):
            continue
        for key in ('gifs', 'videos', 'images'):
            for item in node_out.get(key) or []:
                if isinstance(item, dict) and str(item.get('filename', '')).lower().endswith(('.mp4', '.webm', '.mov', '.mkv')):
                    videos.append(item)
    segs = [v for v in videos if re.search('SEG\\d+', v['filename'], re.I)]
    if segs:
        segs.sort(key=lambda v: int(re.search('SEG(\\d+)', v['filename'], re.I).group(1)))
        return segs
    return videos

def _f88(history_entry):
    imagens = []
    for node_out in (history_entry.get('outputs') or {}).values():
        if not isinstance(node_out, dict):
            continue
        for item in node_out.get('images') or []:
            if isinstance(item, dict) and str(item.get('filename', '')).lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                imagens.append(item)
    return imagens

def _f89(item, dest_dir):
    qs = urllib.parse.urlencode({'filename': item['filename'], 'subfolder': item.get('subfolder', ''), 'type': item.get('type', 'output')})
    data = _f80(f'/view?{qs}', timeout=300)
    dest = dest_dir / Path(item['filename']).name
    dest.write_bytes(data)
    return dest

def _f90(segment_paths, total_frames, dest):
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        return (None, 'ffmpeg não encontrado no PATH; entreguei os segmentos separados, sem juntar.')
    inputs, filters = ([], [])
    for i, p in enumerate(segment_paths):
        inputs += ['-i', str(p)]
        if i == 0:
            filters.append(f'[{i}:v]setpts=PTS-STARTPTS[v{i}]')
        else:
            filters.append(f'[{i}:v]trim=start_frame={OVERLAP},setpts=PTS-STARTPTS[v{i}]')
    concat_in = ''.join((f'[v{i}]' for i in range(len(segment_paths))))
    filters.append(f'{concat_in}concat=n={len(segment_paths)}:v=1:a=0,fps={FPS}[out]')
    cmd = [ffmpeg, '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(filters), '-map', '[out]', '-frames:v', str(total_frames), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', str(dest)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0 or not dest.exists():
        return (None, f'Falha ao juntar os segmentos com ffmpeg: {r.stderr.strip()[:500]}')
    return (dest, None)

def _f91():
    try:
        return json.loads(ESTADO_PATH.read_text(encoding='utf-8'))
    except Exception:
        return {'job': None}

def _f92(state):
    tmp = ESTADO_PATH.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(ESTADO_PATH)

def _f93(**kw):
    with _lock:
        state = _f91()
        job = state.get('job') or {}
        job.update(kw)
        if job.get('status'):
            job['progresso'] = _f11(job)
        state['job'] = job
        _f92(state)
        return job

def _f94(**kw):
    with _lock:
        state = _f91()
        check = state.get('check') or {}
        check.update(kw)
        if check.get('status'):
            check['progresso'] = _f12(check)
        state['check'] = check
        _f92(state)
        return check

def _f95(**kw):
    with _lock:
        state = _f91()
        foto = state.get('foto') or {}
        for legado in ('pose_modo', 'pose_forca', 'canny', 'canny_forca', 'fundo', 'corpo', 'novo_fundo'):
            foto.pop(legado, None)
        foto.update(kw)
        if foto.get('status'):
            foto['progresso'] = _f14(foto)
        state['foto'] = foto
        _f92(state)
        return foto

def _f96(**kw):
    with _lock:
        state = _f91()
        inpaint = state.get('inpaint') or {}
        inpaint.update(kw)
        if inpaint.get('status'):
            inpaint['progresso'] = _f22(inpaint)
        state['inpaint'] = inpaint
        _f92(state)
        return inpaint

def _f97(**kw):
    with _lock:
        state = _f91()
        flow = state.get('flow') or {}
        flow.update(kw)
        if flow.get('status'):
            flow['progresso'] = _f19(flow)
        state['flow'] = flow
        _f92(state)
        return flow

def _f98(**kw):
    with _lock:
        state = _f91()
        krea2 = state.get(_d('vsJxLxB')) or {}
        krea2.update(kw)
        if krea2.get('status'):
            krea2['progresso'] = _f16(krea2)
        state[_d('vsJxLxB')] = krea2
        _f92(state)
        return krea2
JOB_ATIVOS = ('enviando', 'gerando', 'baixando', 'juntando')

def _f99(job_id):
    job = _f91().get('job') or {}
    return job.get('id') == job_id and job.get('status') == 'cancelado'

def _f100(job_id, video, ref, prompt, seed, replace, duration, selected=None, resolucao='media', margem='folgada'):
    listener = None
    try:
        plan = _f8(duration, selected, resolucao)
        selected = plan['selected_segments']
        tpl = _f30()
        slots = _f9(plan, selected)
        _f93(status='enviando', mensagem='Enviando vídeo e referência para o ComfyUI…', plano=plan, slots=slots, selected_segments=selected, resolucao=resolucao, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None)
        video_name = _f82(video[0], video[1], video[2])
        ref_name = _f82(ref[0], ref[1], ref[2])
        if _f99(job_id):
            return
        workflow = _f53(tpl, video_name=video_name, ref_name=ref_name, prompt=prompt, seed=seed, replace=replace, plan=plan, selected=selected, resolucao=resolucao, margem=margem)
        for slot in slots:
            if slot['selected']:
                slot['status'] = 'gerando'
        _f93(status='gerando', slots=slots, progresso_ws=None, mensagem='Gerando no ComfyUI. Pode deixar rodando e voltar depois.')
        client_id = uuid.uuid4().hex
        tracker = ProgressTracker(selected, _f10(workflow, selected))
        ultimo = {'percent': -1.0, 'etapa': None}

        def _on_ws(snap):
            if _f99(job_id):
                return
            job = _f91().get('job') or {}
            prog = _f11({**job, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5 or prog['etapa'] != ultimo['etapa']:
                ultimo.update(percent=prog['percent'], etapa=prog['etapa'])
                _f93(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f99(job_id):
            _f85(prompt_id)
            return
        _f93(prompt_id=prompt_id)
        deadline = time.time() + max(6 * 3600, plan['estimativa_min'] * 60 * 2)
        entry = None
        while time.time() < deadline:
            if _f99(job_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na geração. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f99(job_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o ComfyUI (6h). Veja se ele ainda está gerando.')
        videos = _f87(entry)
        if not videos:
            raise RuntimeError('A geração terminou, mas não achei vídeo de saída no histórico do ComfyUI.')
        _f93(status='baixando', mensagem='Baixando os segmentos gerados…')
        dest_dir = SAIDAS / job_id
        dest_dir.mkdir(parents=True, exist_ok=True)
        por_numero = {}
        for v in videos:
            p = _f89(v, dest_dir)
            m = re.search('SEG(\\d+)', v['filename'], re.I)
            n = int(m.group(1)) if m else None
            if n is None or n not in selected:
                n = next((s for s in selected if s not in por_numero), None)
            if n is not None:
                por_numero[n] = p
                slot = slots[n - 1]
                slot['status'] = 'pronto'
                slot['arquivo'] = f'saidas/{job_id}/{p.name}'
                _f93(slots=slots)
        paths = [por_numero[n] for n in selected if n in por_numero]
        if not paths:
            raise RuntimeError('Baixei as saídas, mas nenhuma corresponde aos segmentos selecionados.')
        rel = lambda p: f'saidas/{job_id}/{p.name}'
        aviso = None
        consecutivo = selected == list(range(selected[0], selected[0] + len(selected)))
        if len(selected) == 1:
            final = paths[0]
            mensagem = f'Pronto! Segmento {selected[0]} gerado.'
        elif consecutivo and len(paths) == len(selected):
            joined_frames = sum((plan['segments'][n - 1]['cap'] for n in selected)) - OVERLAP * (len(selected) - 1)
            _f93(status='juntando', mensagem='Juntando os segmentos (cortando a sobreposição)…')
            joined, aviso = _f90(paths, joined_frames, dest_dir / 'video-final.mp4')
            final = joined
            mensagem = 'Pronto! Vídeo gerado.'
        else:
            final = None
            aviso = f'Não juntei os segmentos porque a seleção tem uma lacuna ({', '.join(('SEG' + str(n) for n in selected))} não é um trecho contínuo). Entreguei cada segmento separado, para baixar pelo card.'
            mensagem = 'Pronto! Segmentos gerados (sem junção, por causa da lacuna na seleção).'
        janela = _f78(plan, selected)
        if final and janela:
            inicio_s, duracao_s, _frames = janela
            _f93(status='juntando', mensagem='Colando o áudio original no vídeo final…')
            sufixo = Path(video[0]).suffix or '.mp4'
            original_path = dest_dir / f'original-com-audio{sufixo}'
            original_path.write_bytes(video[1])
            com_audio, aviso_audio = _f79(final, original_path, inicio_s, duracao_s, dest_dir / 'video-final-com-audio.mp4')
            if com_audio:
                final = com_audio
                mensagem += ' Com o áudio original.'
            if aviso_audio:
                aviso = aviso + '\n' + aviso_audio if aviso else aviso_audio
        elif not janela:
            aviso_audio = 'Não mantive o áudio original: a seleção tem lacuna e o áudio não casa com os segmentos separados.'
            aviso = aviso + '\n' + aviso_audio if aviso else aviso_audio
        elif not final:
            aviso_audio = 'Não mantive o áudio original porque não houve vídeo final juntado.'
            aviso = aviso + '\n' + aviso_audio if aviso else aviso_audio
        for slot in slots:
            if slot['selected'] and slot['status'] != 'pronto':
                slot['status'] = 'pronto'
        _f93(status='pronto', mensagem=mensagem, slots=slots, final=rel(final) if final else None, segmentos=[rel(p) for p in paths], aviso=aviso, terminado_em=time.time())
    except Exception as e:
        if _f99(job_id):
            return
        job = _f91().get('job') or {}
        slots = job.get('slots') or []
        for slot in slots:
            if slot.get('selected', True) and slot.get('status') != 'pronto':
                slot['status'] = 'erro'
        _f93(status='erro', mensagem=f'Erro: {e}', slots=slots, terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
CHECK_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f101(check_id):
    check = _f91().get('check') or {}
    return check.get('id') == check_id and check.get('status') == 'cancelado'

def _f102(check_id, video, ref, replace, duration, margem='folgada'):
    listener = None
    try:
        tpl = _f30()
        _f94(status='enviando', mensagem='Enviando vídeo e referência para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, video=None)
        video_name = _f82(video[0], video[1], video[2])
        ref_name = _f82(ref[0], ref[1], ref[2])
        if _f101(check_id):
            return
        workflow = _f52(tpl, video_name=video_name, ref_name=ref_name, replace=replace, margem=margem)
        _f94(status='gerando', mensagem='Conferindo a máscara: o SAM3 rastreia o vídeo inteiro, sem gerar nada.')
        client_id = uuid.uuid4().hex
        sam3_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('i)NJ^)sDhu*%EBk3mJ<')]
        tracker = CheckTracker(sam3_ids)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f101(check_id):
                return
            check = _f91().get('check') or {}
            prog = _f12({**check, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f94(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f101(check_id):
            _f85(prompt_id)
            return
        _f94(prompt_id=prompt_id)
        deadline = time.time() + max(1800, int(duration) * 60)
        entry = None
        while time.time() < deadline:
            if _f101(check_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro no Check mask. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f101(check_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o Check mask no ComfyUI.')
        videos = _f87(entry)
        if not videos:
            raise RuntimeError('O Check mask terminou, mas não achei o vídeo da máscara no histórico.')
        _f94(status='baixando', mensagem='Baixando a máscara…')
        dest_dir = SAIDAS / f'check-{check_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        baixado = _f89(videos[0], dest_dir)
        destino = dest_dir / 'mascara.mp4'
        if baixado != destino:
            baixado.replace(destino)
        _f94(status='pronto', mensagem='Máscara conferida.', video=f'saidas/check-{check_id}/mascara.mp4', frames=int(round(duration * FPS)), terminado_em=time.time())
    except Exception as e:
        if _f101(check_id):
            return
        _f94(status='erro', mensagem=f'Erro no Check mask: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
FOTO_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f103(foto_id):
    foto = _f91().get('foto') or {}
    return foto.get('id') == foto_id and foto.get('status') == 'cancelado'

def _f104(foto_id, cena, identidade, prompt='', seed=42, resolucao=FOTO_RESOLUCAO_PADRAO, steps=FOTO_STEPS_PADRAO, **_legado):
    listener = None
    try:
        try:
            object_info = json.loads(_f80('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f57(object_info)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para gerar a foto: ' + '; '.join(faltando) + _d('_6M6l<i5gi-CbAIN*9k~<zC4ux+u_h>V}wQw~u(&ze4yOr0I)ioDW^j1QUa9<r2wx*(1_1!lbk%'))
        _f95(status='enviando', mensagem='Enviando o frame e a foto da modelo para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, imagem=None)
        cena_name = _f82(cena[0], cena[1], cena[2])
        identidade_name = _f82(identidade[0], identidade[1], identidade[2])
        if _f103(foto_id):
            return
        workflow = _f56(_f54(), cena_name=cena_name, identidade_name=identidade_name, prompt=prompt, seed=seed, resolucao=resolucao, steps=steps)
        _f95(status='gerando', mensagem='Colocando a modelo no cenário do frame…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, steps)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f103(foto_id):
                return
            foto = _f91().get('foto') or {}
            prog = _f14({**foto, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f95(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f103(foto_id):
            _f85(prompt_id)
            return
        _f95(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f103(foto_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na foto. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f103(foto_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando a foto no ComfyUI (1h).')
        imagens = _f88(entry)
        if not imagens:
            raise RuntimeError('A foto terminou, mas não achei imagem de saída no histórico do ComfyUI.')
        _f95(status='baixando', mensagem='Baixando a foto…')
        dest_dir = SAIDAS / f'foto-{foto_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        baixada = _f89(imagens[0], dest_dir)
        destino = dest_dir / ('foto' + (baixada.suffix or '.png'))
        if baixada != destino:
            baixada.replace(destino)
        _f95(status='pronto', mensagem='Pronto! Modelo no cenário do frame.', imagem=f'saidas/foto-{foto_id}/{destino.name}', terminado_em=time.time())
    except Exception as e:
        if _f103(foto_id):
            return
        _f95(status='erro', mensagem=f'Erro na foto: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
KREA2_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f105(krea2_id):
    krea2 = _f91().get(_d('vsJxLxB')) or {}
    return krea2.get('id') == krea2_id and krea2.get('status') == 'cancelado'

def _f106(krea2_id, prompts, seed=42, formato=KREA2_FORMATO_PADRAO, lora_personagem=KREA2_LORA_PERSONAGEM_PADRAO, forca_personagem=KREA2_FORCA_PERSONAGEM_PADRAO, lora_segunda=KREA2_LORA_SEGUNDA_PADRAO, forca_segunda=KREA2_FORCA_SEGUNDA_PADRAO):
    listener = None
    try:
        try:
            object_info = json.loads(_f80('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f62(object_info, lora_personagem, lora_segunda)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para Gerar Foto: ' + '; '.join(faltando) + '. Confira os modelos de Gerar Foto e reinicie o ComfyUI. As outras abas não dependem disso.')
        workflow = _f60(_f58(), prompts, seed=seed, formato=formato, lora_personagem=lora_personagem, forca_personagem=forca_personagem, lora_segunda=lora_segunda, forca_segunda=forca_segunda)
        save_para_cena = _f59(workflow)
        cenas = sorted(save_para_cena.values())
        _f98(status='gerando', mensagem='Gerando as fotos…', cenas=cenas, formato=_f6(formato), seed=seed, lora_personagem=lora_personagem, forca_personagem=forca_personagem, lora_segunda=lora_segunda, forca_segunda=forca_segunda, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, imagens=None)
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = Krea2Tracker(sampler_ids)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f105(krea2_id):
                return
            krea2 = _f91().get(_d('vsJxLxB')) or {}
            prog = _f16({**krea2, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f98(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f105(krea2_id):
            _f85(prompt_id)
            return
        _f98(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f105(krea2_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro em Gerar Foto. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f105(krea2_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando Gerar Foto no ComfyUI (1h).')
        outputs = entry.get('outputs') or {}
        por_cena = {}
        for node_id, cena in save_para_cena.items():
            for item in (outputs.get(node_id) or {}).get('images') or []:
                if isinstance(item, dict) and item.get('filename'):
                    por_cena[cena] = item
                    break
        faltou = [cena for cena in cenas if cena not in por_cena]
        if faltou:
            raise RuntimeError('Gerar Foto terminou, mas não achei no histórico a(s) cena(s): ' + ', '.join((str(c) for c in faltou)) + '.')
        _f98(status='baixando', mensagem='Baixando as fotos…')
        dest_dir = SAIDAS / f'krea2-{krea2_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        imagens = []
        for cena in cenas:
            baixada = _f89(por_cena[cena], dest_dir)
            destino = dest_dir / f'cena{cena}.png'
            if baixada != destino:
                baixada.replace(destino)
            imagens.append({'cena': cena, 'caminho': f'saidas/krea2-{krea2_id}/{destino.name}'})
        _f98(status='pronto', mensagem=f'Pronto! {len(imagens)} foto(s) gerada(s).', imagens=imagens, terminado_em=time.time())
    except Exception as e:
        if _f105(krea2_id):
            return
        _f98(status='erro', mensagem=f'Erro em Gerar Foto: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
FLOW_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f107(flow_id):
    flow = _f91().get('flow') or {}
    return flow.get('id') == flow_id and flow.get('status') == 'cancelado'

def _f108(flow_id, frame, explicito, seed):
    listener = None
    try:
        try:
            object_info = json.loads(_f80('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f70(object_info, explicito=explicito)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para Preparar Flow: ' + '; '.join(faltando) + '. Instale/confira e reinicie o ComfyUI. As outras abas não dependem disso.')
        _f97(status='enviando', mensagem='Enviando o frame para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, resultados=None, prompt_texto=None)
        frame_name = _f82(frame[0], frame[1], frame[2])
        if _f107(flow_id):
            return
        dimensoes = _f63(frame[1]) or (None, None)
        workflow = _f68(_f67(), frame_name=frame_name, explicito=explicito, seed=seed, largura=dimensoes[0], altura=dimensoes[1])
        _f97(status='gerando', mensagem='Cobrindo com cropped + short e montando máscara, guia e prompt…' if explicito else 'Montando máscara, guia e prompt…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, 30, passos_fixos=False)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f107(flow_id):
                return
            flow = _f91().get('flow') or {}
            prog = _f19({**flow, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f97(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f107(flow_id):
            _f85(prompt_id)
            return
        _f97(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f107(flow_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro em Preparar Flow. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f107(flow_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando Preparar Flow no ComfyUI (1h).')
        imagens, texto = _f71(entry)
        faltou = [nome for chave, nome in (('frame', 'imagem coberta/frame usado'), ('mascara', 'máscara'), ('guia', 'guia composta')) if chave not in imagens]
        if faltou:
            raise RuntimeError('Preparar Flow terminou, mas não achei no histórico: ' + ', '.join(faltou) + '.')
        if not texto:
            raise RuntimeError(_d('h*iB`>#E9doI6y=9a@xP@?Xz4^*NJw){u@X^aZxr_(r=&@3D(*oC#gu9u>f2?-JH4^&!tAo1c;^@~>vX8<eU>>9>n2><?Yh10R=0?n{q%'))
        _f97(status='baixando', mensagem='Baixando imagem, máscara, guia e prompt…')
        dest_dir = SAIDAS / f'flow-{flow_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        nomes = {'frame': 'frame-usado', 'mascara': 'mascara', 'guia': 'guia-composta'}
        resultados = {}
        for chave, item in imagens.items():
            baixada = _f89(item, dest_dir)
            destino = dest_dir / (nomes[chave] + (baixada.suffix or '.png'))
            if baixada != destino:
                baixada.replace(destino)
            resultados[chave] = f'saidas/flow-{flow_id}/{destino.name}'
        prompt_path = dest_dir / 'prompt-flow.txt'
        prompt_path.write_text(texto.rstrip() + '\n', encoding='utf-8')
        resultados['prompt'] = f'saidas/flow-{flow_id}/prompt-flow.txt'
        _f97(status='pronto', mensagem='Pronto! Máscara, guia e prompt-flow.txt gerados.', resultados=resultados, prompt_texto=texto, terminado_em=time.time())
    except Exception as e:
        if _f107(flow_id):
            return
        _f97(status='erro', mensagem=f'Erro em Preparar Flow: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
INPAINT_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f109(inpaint_id):
    inpaint = _f91().get('inpaint') or {}
    return inpaint.get('id') == inpaint_id and inpaint.get('status') == 'cancelado'

def _f110(inpaint_id, imagem, prompt, negativo, seed):
    listener = None
    try:
        try:
            object_info = json.loads(_f80('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f76(object_info, prompt)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para o Inpaint: ' + '; '.join(faltando) + '. Instale/confira e reinicie o ComfyUI. As outras abas não dependem disso.')
        _f96(status='enviando', mensagem='Enviando a foto com a máscara para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, imagens=None)
        imagem_name = _f82(imagem[0], imagem[1], imagem[2])
        if _f109(inpaint_id):
            return
        workflow = _f75(_f74(), imagem_name=imagem_name, prompt=prompt, negativo=negativo, seed=seed)
        _f96(status='gerando', mensagem='Gerando as opções do inpaint no ComfyUI…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, INPAINT_PASSOS, passos_fixos=False)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f109(inpaint_id):
                return
            inpaint = _f91().get('inpaint') or {}
            prog = _f22({**inpaint, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f96(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f83(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f109(inpaint_id):
            _f85(prompt_id)
            return
        _f96(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f109(inpaint_id):
                return
            hist = _f86(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro no Inpaint. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f109(inpaint_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o Inpaint no ComfyUI (1h).')
        imagens = _f77(entry)
        if not imagens:
            raise RuntimeError('O Inpaint terminou, mas não achei imagens de saída no histórico do ComfyUI.')
        _f96(status='baixando', mensagem='Baixando as opções…')
        dest_dir = SAIDAS / f'inpaint-{inpaint_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        caminhos = []
        for i, item in enumerate(imagens, 1):
            baixada = _f89(item, dest_dir)
            destino = dest_dir / (f'opcao-{i}' + (baixada.suffix or '.png'))
            if baixada != destino:
                baixada.replace(destino)
            caminhos.append(f'saidas/inpaint-{inpaint_id}/{destino.name}')
        _f96(status='pronto', mensagem=f'Pronto! {len(caminhos)} opção(ões) de inpaint geradas.', imagens=caminhos, terminado_em=time.time())
    except Exception as e:
        if _f109(inpaint_id):
            return
        _f96(status='erro', mensagem=f'Erro no Inpaint: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()

def _f111(body, content_type):
    m = re.search('boundary=(.+)$', content_type or '')
    if not m:
        return ({}, {})
    boundary = m.group(1).strip().strip('"').encode()
    fields, files = ({}, {})
    for chunk in body.split(b'--' + boundary):
        if b'\r\n\r\n' not in chunk:
            continue
        head, data = chunk.split(b'\r\n\r\n', 1)
        data = data.rstrip(b'\r\n')
        if data.endswith(b'--'):
            data = data[:-2].rstrip(b'\r\n')
        name_m = re.search(b'name="([^"]+)"', head)
        if not name_m:
            continue
        name = name_m.group(1).decode()
        file_m = re.search(b'filename="([^"]*)"', head)
        ctype_m = re.search(b'Content-Type:\\s*([^\\r\\n]+)', head, re.I)
        if file_m and file_m.group(1):
            files[name] = (Path(file_m.group(1).decode()).name, data, ctype_m.group(1).decode().strip() if ctype_m else 'application/octet-stream')
        else:
            fields[name] = data.decode('utf-8', 'replace')
    return (fields, files)

def _f112(fields, duration):
    total_segs = len(_f8(duration)['segments'])
    raw_sel = (fields.get('selected_segments') or '').strip()
    if not raw_sel:
        return list(range(1, total_segs + 1))
    try:
        parsed = json.loads(raw_sel)
        if not isinstance(parsed, list):
            raise ValueError
        selected = sorted({int(n) for n in parsed})
    except Exception:
        try:
            selected = sorted({int(x) for x in raw_sel.split(',') if x.strip()})
        except ValueError:
            raise ValueError('Seleção de segmentos inválida.')
    if not selected:
        raise ValueError('Selecione pelo menos um segmento (card) para gerar.')
    if selected[0] < 1 or selected[-1] > total_segs:
        raise ValueError(f'Segmento fora do plano: este vídeo tem {total_segs} segmento(s).')
    return selected
REQ_COMFY_REPO = 'https://github.com/Comfy-Org/ComfyUI.git'
REQ_NOS = [('ComfyUI-VideoHelperSuite', 'https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git'), ('ComfyUI-GGUF', 'https://github.com/leejet/ComfyUI-GGUF.git'), ('ComfyUI-Impact-Pack', 'https://github.com/ltdrdata/ComfyUI-Impact-Pack.git'), ('ComfyUI-Impact-Subpack', 'https://github.com/ltdrdata/ComfyUI-Impact-Subpack.git'), ('comfyui_controlnet_aux', 'https://github.com/Fannovel16/comfyui_controlnet_aux.git'), (_d('n@F`u^Nr#!_7Xwl3ksBO?_2'), _d('uv4sG`Qn5v+Z0UC9~jPL?_Y^%s(*(&+LO{q^{aEwjc)a2<)P?f%n4D*1XPD^^Z'))]
_HF = 'https://huggingface.co'
REQ_MODELOS = [('Gerar Foto', 'diffusion_models', _d('vsJxLxQE|&&L3C!3<}s-^HIk&|0t0p+LxGr|EOl!s#E'), 13141730784, _HF + _d('_hh$1?4gED&Kei&7$1QuvK`bs=_Au2-rkUE^Qbz~u|d9C`LV=o;}BQF4;GUs>p;Ues1wT~$&->){I)IWt3<g&@4SU^-5Xug4-}JV@<9')), ('Gerar Foto', 'text_encoders', _d('sZhN^xvs}uh#zOc8bZHx<5S8!{$k8F-IR%L^tF1#s{'), 5242467968, _HF + _d('_hh$1?4gED&Kei&7$1QuvK`bs=_Au2-rkUE^Qbz)y<e<w@3zQo*ceLGMGKc=?g7v>#dzHa-GRka>7{hqy+ig~>%Pu**%M317zq')), ('Gerar Foto', 'vae', _d('sZhN^)v?B7+Zboj3m?vO;Z(yd|02vd$$|'), 253806246, _HF + _d('_hh$1?4gED&Kei&7$1QuvK`bs=_Au2-rkUE^Qbz&xkC3|{k_Fq)eu?04<(jn<s8*G{3**a)q;|F=>')), ('Trocar na Foto', 'diffusion_models', _d('sZhN^r?JLk+ZYv<L`%(9v~BGM*J9W(&X)'), 4199565024, _HF + _d('_foc8=C|K!lPpid1XrnQ;Z?(QsA7(K{I;k~wX|@>w@a={rM1dy(o#v#4;0OA?Nh-#w|<dkmY~U0(V1A7zd)@?')), ('Trocar na Foto', 'text_encoders', _d('sZhN^xvs}ugdb<nUK`jc^Hab)?kUkE)Ps%'), 6312105364, _HF + _d('_hh$1?4gED&Kei?9UqP=$zR7l|6z@Jir$ZI>8W|Zy$H2V<F<r$*#%7a4-|uF<X6-xwLQo()xwKs#r}8cuM@c!q^rtg*$G|A85NRr')), ('Trocar na Foto', 'vae', _d('sZhN^)v?B7+Zbn+L`%PM;aB-P{C$ae$dH?E?xTCfw^ge'), 675509688, _HF + _d('_hh$1?4gED&Kei?9UqP=$zR7l|6z@Jir$ZI>8W|Zy$H2V<F<r!-53|v9UqQZ>0ie_{}YXQimr=l|Cx8t=@Ir^>%Pu**%M317zq')), ('Gerar Vídeo', 'diffusion_models', _d('uST{Vr0MiCh(BlaDLbi4-vIeP>U7{F*pQKK{^(}czCx@@<g3JR&j'), 17694586857, _HF + _d('_hh$1?4gED&Kei=DLbi4tpJHD|3A<>&6Lt+`>%VMyiUGJ|Et1n(jryJ4j+tkuSLf<sA7%?ip9TF$%Rz^lz8fJ?5LAn&mLLJ4<62R;Z(yd|02vd$$|')), ('Gerar Vídeo', 'text_encoders', 'umt5_xxl_fp8_e4m3fn_scaled.safetensors', 6735906897, _HF + '/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors'), ('Gerar Vídeo', 'vae', 'wan_2.1_vae.safetensors', 253815318, _HF + '/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors'), ('Gerar Vídeo', 'clip_vision', 'clip_vision_h.safetensors', 1264219396, _HF + '/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/clip_vision/clip_vision_h.safetensors'), ('Gerar Vídeo', 'checkpoints', 'sam3.1_multiplex_fp16.safetensors', 1745546848, _HF + '/Comfy-Org/sam3.1/resolve/main/checkpoints/sam3.1_multiplex_fp16.safetensors'), ('Gerar Vídeo', 'loras', 'Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors', 739472104, _HF + '/lightx2v/Wan2.1-I2V-14B-480P-StepDistill-CfgDistill-Lightx2v/resolve/main/loras/Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors'), ('Preparar Flow', 'checkpoints', _d('vQocD@2bUP$q8WVH3)%V?o-q@@nXz2-IR%L^tF1#s{'), 7105350162, _HF + _d('_iVXA?zhA(_6T3V4+xHC^+t;U)?w{7+@G9z^{qO@y;QeD{Jn&4-4s@c01t;?<v_?d?>Ofh<b#}S^rvUpvk9wC?7iP-(hgVE82')), ('Preparar Flow', 'controlnet', _d('yGXWM__xPw*$EZI3lxritwF*e_F>09)q<3Hw6%25y;HqG`M23|'), 2502139104, _HF + _d('_g}F=`LWq8-x5~S7!{0Z<wlD-`y$aUmV%jc_Uj~==m@Gx`M1Y(*-}-;0~F6==~Tch=_SxP<bi~L^|W^0hf23g@3iz(j#Ep<3?GzY?m@{b=>')), ('Preparar Flow', 'ultralytics/segm', _d('s6wh-<+k*D(-BwEQWwp1<yD9&?f'), 54827683, _HF + _d('_hqp`?W^7`-5Fie3lofD@*UJX=_Au2-rkUE^Qbz;y;Z9~<cHF2&=O9c2Un9~=N#58')), ('Preparar Flow', 'LLM/GGUF', _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSXKx2k#9u15A|+wAmO?^9pE9~='), 4484364960, _HF + _d('_e!cx?!DP>-5yZF7*&jG;a|se@FT`F+JT8;^{6=1y;HdY<+jc*)EgDc1{;=Ut##oH++)o$$exjX|LJ(wu}Sws=DEgWkr!9q2^)}e>0QWl_$kXamY$Ptx2|)Wv`e{J>-OSPh$3M0L>-56<^')), ('Preparar Flow', 'LLM/GGUF', _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSLA`>=GIwMwX6<+6rv(-~dMM;y^Hu2sP-`~'), 877771808, _HF + _d('_e8fr>AlZwlMz(L2OG_8?@Prv>NwUo)!d(M?x#4}wnFts?DfZP-3wWY2N#fa?^ugI{W;lq$&`*{_ONi7wMMZ)rL@Om(Hs@c1p|X-@J7!z^kLmH&ydh$^rJZ1v_`H@r?tj%&Jt3J2Ni^3>>t2rtYX+O&X)'))]
REQ_MANUAIS = [(_d('xm2-8xb?tr*&GUq85@RT^jF9#^*+o'), 'LoRA de personagem padrão do Gerar Foto (login no Civitai)', 'https://civitai.red/models/2311003'), (_d('mUNzY)sxw0-A`xB1t_6d<wBnZ?0%6X+LxGr|EOl!s#E'), 'Segunda LoRA padrão do Gerar Foto (login no Civitai)', 'https://civitai.red/models/655753?modelVersionId=3231284')]
REQ_LOCK = threading.Lock()
REQ_CANCEL = threading.Event()
REQ_PROC = {'proc': None}
REQ_GPU_CACHE = {'em': 0.0, 'nome': None}
REQ_JOB = {'status': 'parado', 'etapa': '', 'item': '', 'percentual': 0.0, 'velocidade': '', 'mensagem': '', 'erro': '', 'log': [], 'iniciado_em': None, 'terminado_em': None, 'falhas': [], 'peso_total': 0, 'peso_feito': 0, 'peso_item': 0, 'fracao_item': 0.0}

class ReqErro(Exception):
    pass

def _f113(n):
    if n is None:
        return '—'
    n = float(n)
    for unidade in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1000 or unidade == 'TB':
            if unidade in ('B', 'KB'):
                return '%d %s' % (n, unidade)
            return ('%.2f %s' % (n, unidade)).replace('.', ',')
        n /= 1000.0
    return '—'

def _f114():
    nome = platform.system()
    if nome == 'Windows':
        return ('windows', 'Windows ' + platform.release())
    if nome == 'Linux':
        return ('linux', 'Linux ' + platform.release())
    return ('outro', nome or 'desconhecido')

def _f115(nome):
    achado = shutil.which(nome)
    if achado:
        return achado
    if _f114()[0] == 'windows':
        candidatos = {'git': ['C:\\Program Files\\Git\\cmd\\git.exe', 'C:\\Program Files (x86)\\Git\\cmd\\git.exe'], 'aria2c': [os.path.expandvars('%LOCALAPPDATA%\\Microsoft\\WinGet\\Links\\aria2c.exe')], 'ffmpeg': [os.path.expandvars('%LOCALAPPDATA%\\Microsoft\\WinGet\\Links\\ffmpeg.exe')], 'nvidia-smi': ['C:\\Windows\\System32\\nvidia-smi.exe']}.get(nome, [])
        for c in candidatos:
            if os.path.isfile(c):
                return c
    return None

def _f116():
    agora = time.time()
    if agora - REQ_GPU_CACHE['em'] < 60:
        return REQ_GPU_CACHE['nome']
    nome = None
    smi = _f115('nvidia-smi')
    if smi:
        try:
            r = subprocess.run([smi, '--query-gpu=name', '--format=csv,noheader'], capture_output=True, text=True, timeout=5)
            if r.returncode == 0 and r.stdout.strip():
                nome = r.stdout.strip().splitlines()[0].strip()
        except Exception:
            nome = None
    REQ_GPU_CACHE.update(em=agora, nome=nome)
    return nome

def _f117(caminho=None):
    if caminho:
        return Path(os.path.expandvars(os.path.expanduser(str(caminho).strip()))).resolve()
    for var in ('ARISFODELES_COMFYUI_DIR', 'COMFYUI_DIR'):
        if os.environ.get(var):
            return Path(os.path.expandvars(os.path.expanduser(os.environ[var]))).resolve()
    casa = Path.home()
    candidatos = [casa / 'ComfyUI', BASE.parent / 'ComfyUI', BASE / 'ComfyUI', casa / 'Documents' / 'ComfyUI', casa / 'Documentos' / 'ComfyUI', casa / 'ComfyUI_windows_portable' / 'ComfyUI', BASE.parent / 'ComfyUI_windows_portable' / 'ComfyUI']
    if _f114()[0] == 'windows':
        candidatos.append(Path('C:\\ComfyUI'))
    for c in candidatos:
        if (c / 'main.py').is_file():
            return c.resolve()
    return (casa / 'ComfyUI').resolve()

def _f118(comfy):
    if _f114()[0] == 'windows':
        return comfy / 'venv' / 'Scripts' / 'python.exe'
    return comfy / 'venv' / 'bin' / 'python'

def _f119(comfy):
    venv = comfy / 'venv'
    if _f114()[0] == 'windows':
        p = venv / 'Lib' / 'site-packages'
        return p if p.is_dir() else None
    achados = sorted(venv.glob('lib/python*/site-packages'))
    return achados[0] if achados else None

def _f120(comfy, nome):
    sp = _f119(comfy)
    return bool(sp and (sp / nome).exists())

def _f121(id_, grupo, nome, detalhe, estado, tamanho=None, link=None):
    return {'id': id_, 'grupo': grupo, 'nome': nome, 'detalhe': detalhe, 'estado': estado, 'tamanho': tamanho, 'tamanho_txt': _f113(tamanho), 'link': link}

def _f122(comfy):
    sistema, sistema_nome = _f114()
    itens = []
    itens.append(_f121('sistema', 'Sistema', 'Sistema operacional', sistema_nome, 'ok' if sistema in ('windows', 'linux') else 'aviso'))
    itens.append(_f121('python', 'Sistema', 'Python', '%d.%d.%d (%s)' % (sys.version_info[0], sys.version_info[1], sys.version_info[2], sys.executable), 'ok' if (3, 10) <= sys.version_info[:2] <= (3, 13) else 'aviso'))
    gpu = _f116()
    itens.append(_f121('gpu', 'Sistema', 'Placa de vídeo NVIDIA', gpu or 'nvidia-smi não respondeu (driver instalado?)', 'ok' if gpu else 'aviso'))
    for id_, nome, detalhe in (('git', 'Git', 'para baixar o ComfyUI e os nós'), ('aria2', 'aria2', 'download rápido com retomada (sem ele, usa o download interno)'), ('ffmpeg', 'ffmpeg', 'para o vídeo com áudio')):
        exe = _f115('aria2c' if id_ == 'aria2' else id_)
        itens.append(_f121(id_, 'Sistema', nome, exe or detalhe, 'ok' if exe else 'aviso'))
    tem_comfy = (comfy / 'main.py').is_file()
    itens.append(_f121('comfyui', 'ComfyUI', 'ComfyUI', str(comfy), 'ok' if tem_comfy else 'falta', 300000000))
    venv_py = _f118(comfy)
    itens.append(_f121('venv', 'ComfyUI', 'Ambiente Python (venv)', str(venv_py), 'ok' if venv_py.is_file() else 'falta'))
    itens.append(_f121('torch', 'ComfyUI', 'PyTorch com CUDA', 'instalado no venv' if _f120(comfy, 'torch') else 'download de vários GB na primeira vez', 'ok' if _f120(comfy, 'torch') else 'falta', 6000000000))
    deps_ok = _f120(comfy, 'aiohttp') and _f120(comfy, 'yaml')
    itens.append(_f121('deps', 'ComfyUI', 'Dependências do ComfyUI', 'requirements.txt do ComfyUI', 'ok' if deps_ok else 'falta', 800000000))
    for nome, _url in REQ_NOS:
        pasta = comfy / 'custom_nodes' / nome
        detalhe = str(pasta)
        estado = 'ok' if pasta.is_dir() and any(pasta.iterdir()) else 'falta'
        if nome == 'ComfyUI-Impact-Subpack' and estado == 'ok' and (not _f120(comfy, 'ultralytics')):
            estado = 'parcial'
            detalhe = 'pasta presente, falta o pacote ultralytics'
        itens.append(_f121('no:' + nome, 'Nós customizados', nome, detalhe, estado, 100000000))
    for grupo, pasta, nome, tamanho, _url in REQ_MODELOS:
        arq = comfy / 'models' / pasta / nome
        if arq.is_file() and arq.stat().st_size == tamanho:
            estado, detalhe = ('ok', 'models/' + pasta + '/')
        elif arq.is_file() or Path(str(arq) + '.part').is_file():
            parcial = arq if arq.is_file() else Path(str(arq) + '.part')
            estado = 'parcial'
            detalhe = 'baixado %s de %s, continua de onde parou' % (_f113(parcial.stat().st_size), _f113(tamanho))
        else:
            estado, detalhe = ('falta', 'models/' + pasta + '/')
        itens.append(_f121('modelo:' + nome, 'Modelos · ' + grupo, nome, detalhe, estado, tamanho))
    for nome, detalhe, link in REQ_MANUAIS:
        presente = False
        loras = comfy / 'models' / 'loras'
        if loras.is_dir():
            presente = any((p.is_file() and p.stat().st_size > 0 for p in loras.glob('*.safetensors') if nome.split(' ')[0].lower() in p.name.lower()))
        itens.append(_f121('manual:' + nome, 'Manual · Civitai', nome, 'presente em models/loras/' if presente else detalhe + ' — salve em models/loras/', 'ok' if presente else 'manual', None, link))
    return itens

def _f123(comfy):
    itens = _f122(comfy)
    automaticos = [i for i in itens if i['estado'] != 'manual']
    faltando = 0
    for i in itens:
        if i['estado'] in ('falta', 'parcial') and i['tamanho']:
            if i['id'].startswith('modelo:'):
                arq = None
                for _g, pasta, nome, tamanho, _u in REQ_MODELOS:
                    if nome == i['nome']:
                        arq = comfy / 'models' / pasta / nome
                        break
                parcial = 0
                if arq is not None:
                    for cand in (arq, Path(str(arq) + '.part')):
                        if cand.is_file():
                            parcial = max(parcial, cand.stat().st_size)
                faltando += max(0, i['tamanho'] - parcial)
            else:
                faltando += i['tamanho']
    if any((i['id'].startswith('no:') and i['estado'] != 'ok' for i in itens)):
        faltando += 500000000
    total_modelos = sum((m[3] for m in REQ_MODELOS))
    try:
        livre = shutil.disk_usage(comfy if comfy.exists() else comfy.parent).free
    except Exception:
        livre = None
    sistema, sistema_nome = _f114()
    avisos = []
    if sistema not in ('windows', 'linux'):
        avisos.append('Sistema %s não é Windows nem Linux: a instalação automática pode não funcionar.' % sistema_nome)
    if not _f116():
        avisos.append('Placa NVIDIA não detectada (nvidia-smi). Instale o driver proprietário antes de gerar; a instalação continua mesmo assim.')
    if livre is not None and faltando and (livre < faltando):
        avisos.append('Espaço livre no disco (%s) é menor que o que falta baixar (%s).' % (_f113(livre), _f113(faltando)))
    return {'sistema': sistema, 'sistema_nome': sistema_nome, 'comfy_dir': str(comfy), 'itens': itens, 'total_modelos': total_modelos, 'total_modelos_txt': _f113(total_modelos), 'faltando': faltando, 'faltando_txt': _f113(faltando), 'disco_livre': livre, 'disco_livre_txt': _f113(livre), 'pronto': all((i['estado'] in ('ok', 'aviso') for i in automaticos)), 'avisos': avisos}

def _f124():
    with REQ_LOCK:
        job = dict(REQ_JOB)
        job['log'] = list(REQ_JOB['log'])
        job['falhas'] = list(REQ_JOB['falhas'])
        return job

def _f125(**kw):
    with REQ_LOCK:
        REQ_JOB.update(kw)
        total = REQ_JOB['peso_total'] or 0
        feito = REQ_JOB['peso_feito'] + REQ_JOB['peso_item'] * REQ_JOB['fracao_item']
        if total > 0:
            REQ_JOB['percentual'] = max(0.0, min(100.0, 100.0 * feito / total))

def _f126(linha):
    linha = str(linha).rstrip()
    if not linha:
        return
    with REQ_LOCK:
        REQ_JOB['log'].append(linha)
        del REQ_JOB['log'][:-120]

def _f127(peso, fracao=0.0):
    _f125(peso_item=peso, fracao_item=fracao)

def _f128(peso):
    with REQ_LOCK:
        feito = REQ_JOB['peso_feito'] + peso
    _f125(peso_feito=feito, peso_item=0, fracao_item=0.0, velocidade='')

def _f129():
    if REQ_CANCEL.is_set():
        raise ReqErro('Instalação parada por você. O que já baixou fica guardado e continua de onde parou.')

def _f130(cmd, cwd=None, rotulo=''):
    _f129()
    _f126('$ ' + ' '.join((str(c) for c in cmd)))
    proc = subprocess.Popen([str(c) for c in cmd], cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', bufsize=1)
    REQ_PROC['proc'] = proc
    try:
        for linha in proc.stdout:
            _f126(linha)
            if REQ_CANCEL.is_set():
                proc.terminate()
                break
        proc.wait()
    finally:
        REQ_PROC['proc'] = None
    _f129()
    if proc.returncode != 0:
        raise ReqErro('%s falhou (código %s). Veja o registro acima.' % (rotulo or cmd[0], proc.returncode))
    return proc.returncode

def _f131(id_pacote, nome):
    winget = _f115('winget')
    if not winget:
        return False
    _f126('Instalando %s pelo winget...' % nome)
    try:
        _f130([winget, 'install', '--id', id_pacote, '-e', '--accept-source-agreements', '--accept-package-agreements'], rotulo=nome)
        return True
    except ReqErro as e:
        _f126('[aviso] %s' % e)
        return False

def _f132():
    git = _f115('git')
    if git:
        return git
    sistema, _ = _f114()
    if sistema == 'windows' and _f131('Git.Git', 'Git'):
        git = _f115('git')
        if git:
            return git
        raise ReqErro('O Git foi instalado pelo winget, mas ainda não aparece no PATH. Feche e reabra o @arisfodeles e clique de novo.')
    if sistema == 'linux':
        raise ReqErro('Falta o Git. Instale no terminal com: sudo apt install git — depois clique de novo. (A aba não pede senha de administrador.)')
    raise ReqErro('Falta o Git. Instale de https://git-scm.com e clique de novo.')

def _f133(git, url, destino, nome):
    if (destino / '.git').is_dir():
        _f126('%s já existe, conferindo atualização...' % nome)
        try:
            _f130([git, '-C', str(destino), 'pull', '--ff-only'], rotulo='Atualizar ' + nome)
        except ReqErro as e:
            _f126('[aviso] Não atualizei %s (%s). Seguindo com o que já está na pasta.' % (nome, e))
        return
    if destino.exists() and any(destino.iterdir()):
        raise ReqErro('A pasta %s já existe e não é um repositório git. Não vou mexer nela: renomeie a pasta ou escolha outro caminho e clique de novo.' % destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    _f130([git, 'clone', url, str(destino)], rotulo='Baixar ' + nome)

def _f134(linha):
    m = re.search('\\((\\d+(?:\\.\\d+)?)%\\)', linha)
    if not m:
        return (None, '')
    fracao = min(1.0, float(m.group(1)) / 100.0)
    v = re.search('DL:([0-9.]+[KMGT]?i?B)', linha)
    velocidade = v.group(1).replace('iB', 'B') + '/s' if v else ''
    return (fracao, velocidade)

def _f135(aria2, url, destino, esperado, nome):
    destino.parent.mkdir(parents=True, exist_ok=True)
    cmd = [aria2, '-c', '-x', '8', '-s', '8', '-k', '1M', '--file-allocation=none', '--auto-file-renaming=false', '--summary-interval=1', '--console-log-level=notice', '-d', str(destino.parent), '-o', destino.name, url]
    _f126('$ aria2c ... ' + nome)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', bufsize=1)
    REQ_PROC['proc'] = proc
    try:
        for linha in proc.stdout:
            fracao, velocidade = _f134(linha)
            if fracao is not None:
                _f125(fracao_item=fracao, velocidade=velocidade)
            elif linha.strip() and '[#' not in linha:
                _f126(linha)
            if REQ_CANCEL.is_set():
                proc.terminate()
                break
        proc.wait()
    finally:
        REQ_PROC['proc'] = None
    _f129()
    if proc.returncode != 0:
        raise ReqErro('aria2 falhou em %s (código %s).' % (nome, proc.returncode))

def _f136(url, destino, esperado, nome):
    destino.parent.mkdir(parents=True, exist_ok=True)
    ja = destino.stat().st_size if destino.is_file() else 0
    if ja > esperado:
        raise ReqErro('%s está maior que o esperado (%s > %s). Não apaguei nada: confira o arquivo em %s.' % (nome, _f113(ja), _f113(esperado), destino))
    _f126('Baixando %s (download interno, retomando de %s)...' % (nome, _f113(ja)))
    _f129()
    pedido = urllib.request.Request(url, headers={'User-Agent': 'arisfodeles-requisitos'})
    if ja:
        pedido.add_header('Range', 'bytes=%d-' % ja)
    with urllib.request.urlopen(pedido, timeout=60) as resp:
        retomou = ja and resp.status == 206
        modo = 'ab' if retomou else 'wb'
        feito = ja if retomou else 0
        inicio = time.time()
        ultimo = inicio
        with open(destino, modo) as arq:
            while True:
                _f129()
                bloco = resp.read(1024 * 1024)
                if not bloco:
                    break
                arq.write(bloco)
                feito += len(bloco)
                agora = time.time()
                if agora - ultimo >= 0.5:
                    ultimo = agora
                    decorrido = max(0.1, agora - inicio)
                    vel = (feito - (ja if retomou else 0)) / decorrido
                    _f125(fracao_item=min(1.0, feito / esperado), velocidade=_f113(vel) + '/s')

def _f137(comfy, grupo, pasta, nome, esperado, url):
    destino = comfy / 'models' / pasta / nome
    if destino.is_file() and destino.stat().st_size == esperado:
        _f126('[já completo] ' + nome)
        return
    if destino.is_file() and destino.stat().st_size > esperado:
        raise ReqErro('%s está maior que o esperado. Não apaguei nada: confira o arquivo em %s.' % (nome, destino))
    _f125(etapa='Baixando modelos · ' + grupo, item=nome)
    parcial = Path(str(destino) + '.part')
    ja_baixado = max(destino.stat().st_size if destino.is_file() else 0, parcial.stat().st_size if parcial.is_file() else 0)
    _f127(max(0, esperado - ja_baixado))
    alvo = destino if destino.is_file() else parcial
    aria2 = _f115('aria2c')
    if aria2:
        try:
            _f135(aria2, url, alvo, esperado, nome)
        except ReqErro:
            if REQ_CANCEL.is_set():
                raise
            _f126('[aviso] aria2 falhou em %s, tentando o download interno.' % nome)
            _f136(url, alvo, esperado, nome)
    else:
        _f136(url, alvo, esperado, nome)
    tamanho = alvo.stat().st_size if alvo.is_file() else 0
    if tamanho != esperado:
        raise ReqErro('%s ficou com %s, esperado %s. Clique de novo para continuar o download.' % (nome, _f113(tamanho), _f113(esperado)))
    if alvo != destino:
        os.replace(alvo, destino)
        controle = Path(str(alvo) + '.aria2')
        if controle.is_file():
            controle.unlink()
    _f126('[OK] ' + nome)
    _f128(REQ_JOB['peso_item'])

def _f138(comfy):
    sistema, _ = _f114()
    venv_py = _f118(comfy)
    if sistema == 'windows':
        arq = BASE / 'abrir-tudo-arisfodeles.bat'
        conteudo = '@echo off\r\ntitle Arisfodeles - Character switch\r\nset AIOHTTP_NOSENDFILE=1\r\nstart "ComfyUI" /d "%s" "%s" main.py --listen 127.0.0.1 --port 8188\r\ntimeout /t 5 >nul\r\ncd /d "%%~dp0"\r\nstart "" http://127.0.0.1:3010\r\n"%s" servidor.py\r\npause\r\n' % (comfy, venv_py, sys.executable)
    else:
        arq = BASE / 'abrir-tudo-arisfodeles.sh'
        conteudo = '#!/usr/bin/env bash\n# Sobe o ComfyUI (8188) e o @arisfodeles (3010).\nexport AIOHTTP_NOSENDFILE=1\ncd "%s" && "%s" main.py --listen 127.0.0.1 --port 8188 &\nCOMFY_PID=$!\ntrap \'kill $COMFY_PID 2>/dev/null\' EXIT INT TERM\nfor i in $(seq 1 120); do\n  curl -s -o /dev/null http://127.0.0.1:8188/ && break\n  sleep 2\ndone\n( sleep 2; xdg-open http://127.0.0.1:3010 >/dev/null 2>&1 || true ) &\ncd "%s" && python3 servidor.py\n' % (comfy, venv_py, BASE)
    arq.write_text(conteudo, encoding='utf-8')
    if sistema != 'windows':
        arq.chmod(493)
    return arq

def _f139(caminho=None):
    comfy = _f117(caminho)
    sistema, sistema_nome = _f114()
    falhas = []
    try:
        resumo = _f123(comfy)
        _f125(status='instalando', etapa='Conferindo o sistema', item=sistema_nome, mensagem='', erro='', iniciado_em=time.time(), terminado_em=None, falhas=[], peso_total=max(1, resumo['faltando']), peso_feito=0, peso_item=0, fracao_item=0.0, velocidade='')
        _f126('Sistema: %s | ComfyUI em: %s' % (sistema_nome, comfy))
        _f126('Falta baixar cerca de %s (modelos: %s no total).' % (resumo['faltando_txt'], resumo['total_modelos_txt']))
        for aviso in resumo['avisos']:
            _f126('[aviso] ' + aviso)
        if resumo['disco_livre'] is not None and resumo['faltando'] > resumo['disco_livre']:
            raise ReqErro('Espaço livre insuficiente: faltam %s e o disco tem %s livres.' % (resumo['faltando_txt'], resumo['disco_livre_txt']))
        git = _f132()
        if sistema == 'windows':
            if not _f115('aria2c'):
                _f131('aria2.aria2', 'aria2')
            if not _f115('ffmpeg'):
                _f131('Gyan.FFmpeg', 'ffmpeg')
        elif not _f115('ffmpeg'):
            _f126('[aviso] ffmpeg não encontrado. Se o vídeo com áudio falhar, instale com: sudo apt install ffmpeg')
        _f125(etapa='ComfyUI', item='ComfyUI')
        if (comfy / 'main.py').is_file():
            _f133(git, REQ_COMFY_REPO, comfy, 'ComfyUI')
        else:
            _f127(300000000)
            _f133(git, REQ_COMFY_REPO, comfy, 'ComfyUI')
            _f128(300000000)
        venv_py = _f118(comfy)
        _f125(etapa='Ambiente Python', item='venv')
        if not venv_py.is_file():
            _f126('Criando o ambiente Python (venv)...')
            try:
                _f130([sys.executable, '-m', 'venv', str(comfy / 'venv')], rotulo='Criar venv')
            except ReqErro:
                if sistema == 'linux':
                    raise ReqErro('Não consegui criar o venv. Instale no terminal: sudo apt install python3-venv python3-pip — depois clique de novo.')
                raise ReqErro("Não consegui criar o venv. Instale o Python 3.12 de https://www.python.org/downloads/ marcando 'Add python.exe to PATH' (o Python embutido do ComfyUI portátil não cria venv) e abra o @arisfodeles com ele.")
        _f125(etapa='PyTorch e dependências', item='pip')
        _f130([venv_py, '-m', 'pip', 'install', '--upgrade', 'pip', 'wheel', 'setuptools'], rotulo='pip')
        if not _f120(comfy, 'torch'):
            _f125(item='PyTorch com CUDA (vários GB)')
            _f127(6000000000)
            _f130([venv_py, '-m', 'pip', 'install', 'torch', 'torchvision', 'torchaudio', '--index-url', 'https://download.pytorch.org/whl/cu128'], rotulo='PyTorch CUDA')
            _f128(6000000000)
        else:
            _f126('[já completo] PyTorch')
        if not (_f120(comfy, 'aiohttp') and _f120(comfy, 'yaml')):
            _f125(item='Dependências do ComfyUI')
            _f127(800000000)
            _f130([venv_py, '-m', 'pip', 'install', '-r', str(comfy / 'requirements.txt')], rotulo='Dependências do ComfyUI')
            _f128(800000000)
        else:
            _f126('[já completo] Dependências do ComfyUI')
        try:
            _f130([venv_py, '-c', "import torch; print('[OK] PyTorch', torch.__version__, '| CUDA:', torch.cuda.is_available())"], rotulo='Conferir PyTorch')
        except ReqErro as e:
            falhas.append(str(e))
        _f125(etapa='Nós customizados')
        algum_no_novo = False
        for nome, url in REQ_NOS:
            _f125(item=nome)
            destino = comfy / 'custom_nodes' / nome
            if destino.is_dir() and any(destino.iterdir()):
                _f133(git, url, destino, nome)
            else:
                algum_no_novo = True
                _f127(100000000)
                _f133(git, url, destino, nome)
                _f128(100000000)
        _f125(etapa='Dependências dos nós')
        if algum_no_novo or not _f120(comfy, 'ultralytics'):
            _f127(500000000)
            for nome, _url in REQ_NOS:
                _f125(item=nome)
                req_txt = comfy / 'custom_nodes' / nome / 'requirements.txt'
                if req_txt.is_file():
                    try:
                        _f130([venv_py, '-m', 'pip', 'install', '-r', str(req_txt)], rotulo='Dependências de ' + nome)
                    except ReqErro as e:
                        falhas.append(str(e))
            gguf_req = comfy / 'custom_nodes' / _d('n@F`u^Nr#!_7Xwl3ksBO?_2') / 'requirements_gguf.txt'
            if gguf_req.is_file():
                _f125(item=_d('n@F`u^Nr#!_7Xwl3ksBO?_7p)-3#gwk^'))
                try:
                    _f130([venv_py, '-m', 'pip', 'install', '-r', str(gguf_req)], rotulo=_d('oI<Ed<h*F8(jHO98Cs`6)pUkE^=$Px!m^xu?yq{-'))
                except ReqErro as e:
                    falhas.append(str(e) + ' O Preparar Flow pode não abrir sem isso.')
            impact_install = comfy / 'custom_nodes' / 'ComfyUI-Impact-Pack' / 'install.py'
            if impact_install.is_file():
                _f125(item='ComfyUI-Impact-Pack')
                try:
                    _f130([venv_py, 'install.py'], cwd=impact_install.parent, rotulo='Instalador do Impact Pack')
                except ReqErro as e:
                    falhas.append(str(e))
            if not _f120(comfy, 'ultralytics'):
                _f125(item='ultralytics')
                try:
                    _f130([venv_py, '-m', 'pip', 'install', 'ultralytics'], rotulo='ultralytics')
                except ReqErro as e:
                    falhas.append(str(e))
            _f128(500000000)
        for grupo, pasta, nome, tamanho, url in REQ_MODELOS:
            try:
                _f137(comfy, grupo, pasta, nome, tamanho, url)
            except ReqErro as e:
                if REQ_CANCEL.is_set():
                    raise
                falhas.append(str(e))
                _f126('[erro] ' + str(e))
        abridor = _f138(comfy)
        _f126('Abridor criado: ' + str(abridor))
        final = _f123(comfy)
        _f125(peso_feito=REQ_JOB['peso_total'], peso_item=0, fracao_item=0.0, velocidade='', terminado_em=time.time(), falhas=falhas)
        if final['pronto'] and (not falhas):
            _f125(status='concluido', etapa='Pronto', item='', mensagem='Tudo instalado. Feche e reabra pelo abridor %s (sobe o ComfyUI e o @arisfodeles juntos). Se o ComfyUI já estava aberto, reinicie ele para carregar os nós novos. Faltam só as LoRAs manuais do Civitai, se for usar o Gerar Foto.' % abridor.name)
        else:
            _f125(status='parcial', etapa='Terminando com avisos', item='', mensagem='A instalação terminou com itens pendentes (veja o registro). Clique de novo para continuar de onde parou: o que já está completo é pulado.')
    except ReqErro as e:
        _f125(status='cancelado' if REQ_CANCEL.is_set() else 'erro', erro=str(e), mensagem=str(e), velocidade='', terminado_em=time.time(), falhas=falhas)
        _f126('[erro] ' + str(e))
    except Exception as e:
        _f125(status='erro', erro='Erro inesperado: %r' % e, mensagem='Erro inesperado: %r' % e, velocidade='', terminado_em=time.time(), falhas=falhas)
        _f126('[erro] Erro inesperado: %r' % e)

class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        return self.rfile.read(int(self.headers.get('Content-Length') or 0))

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ('/', '/index.html'):
            html = (BASE / 'interface.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        elif path in ('/logo.png', '/favicon.ico'):
            logo = (BASE / 'logo.png').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'image/png')
            self.send_header('Content-Length', str(len(logo)))
            self.end_headers()
            self.wfile.write(logo)
        elif path == '/api/status':
            tpl_info = {'importado': False, 'embutido': True, 'origem': 'embutido', 'validacao': _f33(_f30())}
            estado = _f91()
            self._json({'comfyui': _f81(), 'template': tpl_info, 'job': _f24(estado.get('job')), 'check': _f13(estado.get('check')), 'foto': _f15(estado.get('foto')), 'inpaint': _f23(estado.get('inpaint')), 'flow': _f20(estado.get('flow')), _d('vsJxLxB'): _f17(estado.get(_d('vsJxLxB')))})
        elif path == _d('_eQ8jrL);*-A@<G1qgw3'):
            try:
                object_info = json.loads(_f80('/object_info', timeout=15))
                loras = _f61(object_info)
            except Exception:
                loras = []
            if loras:
                self._json({'ok': True, 'loras': loras, 'padrao_personagem': KREA2_LORA_PERSONAGEM_PADRAO, 'padrao_segunda': KREA2_LORA_SEGUNDA_PADRAO})
            else:
                self._json({'ok': False, 'loras': [], 'padrao_personagem': KREA2_LORA_PERSONAGEM_PADRAO, 'padrao_segunda': KREA2_LORA_SEGUNDA_PADRAO, 'erro': 'Não consegui listar as LoRAs do ComfyUI; ficam os padrões.'}, 503)
        elif path == '/api/job':
            self._json({'job': _f24(_f91().get('job'))})
        elif path == '/api/requisitos':
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            caminho = (qs.get('caminho') or [None])[0]
            comfy = _f117(caminho)
            dados = _f123(comfy)
            dados['job'] = _f124()
            self._json(dados)
        elif path.startswith('/saidas/'):
            self._serve_file(SAIDAS / urllib.parse.unquote(path[len('/saidas/'):]))
        else:
            self._json({'erro': 'não encontrado'}, 404)

    def _serve_file(self, fp):
        fp = fp.resolve()
        if SAIDAS.resolve() not in fp.parents or not fp.is_file():
            return self._json({'erro': 'arquivo não encontrado'}, 404)
        data = fp.read_bytes()
        ctype = mimetypes.guess_type(fp.name)[0] or 'application/octet-stream'
        rng = self.headers.get('Range')
        if rng and (m := re.match('bytes=(\\d+)-(\\d*)', rng)):
            start = int(m.group(1))
            end = int(m.group(2)) if m.group(2) else len(data) - 1
            end = min(end, len(data) - 1)
            self.send_response(206)
            self.send_header('Content-Range', f'bytes {start}-{end}/{len(data)}')
            data = data[start:end + 1]
        else:
            self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if path == '/api/cancelar':
            self._body()
            estado = _f91()
            job = estado.get('job') or {}
            check = estado.get('check') or {}
            foto = estado.get('foto') or {}
            flow = estado.get('flow') or {}
            inpaint = estado.get('inpaint') or {}
            krea2 = estado.get(_d('vsJxLxB')) or {}
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') not in FOTO_ATIVOS) and (flow.get('status') not in FLOW_ATIVOS) and (inpaint.get('status') not in INPAINT_ATIVOS) and (krea2.get('status') in KREA2_ATIVOS):
                _f98(status='cancelado', mensagem='Gerar Foto parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f85(krea2.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') not in FOTO_ATIVOS) and (flow.get('status') not in FLOW_ATIVOS) and (krea2.get('status') not in KREA2_ATIVOS) and (inpaint.get('status') in INPAINT_ATIVOS):
                _f96(status='cancelado', mensagem='Inpaint parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f85(inpaint.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') not in FOTO_ATIVOS) and (krea2.get('status') not in KREA2_ATIVOS) and (flow.get('status') in FLOW_ATIVOS):
                _f97(status='cancelado', mensagem='Preparar Flow parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f85(flow.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (krea2.get('status') not in KREA2_ATIVOS) and (foto.get('status') in FOTO_ATIVOS):
                _f95(status='cancelado', mensagem='Foto parada por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f85(foto.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and krea2.get('status') not in KREA2_ATIVOS and (check.get('status') in CHECK_ATIVOS):
                _f94(status='cancelado', mensagem='Check mask parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f85(check.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS:
                return self._json({'erro': 'Não há geração em andamento para parar.'}, 409)
            slots = job.get('slots') or []
            for slot in slots:
                if slot.get('status') == 'gerando':
                    slot['status'] = 'cancelado'
            _f93(status='cancelado', mensagem='Geração parada por você. O ComfyUI continua aberto e pronto para outra geração.', slots=slots, terminado_em=time.time())
            erros = _f85(job.get('prompt_id'))
            return self._json({'ok': True, 'avisos': erros})
        if path == '/api/requisitos/instalar':
            corpo = self._body()
            caminho = None
            try:
                caminho = json.loads(corpo or b'{}').get('caminho')
            except Exception:
                caminho = None
            if _f124()['status'] == 'instalando':
                return self._json({'erro': 'A instalação já está rodando.'}, 409)
            REQ_CANCEL.clear()
            with REQ_LOCK:
                REQ_JOB['log'] = []
            threading.Thread(target=_f139, daemon=True, args=(caminho,)).start()
            return self._json({'ok': True})
        if path == '/api/requisitos/parar':
            self._body()
            REQ_CANCEL.set()
            proc = REQ_PROC.get('proc')
            if proc is not None:
                try:
                    proc.terminate()
                except Exception:
                    pass
            return self._json({'ok': True})
        if path == '/api/check-mask':
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'Já existe um Check mask em andamento. Espere terminar.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Preparar Flow ainda está gerando. Espere terminar ou pare.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Gerar Foto ainda está gerando. Espere terminar ou pare.'}, 409)
            if 'video' not in files or 'referencia' not in files:
                return self._json({'erro': 'Envie o vídeo original e a imagem de referência.'}, 400)
            try:
                duration = float(fields.get('duracao') or 0)
            except ValueError:
                return self._json({'erro': 'Duração inválida.'}, 400)
            if duration <= 0:
                return self._json({'erro': 'Não consegui detectar a duração do vídeo. Tente outro arquivo (mp4).'}, 400)
            margem = (fields.get('margem') or 'folgada').strip().lower()
            if margem not in MARGENS:
                return self._json({'erro': 'Margem inválida. Escolha apertada, normal ou folgada.'}, 400)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            check_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f94(id=check_id, status='enviando', mensagem='Preparando…', video=None, frames=None, margem=margem, duracao=duration, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f102, daemon=True, args=(check_id, files['video'], files['referencia'], fields.get('replace', 'true') == 'true', duration, margem)).start()
            return self._json({'ok': True, 'check_id': check_id, 'margem': margem})
        if path == '/api/gerar':
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            job = estado.get('job') or {}
            if job.get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Preparar Flow ainda está gerando. Espere terminar ou pare.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Gerar Foto ainda está gerando. Espere terminar ou pare.'}, 409)
            if 'video' not in files or 'referencia' not in files:
                return self._json({'erro': 'Envie o vídeo original e a imagem de referência.'}, 400)
            try:
                duration = float(fields.get('duracao') or 0)
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Duração ou seed inválidos.'}, 400)
            if duration <= 0:
                return self._json({'erro': 'Não consegui detectar a duração do vídeo. Tente outro arquivo (mp4).'}, 400)
            try:
                selected = _f112(fields, duration)
            except ValueError as e:
                return self._json({'erro': str(e)}, 400)
            resolucao = (fields.get('resolucao') or 'media').strip().lower()
            if resolucao not in RESOLUCOES:
                return self._json({'erro': 'Resolução inválida. Escolha baixa, média ou alta.'}, 400)
            margem = (fields.get('margem') or 'folgada').strip().lower()
            if margem not in MARGENS:
                return self._json({'erro': 'Margem inválida. Escolha apertada, normal ou folgada.'}, 400)
            plan = _f8(duration, selected, resolucao)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            job_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f93(id=job_id, status='enviando', mensagem='Preparando…', final=None, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, segmentos=[], aviso=None, plano=plan, resolucao=resolucao, seed=seed, margem=margem, slots=_f9(plan, selected), selected_segments=selected)
            threading.Thread(target=_f100, daemon=True, args=(job_id, files['video'], files['referencia'], (fields.get('prompt') or '').strip(), seed, fields.get('replace', 'true') == 'true', duration, selected, resolucao, margem)).start()
            return self._json({'ok': True, 'job_id': job_id, 'plano': plan, 'seed': seed})
        if path == '/api/foto':
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'Já existe uma foto gerando. Espere terminar.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Preparar Flow ainda está gerando. Espere terminar ou pare.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Gerar Foto ainda está gerando. Espere terminar ou pare.'}, 409)
            foto_res = _f0(fields.get('foto_resolucao'))
            foto_st = FOTO_STEPS_FIXO
            if 'cena' not in files:
                return self._json({'erro': 'Envie o frame do vídeo.'}, 400)
            if 'identidade' not in files:
                return self._json({'erro': 'Envie a foto da modelo.'}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            foto_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f95(id=foto_id, status='enviando', mensagem='Preparando…', imagem=None, seed=seed, resolucao=foto_res, steps=foto_st, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f104, daemon=True, args=(foto_id, files['cena'], files['identidade'], (fields.get('prompt') or '').strip(), seed, foto_res, foto_st)).start()
            return self._json({'ok': True, 'foto_id': foto_id, 'seed': seed, 'resolucao': foto_res, 'steps': foto_st})
        if path == _d('_eQ8jrL);*-A@'):
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Preparar Flow ainda está gerando. Espere terminar ou pare.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de foto em andamento. Espere terminar.'}, 409)
            prompts = [(fields.get(f'prompt{i}') or '').strip() for i in range(1, KREA2_CENAS + 1)]
            cenas = [i + 1 for i, texto in enumerate(prompts) if texto]
            if not cenas:
                return self._json({'erro': 'Escreva pelo menos um prompt de cena para gerar.'}, 400)
            try:
                formato = _f6(fields.get('formato'))
                lora_personagem, forca_personagem, lora_segunda, forca_segunda = _f5(fields)
            except ValueError as e:
                return self._json({'erro': str(e)}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            krea2_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f98(id=krea2_id, status='enviando', mensagem='Preparando…', imagens=None, prompts=prompts, cenas=cenas, formato=formato, seed=seed, lora_personagem=lora_personagem, forca_personagem=forca_personagem, lora_segunda=lora_segunda, forca_segunda=forca_segunda, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f106, daemon=True, args=(krea2_id, prompts, seed, formato, lora_personagem, forca_personagem, lora_segunda, forca_segunda)).start()
            return self._json({'ok': True, _d('vsJxLxQD`K'): krea2_id, 'seed': seed, 'formato': formato, 'cenas': cenas, 'lora_personagem': lora_personagem, 'forca_personagem': forca_personagem, 'lora_segunda': lora_segunda, 'forca_segunda': forca_segunda})
        if path == '/api/foto-flow':
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Já existe um Preparar Flow gerando. Espere terminar.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Gerar Foto ainda está gerando. Espere terminar ou pare.'}, 409)
            explicito = fields.get('explicito', 'true') == 'true'
            if 'frame' not in files:
                return self._json({'erro': 'Envie o frame para Preparar Flow.'}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            flow_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f97(id=flow_id, status='enviando', mensagem='Preparando…', resultados=None, prompt_texto=None, explicito=explicito, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f108, daemon=True, args=(flow_id, files['frame'], explicito, seed)).start()
            return self._json({'ok': True, 'flow_id': flow_id, 'explicito': explicito, 'seed': seed})
        if path == '/api/inpaint':
            return self._json({'erro': 'não encontrado'}, 404)
            fields, files = _f111(self._body(), self.headers.get('Content-Type', ''))
            estado = _f91()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Preparar Flow ainda está gerando. Espere terminar ou pare.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'Já existe um Inpaint gerando. Espere terminar.'}, 409)
            if (estado.get(_d('vsJxLxB')) or {}).get('status') in KREA2_ATIVOS:
                return self._json({'erro': 'Gerar Foto ainda está gerando. Espere terminar ou pare.'}, 409)
            if 'imagem' not in files:
                return self._json({'erro': 'Envie a foto com a máscara pintada.'}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
                mascara_pixels = int(float(fields.get('mascara_pixels') or 0))
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if mascara_pixels <= 0:
                return self._json({'erro': 'Pinte a área que deve mudar antes de gerar.'}, 400)
            if not _f81()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            inpaint_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f96(id=inpaint_id, status='enviando', mensagem='Preparando…', imagens=None, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f110, daemon=True, args=(inpaint_id, files['imagem'], (fields.get('prompt') or '').strip(), (fields.get('negativo') or '').strip(), seed)).start()
            return self._json({'ok': True, 'inpaint_id': inpaint_id, 'seed': seed})
        return self._json({'erro': 'não encontrado'}, 404)

def main():
    SAIDAS.mkdir(parents=True, exist_ok=True)
    print(f'@arisfodeles - Character switch. em http://127.0.0.1:{PORT}')
    print(f'ComfyUI esperado em {COMFY} (abra o ComfyUI antes de gerar)')
    print('Deixe esta janela aberta enquanto usa. Ctrl+C encerra.')
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
if __name__ == '__main__':
    main()
