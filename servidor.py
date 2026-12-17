import base64
import copy
import hashlib
import json
import mimetypes
import os
import random
import re
import shutil
import socket
import ssl
import struct
import subprocess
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
_Q = ['pu25(=a)b<sDl&Wmq^Bv4wgf_I6;=+wk>zHOT_Mmm9~+yOd1-oWZX>9mW};9$s0BgAeKi}Ha;fkX*3DRw;pv|at5J0?N{hb=9q`<', '&SIO(zV1eXZY-Ffm+LbGnhbMwD(Jf=3Fk)&!a{^D+2G~wc~D`aIU1eU!|0w4Ev3G0!0j4TCKOhRtf^r*8t`kjWJqsQ_w_~MFPNDK', '11CNy$<*csYm}>(%as75vXHtaXU&K{cpzdU7cK_9bxJ@w%;f=pjokOqYmuA!?+m($%0?#T1o$DuCpX%Yc1hcTbg+{tFNrqxq9Ya|', '!S8`b264OmrN|Z|h?Q6~N}lRTKkEn-WI>L3Hd;b9sfu{qL(@xUCW2<hbSLP(7MWTm*?L7c9K+9BEUK@AKJ)t9ll=YGs?0gXQ{DNE', '*oGrw<CD9^v0XGJ3kNwWkXNJ$8**%8SVL}te`sB}#AOGt^5`}V6Z<R3Zheu7mzs<(Xa(L1sD~NGr`{V%5z45~hoqCJQU}8BE5UoG', 'ecRe^A8)8x-{;RFl4<+R4mTpXw6pYvgk58lzN$=d`iN7l!Yma8Z7xi?d4P=Fy#Q66BuzHdju9E$y3y~o+>}3Wx~q${pH*ELkdl2M', 'i+>Tjg1D)C3A3cEGE0454PdhR?`g|;VWHJ643O!TdlGoS#y+vJAIl9KeP>97r3N7kxHZ;>z0k-*TM<Jhh&4rQ2BOAFw6^01bZcyp', 'f<5wkk-}W`VX+S%W#l%W1)<GOz}vbLCiQUUFygPtVYAdQN`>OD79iHo@r<UVQ}!2&NO%piP4^(HaYn~)G1lHi=;f>|MX^83|L7h<', 'yql?+#%yBC>RmtDW!_!xBRj|CQP7f3O`-JQy_0Ztgpk#>;`I(dnTdg+bD;!dNoW^I*EsRd?d%nJ5b;0qlGUFz-)`yDT3{fwckCrB', 'Q@ZN_`rWb_KDWm}s(1b2x~)#f-az}AcJ2r;Ajiuec64siGUCM!k$nV9(`Uk_>xuEXM<Qn{T_qy195x3GIu<-+ORNf3c7U^<enWh(', '<Q_3HXFzD%z(=NfsJ6c=CM>$$lQkV@OXgnc5Ao$3k=qI%0}r5pkAu0>H4S&XnLZD}n-tOGc1<a>Q6<=ls->iZ2}0mf2xNca1OBHv', 'SI%&4sa;|;NBJHuWU?>uo_8Acy61){EO+Cb*kzcl7~_mi3EcCBX^*;@j2LZz8oE3&300u~cUF+ExI>Cr$uZ0Ua1qHJ%R3|B(e;K}', '0cG3pCLV!qZ(d&}uc4{S<z^xRABidTowy}DuAtg*M#GfqELi^^dZkbpf+l8Tm$zx8Uy)aVpuN^l*XfAw7IlNuC5kbtM$MYu3yy-t', 'mG4v0W2$1TT%pS^X2AB1Bv7FklaxxGYcrLi4_UX58tk5?WlCn`vR{@_U=Hd+L8D@g&a|L-(t?IYg6LXJKAta#2mt!Y6cs`$P3yyI', '^go@N@0L&dX=^@E2;nGg{s&Fj-aguaI~4^dKn;I%YJY7fj)lg@LsDdN*6e-M{W0`N!<DB(G)&w&JumofPflcU>T+pjP7GuMVit$p', 'a8=VFYZzD({=Xo00;>LWw4K25gf~Dl)dvMxN_IyU27$SsUh_@i+r>aF<<^sJ(BuUm={$DepUyf~Gu0~@J{*CHVI^W&PC8EpB3Uu&', 'x>%C@ocB}!c(PV+']
_F = ['pu25$=c{o_u7eZwl*q0skn+&Gq8Z2%i-0A*8^eiv4#`bL8s0Op7_9ZH3J{C<dk>p>8vq;ZXD1^p%B@Q%F|dD>&1W=sa}(f54I3<q', 'iQbq>;&222hwIySzX%Unlz{>1kniC*rF#^TB|g(ri<1j8|D{#Cw0-dz`+pAJeX0fTq_Y`~Z=?Gs=iMW`VVcpFRDY^o-F2JkqfKz0', 'bzQC5jTIECJdYs!r<q-nA&avQ9vW8O?W*Jg=fpdAYF0=sk`<U>DZ%z5Tu|-ts$_k#K1Jqy2!yR9nlodD$J0N|qb3{6+)E=+R>&(2', '<N-<v+NKmUnxgCuK`0!Y8aABPx{%e!m1dMwWngt|bLEx8PHHX+(2y%36y|#Yb_Y>QMs@!yxatjOMSC2kx7ktur#fVu%0iAj2|-B*', '6MJWPpMO&-1Ryh7s<$()zI)=av`5S4<Eyo?o|14+=L(O+$YT4{7WpR4$|T|K2g6d2n_-X0l+63xSGTJl7;f0eAQFNNgwiBw@aI31', '6y{n&fpSZ^z5au+EtAtzgLcC%OtoC3?6zuQ=%&ukG-_-<0D=l*@B_MP01ZuBh9tb_zjs)_3q21^w*}rU<-j~7CR0GWs!vu+;yvc_', 'Q)_d7l6&Q0U6o?6J%6m|1oJ%pei6@mc;-wn#W-^pdKzW!>xLCtPA#PC>)}d&6A8fnNAa7ylqHVRPYFF(Mx<bhSS&Im*|)Iga&eUY', '2wHK~c`U5`>-6f}4F}iiZP)U15r|;U?#WuYK5c6UbMOH<GdNFs=u&<=x23=5G#v0*x+6k!%tD|jHx6uIgG8vjn@6NW<AXZj&R6ug', 'CC4_wd%J6)QA$vL+v<Cvc279S9F(}1*%GO{X(w7C8L$BaE!4y~CDS@RDJc#i56eA$DRfYYBoM1}_YSz_rO%HdYOH{{%A>AHgFhme', '17=EFG1B`Tvq~U6A8cKATl=<~`gA#k)9rx(9fR|NkiV#IoNc2ow>BUg7$2a56goj(NgfCTr`ePL@Xz-#*AN3Va*V+tIPh#otk3@H', 'ZT^<VLhQ5dd&w}8C}gL=B6_2E{Qe^2&?j;lzRT0MWuDJ-y_qg<m&oN;^0Sm4?{>V~vyfj8+HiPXAyT*x6r!`b0Ojz3C?6VuhLWD%', 'lBt+@hF8<p{%h7I-VD(w+yPD|!IA3PIR7{W?!A%JDpZ7f6Hk-!^+7G!5Y8^Vwof?<axI&UlV7dJBR=;`m4UhyG5|DMXu%^ZMQ<T!', '2bYvaF6+V@2yI)BRzV{?t#{1CaFU#UNg+>LF$%Z?gY2ln+G!_g*Jbaea7*$@&zT}Zw)*4g+|cDi=?YA9IvRU_;b=B;+e%Z1r7Z*V', 'sA`HK5c%m#8kHirFD3*%{8K!`&6_%&iG&}<h(L)qqC8Q5jA!KtX`w#Fv+b#1VYQ7d`nrtv%lm0jrxGQq_(z@&HmvwF!?o(7#7;PG', '_yRKz3GVX>Zms^x-tJ&w1Q+SpM>I#{X`60MBa3{m!m)L_-}7cM6!(D-1Iy<x6nx|}wI>jVC%s_cBmDD=OKfgCNaA+nws;O1RWS8s', 'o(Ewl2$zNh3q+V&i{xEv+7V~kXhcFr-DhYrj|#utyzheX2YkuXNSgbs(oH3$7y0G;z`;vB6p;md0~1{!G2N7O$-a3{QQ!r%U}#O9', '5vZ0P3yYW2?PyW)vJa}_md-svCyhZ~_%!E)67o;9uE%-ctx6}5hfJAn&Z@x*>4TUX865>7dK(G*zJl}eh&Jw+@&Dd)SqZ1iv8m!^', ';=5HIt^lEXX~~zGspW<`1ROiiP?!KHDs_XuoDGqdVd{`p6~>;Xh4oS1q~~TP749A8HHE{x?CgJb2$^jHDW#TUzx!vK)^b(cKd~aB', '2bXtT(H$GV&Ft7YNV9>z4MM36MZRm2&N}SB(o)N@(L?iYl2G*dv^e$M1nCJOEqTI3FzCQfL?aSLd<EoQUTS{K4G}j`=ESZ}+)>is', '#QEY2f`XIILXhrI(+6WD7Lml`VzR}NhsW$;jPBnVUCrd>RZ$ABOSR!!mS`h}BP!d3uh6n({LL<#zp|LBw$=vK5O~co)Ki`#38`dq', 'q{Yx`a&1?XOm5nZ-%0L^XFa)-qqU12fW>zsv6d{ktiJup@tu8F`JX8udauHY^3gaO^mJB!Wo=^X8z3BG#U)d|tc52cv6{fN#N{l8', '<5ujDQBhXlFNGEfox+^NiBCB<OHDppb?F%x;9uJCjT*0=c`rz)BMmp=ae<#&?7*~WWvt=nc8H}VO_`|F+?fMC#E8wKi3J=NvOo?K', 'gm`4wTqR+*Xs?CRFc%o)mqvbJ{K`Phws$r;62u9QD-K69<9kY5QBod+!V#heAp$ZNG9-eDeK7fzHCGnqc3z9mH6s{-Hb_CSyt>LM', 'd|lY`zrfK<KfvL}d==8jx9jF1HF!c8E9bJw&Cm~ajN|bz5|KZ?FVb;vg|^B7Zme<`o%c7oZ%_jJ{<tJNLg!rU+IMTsHnt8G0m-X+', '(G7(>Hn1x==_)%<71B2EdDszE$RW$m%qL*<PSRr@KZpRk7hj<pGdPF<MgU{2F6I-_g&Z~z?p(a=KJjIAHtarL%S!^mPGD&q9}AV2', 'mQUyN`nv~Vh@qBnZT|UdJP`HpIRRVzZ=P5=H6)a+n(oOML^bTzN38Jq)NSaasN=!6EY4Hezm3-@Cm?SAdi|5UqNhNIE^?}KN#P3Z', '1H7++g%y&6*#JCw5=`H2QHk^P`7^SKcIDSTAeRQrK94*rx1Mvs38)8<!S66GU+Rgj8>$q;&;%(t=1-%HoqE1SDNsRyLWTR&QpbV%', '&#_q63BAu_bTFun)j4a9L8OE!<B&}_y=e1mZK}ba3A)aQV?w&z*eXJufT=GV6L8hw4gX(C#r>O#<0@JIG{KZMB8XoMr3MPW(6)SK', 'f3qY8Ma31Jb*_IzZ;%Bc#;?2cH|G(G-4N%l#3lZ;Yeg`1>}D+6+&mJO+I_MOYICLrXvrz|m;`ZHV^{(?jMWcH2*@DIfX3}zsy`_J', 'a>y2DhXa|^;L~_Sd9U=jjnF|*P{;d6H=#g4x@JPGFxQ`R`V_h{3_Z0~64m^e=5H5>D9;tLEUmdCqYTnEn>%|pG7_9nKi|Z`xsk?Z', 'O{O!CT0074hLtZW#JV8gmwx_4Z0-5fK`XnJ!h74fVX^{0p18yL;li`VazC}A8-G3E+|J~}SFFgcZ+OG1PXeo>jIS2^Ob&L)x5Wr8', 'cF5LD;SmMh2H&F2#1XU&@`fu|I1iG#7BSBrU5ak@(c8zvTftIZbG^fWLUrX==3Eo%TeA`D!qEWjo$B^h+1;eeoks;IS4~t%W?+#{', 'W)R1tZ1CG80bcd;Pr%+tKNz-i^pY-FIc7@a?qginqXl;QZ3CGDAK@YBEt$CqEEqlbQvT(Vm|)tBNlxY&TXV#m$@VC!rLT!SOaN}2', '^e>F8t!XyAi8mu-Zq1Hsrk)pW+y$8({fj7Okt9^2o4$3!TOU$k>=?MJNs_rviCZZ0SP@s5S881${l`skp(Z_?Pb&l>&J@{KLB>(7', 'B7tJU;K>0-GEeM)A0U}fQux|~VUUE6bewH;25kQtr@N`;3QaViGS%gtG>`~dHN1FCepc+R)^cx2lyi-zS{o^yVb+B(W{>*%w^X+y', '_f?TcO^wX;mpD(W0m9SeV`lbjye&Taud1TF6`Ox8>CT&|LH00jtQ>E(bil@FY#kGG-tDvEEhcF;3PylPpCwB}d7Hkyr%%rbOs1d2', 'Ci|#1dpZzc>Bj^6;0Cab?s3g`+2CQ{0h}O=E%%Qc8L$!3I_EcyL$mhwCyJ=1nrhAnb`yG`#$?g_sj}BsqH}p6eHy^wtVI&4V)S=$', '%HV_6*VS;nyUI88PCY3O;SaLY@*tU+KhP4x)!Py|HVb(R<F~M%pz^5R<VpCbGD)}eO@Ty|PMRlJY}WbXSO']
_I = ['pu0tRRjYA2tb=cpR?pKTm*85p0T1`tk}&bx#wjm>RF}Q~s*|-#vfQOxg^f)r69khaB5Q9g4hj(EJsap~F;eE8Wkv6ETWdz}VrJX=', 'HF}WT3zjfj^mJgtCYHBly*hEESYuJh8jUk*nUH2J9i@La?6=xuB`g5GdP8lfRsacKw#OyyGhp{4eW3a5x*eA4Qps4tuHHbQwldA9', '!&*k-4X@O()K9==G}TjZDSE@3$-e=l`6j}@`rxs3M2H6M9!;kRC5+yWTZ6I5-SCTMw76AABmVt(jR|(Z%j(|Owb?rZC%6>Fxq=fT', 'DpUIHTJ#7pKrtZgmrRNB$NrCRWomW3L{+A&#3?9!mkQr~R>sT5qgr^bp%{Zy*qzf4kfbt3U#8hJS3XmDw7<sx;^N*44KYU;Mrn{s', '#g)@jviZ+Q*kh`U=pSnLPxy1=3t}>$omM^y8c`LFBRl0Gbx{rOn&al-hR~tVyIX~Y@^mKL+|Dh6)44P(N@87~T|8w$Dbpbe95#v|', ')AP1RITZVy1LQ%#tb_sj<St{};c@)Ve51E5#;z%yYp3qwmiWJx264p3Qv%x}VC4&a^RCGIi_{!&1`(2}J6^9|_C=VPfJbO`S6Hzn', 'lLA1wk2Di3Z&*R4w>PkGo4Y-Ctx8qSS*lgCx-(OC{i8<S@3PrLCjE4w(^bt-cu%zRQFL)}e4?#OkZ4UOAmLSX$^XtrRiT!q?y{=<', 'G*OOcSl_k`A%*&XMntpP6M`#p&e#WO<$Vs7{}#9*?JVXPDi-W(J&1Fm0X%9Hl)8+qCXC#TFMnF|^r#|!id61gso4i-Eu*fdYu1E{', '-N5R`xO{W)0ax1RA#;`o0YmW&R@pxbQDtF`##D=xf^nEz09=D%T|oc*NJbmX6?u9|rsHkdcd<aB#$EU|_03#$OYGH}aHJeLXPqO!', 'xS|~F5wd^<1gf`d3fXRPKgeUl7XxA5DX-hxES<*kO$*}-$8?i=!+uNYzvEB$lYdba?xeyiX>*|gSX~B=I)7z2lICFx-fr)dgHu-w', 'ZFRQ=u>TKA!(nF%G%;`tWpUF8_LyuBf%Z=+gwi9bve6i?7@^A};jRM#uCQ?~3#GnS!=)84C(0jN{HmLk1`Sztc<h&f;hs8y{eE&>', 'I5M>G@=!iiDZc>lyHuBa$k?-o!CfKYM(aby85Gyr3W4?-S`B!)xN=KSnW(%WeTv%RxP0XK>+4RWod^kaZXwQYhwT^G|4h?K${;ll', 'qKG^-g*FHsbO`0;#M{n4X2GSwKeoAx9+9k)t@1uP8?gU=*)<PqO(&FJ!NNC>ABuh|XxO{b$LBZZosqBt$3IV0;hvGRw2$X&#}T9-', 'CJ0TQ0uoF%hc|%)`*7GBaS!O0%y2mLi|O)^o7?GEL!b8st^CH>T)lGQcGicjn4ZUDyGCVNfRz6vGkTHTg3xvKXf9wG^*aDH#gjA0', 'me8$KFn2H&6W55br~DF<(jv%VyCjHjfK&oijw0lB(J7Ics3BTA!PQwx{mN9&3sBd?wGd)C=R@n0`o^0%!_%a}!bBmc+{r?_^=5+P', 'sUT7?jB)c3IN0_)(plhHHtwZo-2;vEq;OW^A+Z~-)|E@ep-4DEi7A-88MtYU(CK&e5cU?qyC3pI1EI#ha4svKO=3vP70#rZCugrl', 'vt+HuZo~d(XrAQ=mS94ZV|jF$ZjPrGz`cURXBYsKFyMQ)yl&F{^U1Y4&*m{vN<I*BGxfD5CPYAd*dEd>nk&m7UwT+10x6hcgU}25', 'oV1nv*A6N8p%Bi_8W~7V9Y0C%PPzn{&6xZMrH8P8=SSWl%9$xk_V%p)TBz0-1RS>};9hca%o;c2QxV``*gY<=5l+g*zfL};?%$~N', 'IjOwznkSn_esT|f8KA7BQBjgyHrqf~z~Sa5']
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
FPS = 16
SEG_FRAMES = 81
ADVANCE = 76
OVERLAP = SEG_FRAMES - ADVANCE
MIN_POR_SEGMENTO = 22
RESOLUCOES = {'baixa': (0.25, 12), 'media': (0.5, 22), 'alta': (0.75, 34)}
MARGENS = {'apertada': -20, 'normal': 0, 'folgada': 20}
QWEN_MODELOS = {_d('jY+**#<$95*$;o<KRf'): ('unet_name', _d('sZhN^r?JLk+ZYv<L`%(9v~BGM*J9W(&X)')), _d('n`@DO#<$95*$)'): ('clip_name', _d('sZhN^xvs}ugdb<nUK`jc^Hab)?kUkE)Ps%')), _d('j%J-><+;yi&H'): ('vae_name', _d('sZhN^)v?B7+Zbn+L`%PM;aB-P{C$ae$dH?E?xTCfw^ge'))}
QWEN_NOS = [_d('jY+**#<$95*$;o<KRf'), _d('iBP>k!?ns~*-r`N3mJ%F'), _d('j6$GW&$h^I*cfTh4-~0t;Z?(Hs{')]
PROMPT_FOTO_PESSOA = _d('ibAME>$}b($Q50O9Tkmc?h?;8x^UJy+Lo9)q~>DZtWWq`;=PM?(-2w7N)wJJyj#mS{V9!UmC?3t|F$*4utNAs^0~-%oDNya4_c6D^H+*_{65|~(w~|qx}|j6y;Zpn>$c2p*-;q81{IWV>0H5ex-Q-{(3X#6@2GK__)D=!;;h1K+g(}74qA|J??%aa?kUG3&V!gM^`JG1u}Zl}@9C8+oGDPkN)&}~phd|v`y!t@&Vq?6@~30d_*1Y-s=mr$*-;qJ3lownpj6a6`6tsd$kCi-{^obtyk7WU__y0_&IwV-1PQ=s<`U8||7^%O){v7c^Qbk7u}Zl}@9LEz-4k4gRuhe8=U0_yv~2A%)}D)Qx~F^3_*1=C{`kajoC;af4+xEB@>zyI=p)j1&zYDj^Q&~xy$SeX<@n!Y$O%`-8CJk)?-I^D`#Q#V*`0`Z^6E9%xl^rO>$Hn;*A!NZN(zW*^j*|E`ykdN&zPPo>8o_atXHr=<h_e>)Dld{Mp~_A^ij@v?j+iG-ie%O?&fCQu}Sz_@1Wmz&KMMj4G4j5?h?m0{%p)Y+JlW{|Fve8w?X(5<F(3V*-Qq93mKAV^Ff9!@+qGn)1HxTx}<v2p$D-+>9pQv)e~Qb9ukEo=2OKywrt5h$e5pJ|K@wwtWv5@=J?xf&KOIJN(q5#<r392`##Gj)1H%Vy0(4UtVsAl<+0djkX=^DN*IM^^+w-${3X*P-h<IA^r<!1u~oWV|Et4i*j-oEN(zi-^G44)x<AxD)!+A7|Eqeyy$88L^Z4Im$O%`-8Cr&Q?_Y*3@+qG<$(WjA^rv~2uSm5{<oL*K(G66>9v_T;tP;gF|1HsX&YzHK=&f+l_*An-<oMic$Q2mL1zMD5^hU`x>0qBZ)X|h>@#;0$w+FgF?xBlg&IuUC1Ou0E<v_!E^&+1?-h<s~^`dN;')
PROMPT_FOTO_PESSOA_SEM_CORPO = _d('ibAME>$}b($Q50O9Tkmc?h?;8x^UJy+Lo9)q~>DZtWWq`;=PM?(-2w7N)wJJyj#mS{V9!UmC?3t|F$*4utNAs^0~-%oDNya4_c6D^H+*_{65|~(w~|qx}|j6y;Zpn>$c2p*-;q81{IWV>0H5ex-Q-{(3X#6@2GK__)D=!;;h1K+g(}74qA|J??%aa?kUG3&V!gM^`JG1u}Zl}@9C8+oGDPkN)&}~phd|v`y!t@&Vq?6@~30d_*1Y-s=mr$*-;qJ3lownpj6a6`6tsd$kCi-{^obtyk7WU__y0_&IwV-1PQ=s<`U8||7^%O){v7c^Qbk7u}Zl}@9LE-oG)F<1q_8J;auN&?kUG3o1Tv=?WbYWs!F+C;rPvP(-0Wb0w2I`?Nh-#v~2M>n}wWz?x}jk^ar*;s<6&u$^;n21`m^OtP;pL?m5ji*U^q(^QbwNs86?B<*LqO&=gD40~x?{?Nih(>Lk!P-qDR?^|E@J_-eUZ>9C7-)EF4T5*veaph3+r^lZyA!-a@>|LQf-sz$Lvs=38xoDNXN7z&PJ^Ff9-{A`0h){vTRtN1n7yH&Sb`S{;z*<DZ11r~)T;$6ZZx+T#x*Mym3^r1DvutNAr>$}b_oC{IZ0~m~Apj^i-?>^o;n}L#f|Ft=mt46g-s;kCh&Iw4*1r&uR@LI_&^=#2N(t?;Lx~O`Vx<a{H{-KLx)e%g>7*@b(?-Iu_=q}A7$eEaLx~XTDs7twA{;|j+&lXY1L~ycV?Oo73x-HQzn}wWz?x}jk_(7^b=lI`h*<DxF109KJ;a-L=^&#Flo05`d>Z)+Uy-T43s=LQ$-4htn1Q&sI>sP{g=_l4Xn}(Es^5%Ql_*1!C{<p+&kX=^DN)wK3tP;pJx-QT&!qJ?0?&fsZp-`|&_`Qp5(p^x(7+Qj8<V%P')
PROMPT_FOTO_FUNDO = _d('lR~{;s;t9joC;UU3lzX^?h=|X_bu2miqG9{;-_}Pv|jjI;=PM;-4I=!N(q5#<r2U+`6-ik(~y*Tw&r))yk7JV`nT9;kX>8L1rCUA?p203^eCS($&ip@^r1VJibAME>$}b((-TzQN)Cu(pisv;@hi<Z&Yzhp?XO|p_(u3l<)YFe-WXif1r?1a_gm62x<Ak{&(V-%=%{?yzXz{I<h;anoDosL0uIh6%~R4k@@&gL-qDd_{jOo(wm|d``LN1n(+W$63lxMW^Iyj+?mX8x)s)?P@~L6j_&};o<F<=!(p^x(7+REQphnI-x+2;jo0FVq@u6qgtx3ECs;I+l$P!Az3l@oV^jpPu')
PROMPT_FOTO_FUNDO_COM_IMAGEM = _d('lR~{;s;t9joC;UU3lzX^?h=|X_bu2miqG9{;-_}Pv|jjI;=PM;-4I=!N(q5#<r2U+`6-ik(~y*Tw&r))yk7JV`nT9;kX>8L1rCUA?p203^eCS($&ip@^r1VJibAME>$}b((-TzQN)Cu(pisv;@hi<Z&Yzhp?XO|p_*1Y-s;ka+$P`w<N(qQ)_gscB^lXDZ){vTRsQ5dUl}4;g;`rZc*<Do54HA@Y?p2C;=_KAW)P{~Hx}|#Bw^geT>$cA#&k$MF9twzP?pKB>@*~SQo0gAi^Qbl1wg<3E`1s##oC#3EN)&}~pisv;@hi<Z&Yzhly0(4UtVpU#>$Jjg$P`<N')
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
_lock = threading.Lock()

def _f3(duration_secs, selected=None, resolucao='media'):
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

def _f4(plan, selected=None):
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

def _f5(workflow, selected):
    blocks, _shared = _f30(workflow)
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

def _f6(job, now=None):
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

def _f7(check, now=None):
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

def _f8(check):
    if not check:
        return check
    check = dict(check)
    check['progresso'] = _f7(check)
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

def _f9(foto, now=None):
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
        etapa = 'trocando o fundo da foto' if foto.get('fundo') else 'trocando a pessoa na foto'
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

def _f10(foto):
    if not foto:
        return foto
    foto = dict(foto)
    foto['progresso'] = _f9(foto)
    return foto

def _f11(explicito=True):
    return 240 if explicito else 150

def _f12(flow, now=None):
    now = time.time() if now is None else now
    status = flow.get('status')
    iniciado = flow.get('iniciado_em')
    terminado = flow.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = _f11(flow.get('explicito', True))
    ws = flow.get('progresso_ws') or {}
    fonte = ws.get('fonte') or 'estimativa'
    if status == 'pronto':
        percent, etapa = (100.0, 'Foto Flow pronta')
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

def _f13(flow):
    if not flow:
        return flow
    flow = dict(flow)
    flow['progresso'] = _f12(flow)
    return flow

def _f14():
    return 180

def _f15(inpaint, now=None):
    now = time.time() if now is None else now
    status = inpaint.get('status')
    iniciado = inpaint.get('iniciado_em')
    terminado = inpaint.get('terminado_em')
    if status not in ('pronto', 'erro', 'cancelado') or (iniciado is not None and terminado is not None and (terminado < iniciado)):
        terminado = None
    elapsed = max(0.0, (terminado or now) - iniciado) if iniciado else 0.0
    estimativa_s = _f14()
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

def _f16(inpaint):
    if not inpaint:
        return inpaint
    inpaint = dict(inpaint)
    inpaint['progresso'] = _f15(inpaint)
    return inpaint

def _f17(job):
    if not job:
        return job
    job = dict(job)
    job['progresso'] = _f6(job)
    return job

def _f18(client_id):
    u = urllib.parse.urlparse(COMFY)
    scheme = 'wss' if u.scheme == 'https' else 'ws'
    host = u.hostname or '127.0.0.1'
    port = u.port or (443 if scheme == 'wss' else 80)
    return (scheme, host, port, f'/ws?clientId={urllib.parse.quote(client_id)}')

def _f19(sock, host, port, path):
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

def _f20(f, n, resto):
    data = resto[:n]
    resto = resto[n:]
    while len(data) < n:
        chunk = f.read(n - len(data))
        if not chunk:
            raise ConnectionError('websocket fechado')
        data += chunk
    return (data, resto)

def _f21(f, resto=b''):
    head, resto = _f20(f, 2, resto)
    fin = bool(head[0] & 128)
    opcode = head[0] & 15
    masked = bool(head[1] & 128)
    length = head[1] & 127
    if length == 126:
        raw, resto = _f20(f, 2, resto)
        length = struct.unpack('>H', raw)[0]
    elif length == 127:
        raw, resto = _f20(f, 8, resto)
        length = struct.unpack('>Q', raw)[0]
    mask = b''
    if masked:
        mask, resto = _f20(f, 4, resto)
    payload, resto = _f20(f, length, resto) if length else (b'', resto)
    if masked:
        payload = bytes((b ^ mask[i % 4] for i, b in enumerate(payload)))
    return (fin, opcode, payload, resto)

def _f22(sock, opcode, payload=b''):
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
            scheme, host, port, path = _f18(self.client_id)
            sock = socket.create_connection((host, port), timeout=5)
            if scheme == 'wss':
                sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            self._sock = sock
            resto = _f19(sock, host, port, path)
            self.connected.set()
            sock.settimeout(None)
            f = _SocketReader(sock)
            fragmentos = b''
            while not self._stop.is_set():
                fin, opcode, payload, resto = _f21(f, resto)
                if opcode == 8:
                    break
                if opcode == 9:
                    _f22(sock, 10, payload)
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

def _f23():
    return _blob_template()

def _f24(node):
    return str((node.get('_meta') or {}).get('title') or '')

def _f25(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], (str, int))

def _f26(tpl):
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
    positivos = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('n`@DO-o4Xy`4d~n4j%') and ('positive' in _f24(n).lower())]
    if not positivos:
        avisos.append("Não achei o CLIPTextEncode com título contendo 'Positive'; o campo de prompt da interface não terá efeito.")
    replace = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('h*hyd<E+AT**{mv1|NZG') and ('replace' in _f24(n).lower())]
    if not replace:
        avisos.append('Não achei o PrimitiveBoolean com título REPLACE; o botão Replacement/Animation não terá efeito.')
    if not contagem.get(_d('k4Cn9$(iC#=n`(u4j+#')):
        avisos.append(_d('mgIXts=3H&*%TPbsmZ`l;av3^+XeFj)Tfkh|EVsPyGXW4<EqLc&lnhF!&;4E^Iyq%^=!yE$(oyI^|3YOn`V(?r|N|'))
    segs = _f27(tpl)
    combines_total = contagem.get(_d('j&F-_+_BGR(>_<q2osKC'), 0)
    segmento_unico = combines_total == 1
    if combines_total > 1 and (not segs):
        avisos.append(_d('mgIXts=3H&*%TPW1s8&D?pM`$`6JSI)t-=Ux|LS<k!$J#*`4fchh0m;2U>}A^Ie8Gx+T#g-h-QJ`J*-18-%wH>9@sk*&0p4N*R)F;XsBq>1@n9)P;^K{-ZU;y+E}}<gCOZ-3Uy`2OE@b<5SB#^f=mi'))
    return {'ok': not erros, 'erros': erros, 'avisos': avisos, 'contagem': contagem, 'segmentos': len(segs) or (1 if segmento_unico else 0), 'slots_dinamicos': bool(segs) or segmento_unico}

def _f27(tpl):
    achados = []
    for nid, node in tpl.items():
        if not isinstance(node, dict) or node.get('class_type') != _d('j&F-_+_BGR(>_<q2osKC'):
            continue
        texto = _f24(node) + ' ' + str((node.get('inputs') or {}).get('filename_prefix', ''))
        m = re.search('SEG(?:MENTO)?\\s*-?\\s*(\\d+)', texto, re.I)
        if m:
            achados.append((int(m.group(1)), str(nid)))
    return [nid for _, nid in sorted(achados)]

def _f28(tpl, start_id, stop_at_previous=False):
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
            if _f25(v):
                stack.append(str(v[0]))
    return seen

def _f29(tpl, start_id):
    filhos = {}
    for nid, node in tpl.items():
        for v in (node.get('inputs') or {}).values():
            if _f25(v):
                filhos.setdefault(str(v[0]), set()).add(str(nid))
    seen, stack = (set(), [str(start_id)])
    while stack:
        nid = stack.pop()
        if nid in seen:
            continue
        seen.add(nid)
        stack.extend(filhos.get(nid, ()))
    return seen

def _f30(tpl):
    combines = _f27(tpl)
    if not combines:
        todos = [str(nid) for nid, n in tpl.items() if isinstance(n, dict) and n.get('class_type') == _d('j&F-_+_BGR(>_<q2osKC')]
        combines = todos if len(todos) == 1 else []
    if len(combines) == 1:
        closure = _f28(tpl, combines[0], stop_at_previous=True)
        loads = [nid for nid in closure if tpl[nid].get('class_type') == _d('j&F-_#<$95>J(hU1p')]
        if len(loads) == 1:
            por_segmento = _f29(tpl, loads[0]) & closure | {loads[0]}
            return ([{'combine': combines[0], 'nodes': por_segmento}], closure - por_segmento)
    closures = [_f28(tpl, cid, stop_at_previous=True) for cid in combines]
    contagem = {}
    for closure in closures:
        for nid in closure:
            contagem[nid] = contagem.get(nid, 0) + 1
    shared = {nid for nid, c in contagem.items() if c > 1}
    blocks = [{'combine': cid, 'nodes': closure - shared} for cid, closure in zip(combines, closures)]
    return (blocks, shared)

def _f31(title, seg_n, skip=None):

    def troca(m):
        return f'{m.group(1)}{seg_n}'
    title = re.sub('(SEG(?:MENTO)?\\s*-?\\s*)\\d+', troca, title, flags=re.I)
    if skip is not None:
        title = re.sub('(skip\\s*)\\d+', f'\\g<1>{skip}', title, flags=re.I)
    return title

def _f32(tpl, block):
    for nid in block['nodes']:
        if tpl[nid].get('class_type') == _d('j%J-}@4Lii*#'):
            return nid
    images = (tpl[block['combine']].get('inputs') or {}).get('images')
    return str(images[0]) if _f25(images) else None

def _f33(tpl, source_block, prev_vae_id, seg_n, seg_plan):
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
            if _f25(v) and str(v[0]) in id_map:
                node['inputs'][name] = [id_map[str(v[0])], v[1]]
        if _f24(node):
            node.setdefault('_meta', {})['title'] = _f31(_f24(node), seg_n, seg_plan['skip'])
        tpl[novo_id] = node
    if prev_vae_id is not None:
        for novo_id in id_map.values():
            if tpl[novo_id].get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#'):
                tpl[novo_id].setdefault('inputs', {})['previous_frames'] = [prev_vae_id, 0]
    return {'combine': id_map[source_block['combine']], 'nodes': set(id_map.values())}

def _f34(tpl, prefixo):
    n = 1
    while f'{prefixo}{n}' in tpl:
        n += 1
    return f'{prefixo}{n}'

def _f35(tpl, mask_link, prefixo):
    tomask = _f34(tpl, prefixo + 'tomask')
    tpl[tomask] = {'class_type': _d('kxIEp?~KGx-40U'), 'inputs': {'image': list(mask_link), 'channel': 'red'}, '_meta': {'title': 'Margem: mascara colorida -> binaria'}}
    inv = _f34(tpl, prefixo + 'inv')
    tpl[inv] = {'class_type': _d('kx8yf_^jq*&lU'), 'inputs': {'mask': [tomask, 0]}, '_meta': {'title': 'Margem: pessoa = 1'}}
    return [inv, 0]

def _f36(tpl, mask_link, expand, prefixo):
    binaria = _f35(tpl, mask_link, prefixo)
    if not expand:
        return (list(mask_link), binaria)
    grow = _f34(tpl, prefixo + 'grow')
    tpl[grow] = {'class_type': _d('pH;V5$GO;P'), 'inputs': {'mask': binaria, 'expand': int(expand), 'tapered_corners': True}, '_meta': {'title': f'Margem da mascara ({expand:+d}px)'}}
    size = _f34(tpl, prefixo + 'size')
    tpl[size] = {'class_type': _d('pF*r==ef*h?-WA9'), 'inputs': {'image': list(mask_link)}, '_meta': {'title': 'Margem: tamanho da mascara'}}
    branco = _f34(tpl, prefixo + 'branco')
    tpl[branco] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 16777215}, '_meta': {'title': 'Margem: fundo branco'}}
    azul = _f34(tpl, prefixo + 'azul')
    tpl[azul] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 255}, '_meta': {'title': 'Margem: pessoa azul'}}
    comp = _f34(tpl, prefixo + 'comp')
    tpl[comp] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': [branco, 0], 'source': [azul, 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': [grow, 0]}, '_meta': {'title': 'Mascara colorida com margem'}}
    return ([comp, 0], [grow, 0])

def _f37(tpl, *, video_name, ref_name, replace, margem='normal'):
    expand = MARGENS.get(margem, 0)
    tpl = copy.deepcopy(tpl)
    coloridas = [nid for nid, n in tpl.items() if n.get('class_type') == _d('i)5K*#_H&8&=N|*4mW{x>i')]
    if not coloridas:
        raise ValueError(_d('j6$_v=DFWzoDN;eN-3j8$$pd?^&rqC-j%Rw>8&r8wnn!P?zxL{-49uZ2^EfE<v`CXx-FkN+Jc^H=%+g'))
    colorida = coloridas[0]
    keep = _f28(tpl, colorida)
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
        elif cls == _d('h*hyd<E+AT**{mv1|NZG') and 'replace' in _f24(node).lower():
            inputs['value'] = bool(replace)
    if load_video is None:
        raise ValueError('Template sem VHS_LoadVideo.')
    load_id = next((nid for nid, n in tpl.items() if n is load_video))
    mascara_final, binaria = _f36(tpl, [colorida, 0], expand, 'check_')
    size = _f34(tpl, 'check_size')
    tpl[size] = {'class_type': _d('pF*r==ef*h?-WA9'), 'inputs': {'image': [colorida, 0]}, '_meta': {'title': 'Check mask: tamanho'}}
    ciano = _f34(tpl, 'check_ciano')
    tpl[ciano] = {'class_type': _d('ol2-%^O445+ZX'), 'inputs': {'width': [size, 0], 'height': [size, 1], 'batch_size': [size, 2], 'color': 51455}, '_meta': {'title': 'Check mask: ciano'}}
    overlay = _f34(tpl, 'check_overlay')
    tpl[overlay] = {'class_type': _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), 'inputs': {'destination': [load_id, 0], 'source': [ciano, 0], 'x': 0, 'y': 0, 'resize_source': False, 'mask': binaria}, '_meta': {'title': 'Check mask: area regenerada'}}
    blend = _f34(tpl, 'check_blend')
    tpl[blend] = {'class_type': _d('kxIEp@0!PF(is'), 'inputs': {'image1': [load_id, 0], 'image2': [overlay, 0], 'blend_factor': 0.45, 'blend_mode': 'normal'}, '_meta': {'title': 'Check mask: ciano translucido'}}
    stitch = _f34(tpl, 'check_stitch')
    tpl[stitch] = {'class_type': _d('kxIEp?~C7S$R1D'), 'inputs': {'image1': [blend, 0], 'image2': mascara_final, 'direction': 'right', 'match_image_size': True, 'spacing_width': 0, 'spacing_color': 'white'}, '_meta': {'title': 'Check mask: original | mascara'}}
    combine = _f34(tpl, 'check_combine')
    tpl[combine] = {'class_type': _d('j&F-_+_BGR(>_<q2osKC'), 'inputs': {'frame_rate': FPS, 'loop_count': 0, 'filename_prefix': 'arisfodeles-check/mascara', 'format': 'video/h264-mp4', 'pix_fmt': 'yuv420p', 'crf': 19, 'save_metadata': False, 'trim_to_audio': False, 'pingpong': False, 'save_output': True, 'images': [stitch, 0]}, '_meta': {'title': 'Check mask: salvar preview'}}
    keep = _f28(tpl, combine)
    return {nid: n for nid, n in tpl.items() if nid in keep}

def _f38(tpl, *, video_name, ref_name, prompt, seed, replace, plan, selected=None, resolucao='media', margem='normal'):
    if selected is None:
        selected = plan.get('selected_segments') or list(range(1, len(plan['segments']) + 1))
    selected = sorted(set((int(n) for n in selected)))
    tpl = copy.deepcopy(tpl)
    needed = len(plan['segments'])
    blocks, _shared = _f30(tpl)
    if blocks and needed < len(blocks):
        keep = set()
        for block in blocks[:needed]:
            keep |= _f28(tpl, block['combine'])
        tpl = {nid: n for nid, n in tpl.items() if nid in keep}
        blocks = blocks[:needed]
    elif blocks and needed > len(blocks):
        source = blocks[1] if len(blocks) > 1 else blocks[0]
        while len(blocks) < needed:
            seg_n = len(blocks) + 1
            prev_vae = _f32(tpl, blocks[-1])
            blocks.append(_f33(tpl, source, prev_vae, seg_n, plan['segments'][seg_n - 1]))
    for idx, block in enumerate(blocks[:needed]):
        seg = plan['segments'][idx]
        for nid in block['nodes']:
            node = tpl[nid]
            cls = node.get('class_type')
            inputs = node.setdefault('inputs', {})
            if _f24(node) and (not re.search('SEG(?:MENTO)?\\s*-?\\s*\\d+', _f24(node), re.I)):
                node.setdefault('_meta', {})['title'] = f'{_f24(node)} — SEG{idx + 1}'
            if cls == _d('j&F-_#<$95>J(hU1p'):
                inputs['skip_first_frames'] = seg['skip']
                inputs['frame_load_cap'] = seg['cap']
            elif cls == _d('k4Cn9$(iC#=n`(u4j+#'):
                inputs['length'] = seg['cap']
            elif cls == _d('j&F-_+_BGR(>_<q2osKC'):
                inputs['filename_prefix'] = f'arisfodeles/SEG{idx + 1}'
                inputs['frame_rate'] = FPS
                inputs.pop('audio', None)
                vae = _f32(tpl, block)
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
            keep |= _f28(tpl, blocks[n - 1]['combine'])
        tpl = {nid: node for nid, node in tpl.items() if nid in keep}
    expand = MARGENS.get(margem, 0)
    if expand and blocks:
        for n in selected:
            for nid in blocks[n - 1]['nodes']:
                node = tpl.get(nid)
                if node and node.get('class_type') == _d('k4Cn9$(iC#=n`(u4j+#'):
                    link = node.get('inputs', {}).get('pose_video_mask')
                    if _f25(link):
                        novo, _bin = _f36(tpl, link, expand, f'margem{n}_')
                        node['inputs']['pose_video_mask'] = novo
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
        elif cls == _d('n`@DO-o4Xy`4d~n4j%') and 'positive' in _f24(node).lower():
            if prompt:
                inputs['text'] = prompt
        elif cls == _d('h*hyd<E+AT**{mv1|NZG') and 'replace' in _f24(node).lower():
            inputs['value'] = bool(replace)
        elif cls == 'ResizeImageMaskNode' and inputs.get('resize_type') == 'scale total pixels':
            inputs['resize_type.megapixels'] = RESOLUCOES.get(resolucao, RESOLUCOES['media'])[0]
    return tpl

def _f39():
    return _blob_qwen()

def _f40(fundo, tem_corpo, tem_novo_fundo=False):
    if fundo:
        return PROMPT_FOTO_FUNDO_COM_IMAGEM if tem_novo_fundo else PROMPT_FOTO_FUNDO
    return PROMPT_FOTO_PESSOA if tem_corpo else PROMPT_FOTO_PESSOA_SEM_CORPO

def _f41(prompt, fundo, tem_corpo, tem_novo_fundo=False):
    texto = (prompt or '').strip() or _f40(fundo, tem_corpo, tem_novo_fundo)
    if not fundo and (not tem_corpo) and ('<image3>' in texto):
        texto = texto.replace(', using the body proportions from <image3>', '')
        texto = texto.replace(' and <image3>', '')
        texto = texto.replace('<image3>', '<image2>')
    return texto

def _f42(tpl, *, cena_name, identidade_name=None, corpo_name=None, fundo=False, novo_fundo_name=None, prompt='', seed=42, resolucao=FOTO_RESOLUCAO_PADRAO, steps=FOTO_STEPS_PADRAO, **_legado):
    tpl = copy.deepcopy(tpl)
    por_titulo = {}
    for nid, node in tpl.items():
        titulo = _f24(node)
        if titulo.startswith('1 -'):
            por_titulo['cena'] = nid
        elif titulo.startswith('2 -'):
            por_titulo['identidade'] = nid
        elif titulo.startswith('3 -'):
            por_titulo['corpo'] = nid
        elif titulo.startswith('4 -'):
            por_titulo['novo_fundo'] = nid
        elif 'PROMPT PESSOA' in titulo:
            por_titulo['encode_pessoa'] = nid
        elif 'PROMPT FUNDO' in titulo:
            por_titulo['encode_fundo'] = nid
    faltando = [k for k in ('cena', 'identidade', 'corpo', 'novo_fundo', 'encode_pessoa', 'encode_fundo') if k not in por_titulo]
    if faltando:
        raise ValueError(_d('k4UOS?6kynoGeem1X_t{<6X-s_9@Fafzgv{_2zWdutKp9') + ', '.join(faltando) + '.')
    tpl[por_titulo['cena']]['inputs']['image'] = cena_name
    for chave in ('encode_pessoa', 'encode_fundo'):
        tpl[por_titulo[chave]]['inputs']['resolution'] = _f0(resolucao)
    encode_id = por_titulo['encode_fundo' if fundo else 'encode_pessoa']
    encode = tpl[encode_id]
    encode['inputs']['prompt'] = _f41(prompt, fundo, bool(corpo_name), bool(novo_fundo_name))
    if fundo:
        encode['inputs'].pop('images.image_3', None)
        if novo_fundo_name:
            tpl[por_titulo['novo_fundo']]['inputs']['image'] = novo_fundo_name
            encode['inputs']['images.image_2'] = [por_titulo['novo_fundo'], 0]
        else:
            encode['inputs'].pop('images.image_2', None)
    else:
        if not identidade_name:
            raise ValueError('Envie a foto de identidade da modelo.')
        tpl[por_titulo['identidade']]['inputs']['image'] = identidade_name
        if corpo_name:
            tpl[por_titulo['corpo']]['inputs']['image'] = corpo_name
        else:
            encode['inputs'].pop('images.image_3', None)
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
    keep = _f28(tpl, saves[0])
    return {nid: n for nid, n in tpl.items() if nid in keep}

def _f43(object_info, **_legado):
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
FLOW_NOS_BASE = [_d('lt{Tt!?ns~*#'), _d('jZ3Uu>$K8#)gDXZ4-SQ7^j*{m=p)HK-;|F'), _d('i$cFb&b{Af-w9XMDHV-n>0HA-#X5}'), _d('o<g}>;=S2V-40U'), _d('l}4*X-nZg!-5Om'), _d('i$<<W!?ns~*#'), _d('oN$O;@2J^r-xy2O1qc'), _d('l4OTy&5i9{-5E{'), _d('h*iB=<GtKN(gX'), _d('kxIEp@0!PF(is'), _d('h*hyd<E+AT*)B}g0~Ci!^<L62_9f9W'), _d('i&Lsb<iF@`(jHmU4-|oO<p')]
FLOW_NOS_EXPLICITO = [_d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), _d('n`@DO-o4Xy`4d~n4j%'), _d('j%J-|<h#UX**jO&BNUKk>0Ht'), _d('n?|-l^8'), _d('n@F}>__xPQ*$H&W3m%1a'), _d('n@F}>__xPQ*$H{q8Wx#G<V43e`6=4'), _d('lXSU4`n1k)'), _d('j%J-}@4Lii*#'), _d('h*hyd<E+AT**{mv1|NZG'), _d('n@F`u^NZYT$R1GX1s;U')]
FLOW_MODELOS = {_d('jZ3Uu>$K8#)gDXZ4-SQ7^j*{m=p)HK-;|F'): ('model_name', _d('t3tm*rKrwu&k|Pn6BUeT_6o~%=_%NG%Y^')), _d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'): ('ckpt_name', _d('vQocD@2bUP$q8WVH3)%V?o-q@@nXz2-IR%L^tF1#s{')), _d('n@F}>__xPQ*$H&W3m%1a'): ('control_net_name', _d('yGXWM__xPw*$EZI3lxritwF*e_F>09)q<3Hw6%25y;HqG`M23|'))}
FLOW_DETECTORES = {'bbox_detector': _d('p-8kq@`uMP(-T(T'), 'pose_estimator': _d('yioN+=7-*4(;ip&SwhrU;z5&l?jy}K(}JFP^R{7_s8a')}
FLOW_JOYCAPTION_MODELO = _d('l1QO!>!{yr(-Row4-SDR&s@WKvIXvA<f*PA')
FLOW_JOYCAPTION_GGUF = _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSXKx2k#9u15A|+wAmO?^9pE9~=')
FLOW_JOYCAPTION_MMPROJ = _d('v`e`{>-E8H#U5GL9utpgtx&@)`(e;I-rSLA`>=GIwMwX6<+6rv(-~dMM;y^Hu2sP-`~')
FLOW_SAIDAS = {'7': 'mascara', '18': 'guia', '32': 'frame'}

def _f44():
    return _blob_flow()

def _f45(tpl, *, frame_name, explicito=True, seed=42):
    tpl = copy.deepcopy(tpl)
    for nid in ('2', '7', '9', '12', '13', '18', '32', '35'):
        if nid not in tpl:
            raise ValueError(f'Workflow Foto Flow incompleto: falta o nó {nid}.')
    tpl['2']['inputs']['image'] = frame_name
    if explicito:
        tpl['34']['inputs']['value'] = True
        tpl['30']['inputs']['seed'] = int(seed)
    else:
        for node in tpl.values():
            for campo, valor in list(node.get('inputs', {}).items()):
                if isinstance(valor, list) and valor and (str(valor[0]) == '35'):
                    node['inputs'][campo] = ['2', 0]
        for nid in [str(n) for n in range(22, 32)] + ['34', '35']:
            tpl.pop(nid, None)
    keep = set()
    for nid in ('7', '13', '18', '32'):
        keep |= _f28(tpl, nid)
    grafo = {nid: n for nid, n in tpl.items() if nid in keep}
    for nid, node in grafo.items():
        for valor in node.get('inputs', {}).values():
            if isinstance(valor, list) and valor and (str(valor[0]) not in grafo):
                raise ValueError(f'Workflow Foto Flow com ligação quebrada no nó {nid}.')
    return grafo

def _f46(object_info, cls, campo):
    info = object_info.get(cls)
    if not isinstance(info, dict):
        return None
    entradas = info.get('input') or {}
    for grupo in ('required', 'optional'):
        opcoes = (entradas.get(grupo) or {}).get(campo)
        if isinstance(opcoes, (list, tuple)) and opcoes and isinstance(opcoes[0], list):
            return opcoes[0]
    return None

def _f47(object_info, explicito=True):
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
        lista = _f46(object_info, cls, campo)
        if isinstance(lista, list) and modelo not in lista:
            faltando.append(f'modelo {modelo}')
    if _d('oN$O;@2J^r-xy2O1qc') in object_info:
        for campo, modelo in FLOW_DETECTORES.items():
            lista = _f46(object_info, _d('oN$O;@2J^r-xy2O1qc'), campo)
            if isinstance(lista, list) and modelo not in lista:
                faltando.append(_d('yh5x>>8!+XoH=jz1qp>G') + modelo)
    if _d('l4OTy&5i9{-5E{') in object_info:
        lista = _f46(object_info, _d('l4OTy&5i9{-5E{'), 'model')
        if isinstance(lista, list) and FLOW_JOYCAPTION_MODELO not in lista:
            faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h*') + FLOW_JOYCAPTION_GGUF + _d('_z$RE@2k#soB') + FLOW_JOYCAPTION_MODELO + ')')
            faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h?y1>ORmtn*') + FLOW_JOYCAPTION_MMPROJ)
        for campo in ('mmproj', 'mmproj_name', 'clip_mmproj'):
            lista_mm = _f46(object_info, _d('l4OTy&5i9{-5E{'), campo)
            if isinstance(lista_mm, list) and FLOW_JOYCAPTION_MMPROJ not in lista_mm:
                faltando.append(_d('wMe{5=C_MT(*%3Q8V-qQ?h?y1>ORmtn*') + FLOW_JOYCAPTION_MMPROJ)
    return list(dict.fromkeys(faltando))

def _f48(history_entry):
    outputs = history_entry.get('outputs') or {}
    imagens = {}
    for nid, chave in FLOW_SAIDAS.items():
        for item in (outputs.get(nid) or {}).get('images') or []:
            if isinstance(item, dict) and item.get('filename'):
                imagens[chave] = item
                break
    texto = _f49(outputs.get('13') or {})
    if not texto:
        for node_out in outputs.values():
            texto = _f49(node_out or {})
            if texto:
                break
    return (imagens, texto)

def _f49(node_out):
    if isinstance(node_out, str):
        return node_out.strip()
    if isinstance(node_out, (list, tuple)):
        partes = [_f49(v) for v in node_out]
        return '\n'.join((p for p in partes if p)).strip()
    if not isinstance(node_out, dict):
        return ''
    for chave in ('text', 'string', 'value', 'caption'):
        if chave in node_out:
            texto = _f49(node_out[chave])
            if texto:
                return texto
    return ''
PROMPT_INPAINT_PADRAO = _d('w@I{Cs<Fj!)fruf9ukEo?Nik<|0tg}$&{QYx~*{2s0Y1S@2b*v)D%|0N)?rJ^IO6^x;WP|o1C0@@#bLIyHB}6?Y++~oE}%o8Wx3f<zC-;^exmf-_e9*@2GN?xkIf({`l!|-3L+20~?Mf_g%|4^kAPg+Jl%Y__T1>t5d5F{juL_oC{IZ0~m~Apj^)>>LA)Am(i1c{-ZU*w^ge^rufNY&KMZf0TYfZph3$v^*Gme-JP6#_M>LS_*An-<n)Vn(-U38N*s)4^b*HA{v*;d)!p5A^Qdy#y$7~V{;k<#&|Ox>93PA;pi{^=?jzDZ*pQKD<K}kRs#U#A{`lW*&JI_LN(qQ&_E*Ar>N(6L!qJOj>92R%y$kqE|Ek@4oE%Kg1|O7e;}XO+{xy?#)sT;Q^|3X<xlXHFruf`z*ccek0}7KXphnIx`6r(-(u0sI?x}mzya%jD<G;gkkX=^DN)CZ@^j*m+wrtTjo05@a?yh{;zX!Qns=3E*kX=^B9uJac>=M;7^CF)k-ie8R=%YE7yh5x_<Fw9ZoDNgY1X_@2@>kV$x;)o7&z_HN`>K4!tWLWFs;$R%&KwxS4-SED>{r5dx<B4J-qDU=^Qbk#w@JMZ>#K`))EF4l9|)3Y^<2U*^edkv(3q1ay0vuMy$7^L?Xcf#(i#}X1RlU-?_S9(x;WZ8%ao65?z3mp_(rP_{;<v>%oSJD1y;ax<x|Tw|3A!k*`1hW{^nxetWWq`;=PM;$q!1%9~6Xc?p1~=@g>m')
PROMPT_INPAINT_NEGATIVO_PADRAO = _d('@I|pi<F>*$jZ+PdMq0>p_gl*<?<LD^ir>j1w&p$6v`DN+<F?E=jZ+McMq0>Y@>kU=pnZ{JlHJ{D=%+cBs7AJ1<Gt7}oDosU4Ih$j<sODV`!3Bs*xlWD?zD8qs|)x{<*v?f*%=tc7$1Rj^g)Vw`6<yP)PtCBw&rHtu}Szz<+RUnkX=vJ0~CvE<w1&h`99h<$dryJy0vuCzfQJDs;j_j(oq=74;GYS<Py~~^CFXX-<Xbn^|WErya%>U{JqC6oESjU7#qN8;Y7nVwrtBb&xMj?w&rHqu}b(&<-F1^oDNgY1QeMk>{r1mwrtWe$(ERJx~g!|s|)x^|EtbsoE%EZ8CJk!<y6Tl_bJ<V(~y&I>FPDqxkLC)<hkE%(F7ES4+4~R;S$O)_b$wPo06P)?x}j%^ars+=B?Ov&Kyk61r*FD!*%a<x;)c1$c2<>y0w1awhQ=8=B?Rq#Zeg03l4>K?Nih;wrtBX!-df+>aTm<_*An-<n)Vh*%=tr0TYfZpis&z=_HeP$b^$=@3ecG_(QQt?7i7%(g_&U0TYfV^j*k2wrt!u*Pf3n_pfH#xl_AGruf}!&lFnA4_c6B^ij@rx<A@B*4^D>`>J{')
PROMPT_INPAINT_NEGATIVO_ROUPA = '(transparent clothing:1.5), (see-through fabric:1.5), (sheer fabric:1.4), ghost clothing, faded fabric, naked, nude, bare skin where the garment should be, (gap in the garment:1.5), (uncovered center:1.5), (two separate pieces:1.5), (skin in the middle:1.5), split garment, opening in the middle, exposed center, censored, skin folds, wrinkles, melted skin, distorted anatomy, extra limbs, deformed hands, cartoon, illustration, CGI, plastic skin, blurry, watermark, text, color mismatch, visible patch, seam, halo'
_TERMOS_ROUPA = ('roupa', 'vestido', 'camiseta', 'camisa', 'blusa', 'calca', 'calça', 'short', 'saia', 'biquini', 'biquíni', 'sutia', 'sutiã', 'calcinha', 'lingerie', 'cropped', 'top ', 'tecido', 'vestir', 'vestida', 'clothing', 'clothes', 'dress', 'shirt', 'blouse', 'pants', 'skirt', 'bikini', 'bra ', 'panties', 'fabric', 'garment', 'wearing', 'outfit', 'jeans', 'moletom', 'jaqueta', 'casaco', 'pijama', 'uniforme')

def _f50(texto):
    t = ' ' + texto.lower() + ' '
    return any((termo in t for termo in _TERMOS_ROUPA))
INPAINT_NOS = [_d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), _d('lt{Tt!?ns~*#'), _d('pH;V5$GO;P'), _d('o<g}>;=S2V-40U'), _d('n`@DO-o4Xy`4d~n4j%'), _d('kx8gd<F?;V(-~dMDHV=m=|;~s^d-?S'), _d('j%J-|<h#UX**jO&BNUKk>0Ht'), _d('ibAML>#XNv$QV}BC>xYy=l'), _d('lXSU4`n1k)'), _d('j%J-}@4Lii*#'), _d('n@F@k_?60b-xY3^'), _d('kxIEp@0-ML%o0n^9v`h{^I5|^'), _d('i$<<W!?ns~*#')]
INPAINT_CHECKPOINT = _d('v{I{E<G#{S_$74dIXt&m;X=b9(*o}n^1rD<)PXz2xk0^K@3z=&&JF')
INPAINT_CHECKPOINT_ROUPA = _d('vQocD@2bUP$q8WVH3)%V?o-q@@nXz2-IR%L^tF1#s{')
INPAINT_PASSOS = 30

def _f51():
    return _blob_inpaint()

def _f52(tpl, *, imagem_name, prompt='', negativo='', seed=42):
    tpl = copy.deepcopy(tpl)
    for nid in ('1', '3', '6', '7', '10', '11', '12', '13', '14', '15', '17', '18', '19'):
        if nid not in tpl:
            raise ValueError(f'Workflow Inpaint incompleto: falta o nó {nid}.')
    tpl['3']['inputs']['image'] = imagem_name
    texto = (prompt or '').strip()
    if texto and _f50(texto):
        texto = texto + ', (one single continuous opaque solid fabric garment:1.5) fully covering the entire masked area including the center, unbroken fabric across the middle with no opening and no skin showing in the center, thick real fabric with visible weave texture, folds and seams, worn naturally on the body, correct anatomy, same lighting and color temperature as the photo, seamless blend, photorealistic, ultra detailed'
        negativo_padrao = PROMPT_INPAINT_NEGATIVO_ROUPA
    else:
        negativo_padrao = PROMPT_INPAINT_NEGATIVO_PADRAO
    vestir = bool(texto and _f50(texto))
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

def _f53(object_info, prompt=''):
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
    lista = _f46(object_info, _d('n@_z=;i$xG(g}3P3m%1a(_70a_9*'), 'ckpt_name')
    if isinstance(lista, list):
        if INPAINT_CHECKPOINT not in lista:
            faltando.append(f'modelo {INPAINT_CHECKPOINT}')
        if _f50(prompt or '') and INPAINT_CHECKPOINT_ROUPA not in lista:
            faltando.append(f'modelo {INPAINT_CHECKPOINT_ROUPA} (necessario para vestir no Inpaint)')
    return list(dict.fromkeys(faltando))

def _f54(history_entry):
    outputs = history_entry.get('outputs') or {}
    imagens = []
    for item in (outputs.get('15') or {}).get('images') or []:
        if isinstance(item, dict) and item.get('filename'):
            imagens.append(item)
    return imagens

def _f55(plan, selected):
    selected = sorted(set((int(n) for n in selected)))
    if not selected or selected != list(range(selected[0], selected[0] + len(selected))):
        return None
    frames = sum((plan['segments'][n - 1]['cap'] for n in selected)) - OVERLAP * (len(selected) - 1)
    inicio = plan['segments'][selected[0] - 1]['skip'] / FPS
    return (inicio, frames / FPS, frames)

def _f56(video_path, original_path, inicio_s, duracao_s, dest):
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

def _f57(path, timeout=10):
    with urllib.request.urlopen(COMFY + path, timeout=timeout) as r:
        return r.read()

def _f58():
    try:
        data = json.loads(_f57('/system_stats', timeout=4))
        return {'online': True, 'detalhe': data.get('system', {})}
    except Exception as e:
        return {'online': False, 'erro': str(e)}

def _f59(filename, content, content_type='application/octet-stream'):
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

def _f60(workflow, client_id):
    payload = json.dumps({'prompt': workflow, 'client_id': client_id}).encode()
    req = urllib.request.Request(COMFY + '/prompt', data=payload, method='POST', headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode('utf-8', 'replace')[:2000]
        raise RuntimeError(f'O ComfyUI recusou o workflow (HTTP {e.code}). Detalhe: {detalhe}')

def _f61(path, obj=None, timeout=15):
    payload = json.dumps(obj or {}).encode()
    req = urllib.request.Request(COMFY + path, data=payload, method='POST', headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}

def _f62(prompt_id):
    erros = []
    if prompt_id:
        try:
            _f61('/queue', {'delete': [prompt_id]})
        except Exception as e:
            erros.append(str(e))
    try:
        _f61('/interrupt')
    except Exception as e:
        erros.append(str(e))
    if prompt_id:

        def _repetir():
            for _ in range(60):
                time.sleep(5)
                try:
                    fila = json.loads(_f57('/queue', timeout=10))
                except Exception:
                    return
                rodando = [item[1] for item in fila.get('queue_running') or [] if isinstance(item, (list, tuple)) and len(item) > 1]
                if prompt_id not in rodando:
                    return
                try:
                    _f61('/interrupt', {'prompt_id': prompt_id})
                except Exception:
                    pass
        threading.Thread(target=_repetir, daemon=True).start()
    return erros

def _f63(prompt_id):
    try:
        return json.loads(_f57(f'/history/{urllib.parse.quote(prompt_id)}', timeout=15))
    except Exception:
        return {}

def _f64(history_entry):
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

def _f65(history_entry):
    imagens = []
    for node_out in (history_entry.get('outputs') or {}).values():
        if not isinstance(node_out, dict):
            continue
        for item in node_out.get('images') or []:
            if isinstance(item, dict) and str(item.get('filename', '')).lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                imagens.append(item)
    return imagens

def _f66(item, dest_dir):
    qs = urllib.parse.urlencode({'filename': item['filename'], 'subfolder': item.get('subfolder', ''), 'type': item.get('type', 'output')})
    data = _f57(f'/view?{qs}', timeout=300)
    dest = dest_dir / Path(item['filename']).name
    dest.write_bytes(data)
    return dest

def _f67(segment_paths, total_frames, dest):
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

def _f68():
    try:
        return json.loads(ESTADO_PATH.read_text(encoding='utf-8'))
    except Exception:
        return {'job': None}

def _f69(state):
    tmp = ESTADO_PATH.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(ESTADO_PATH)

def _f70(**kw):
    with _lock:
        state = _f68()
        job = state.get('job') or {}
        job.update(kw)
        if job.get('status'):
            job['progresso'] = _f6(job)
        state['job'] = job
        _f69(state)
        return job

def _f71(**kw):
    with _lock:
        state = _f68()
        check = state.get('check') or {}
        check.update(kw)
        if check.get('status'):
            check['progresso'] = _f7(check)
        state['check'] = check
        _f69(state)
        return check

def _f72(**kw):
    with _lock:
        state = _f68()
        foto = state.get('foto') or {}
        for legado in ('pose_modo', 'pose_forca', 'canny', 'canny_forca'):
            foto.pop(legado, None)
        foto.update(kw)
        if foto.get('status'):
            foto['progresso'] = _f9(foto)
        state['foto'] = foto
        _f69(state)
        return foto

def _f73(**kw):
    with _lock:
        state = _f68()
        inpaint = state.get('inpaint') or {}
        inpaint.update(kw)
        if inpaint.get('status'):
            inpaint['progresso'] = _f15(inpaint)
        state['inpaint'] = inpaint
        _f69(state)
        return inpaint

def _f74(**kw):
    with _lock:
        state = _f68()
        flow = state.get('flow') or {}
        flow.update(kw)
        if flow.get('status'):
            flow['progresso'] = _f12(flow)
        state['flow'] = flow
        _f69(state)
        return flow
JOB_ATIVOS = ('enviando', 'gerando', 'baixando', 'juntando')

def _f75(job_id):
    job = _f68().get('job') or {}
    return job.get('id') == job_id and job.get('status') == 'cancelado'

def _f76(job_id, video, ref, prompt, seed, replace, duration, selected=None, resolucao='media', margem='normal'):
    listener = None
    try:
        plan = _f3(duration, selected, resolucao)
        selected = plan['selected_segments']
        tpl = _f23()
        slots = _f4(plan, selected)
        _f70(status='enviando', mensagem='Enviando vídeo e referência para o ComfyUI…', plano=plan, slots=slots, selected_segments=selected, resolucao=resolucao, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None)
        video_name = _f59(video[0], video[1], video[2])
        ref_name = _f59(ref[0], ref[1], ref[2])
        if _f75(job_id):
            return
        workflow = _f38(tpl, video_name=video_name, ref_name=ref_name, prompt=prompt, seed=seed, replace=replace, plan=plan, selected=selected, resolucao=resolucao, margem=margem)
        for slot in slots:
            if slot['selected']:
                slot['status'] = 'gerando'
        _f70(status='gerando', slots=slots, progresso_ws=None, mensagem='Gerando no ComfyUI. Pode deixar rodando e voltar depois.')
        client_id = uuid.uuid4().hex
        tracker = ProgressTracker(selected, _f5(workflow, selected))
        ultimo = {'percent': -1.0, 'etapa': None}

        def _on_ws(snap):
            if _f75(job_id):
                return
            job = _f68().get('job') or {}
            prog = _f6({**job, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5 or prog['etapa'] != ultimo['etapa']:
                ultimo.update(percent=prog['percent'], etapa=prog['etapa'])
                _f70(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f60(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f75(job_id):
            _f62(prompt_id)
            return
        _f70(prompt_id=prompt_id)
        deadline = time.time() + max(6 * 3600, plan['estimativa_min'] * 60 * 2)
        entry = None
        while time.time() < deadline:
            if _f75(job_id):
                return
            hist = _f63(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na geração. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f75(job_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o ComfyUI (6h). Veja se ele ainda está gerando.')
        videos = _f64(entry)
        if not videos:
            raise RuntimeError('A geração terminou, mas não achei vídeo de saída no histórico do ComfyUI.')
        _f70(status='baixando', mensagem='Baixando os segmentos gerados…')
        dest_dir = SAIDAS / job_id
        dest_dir.mkdir(parents=True, exist_ok=True)
        por_numero = {}
        for v in videos:
            p = _f66(v, dest_dir)
            m = re.search('SEG(\\d+)', v['filename'], re.I)
            n = int(m.group(1)) if m else None
            if n is None or n not in selected:
                n = next((s for s in selected if s not in por_numero), None)
            if n is not None:
                por_numero[n] = p
                slot = slots[n - 1]
                slot['status'] = 'pronto'
                slot['arquivo'] = f'saidas/{job_id}/{p.name}'
                _f70(slots=slots)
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
            _f70(status='juntando', mensagem='Juntando os segmentos (cortando a sobreposição)…')
            joined, aviso = _f67(paths, joined_frames, dest_dir / 'video-final.mp4')
            final = joined
            mensagem = 'Pronto! Vídeo gerado.'
        else:
            final = None
            aviso = f'Não juntei os segmentos porque a seleção tem uma lacuna ({', '.join(('SEG' + str(n) for n in selected))} não é um trecho contínuo). Entreguei cada segmento separado, para baixar pelo card.'
            mensagem = 'Pronto! Segmentos gerados (sem junção, por causa da lacuna na seleção).'
        janela = _f55(plan, selected)
        if final and janela:
            inicio_s, duracao_s, _frames = janela
            _f70(status='juntando', mensagem='Colando o áudio original no vídeo final…')
            sufixo = Path(video[0]).suffix or '.mp4'
            original_path = dest_dir / f'original-com-audio{sufixo}'
            original_path.write_bytes(video[1])
            com_audio, aviso_audio = _f56(final, original_path, inicio_s, duracao_s, dest_dir / 'video-final-com-audio.mp4')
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
        _f70(status='pronto', mensagem=mensagem, slots=slots, final=rel(final) if final else None, segmentos=[rel(p) for p in paths], aviso=aviso, terminado_em=time.time())
    except Exception as e:
        if _f75(job_id):
            return
        job = _f68().get('job') or {}
        slots = job.get('slots') or []
        for slot in slots:
            if slot.get('selected', True) and slot.get('status') != 'pronto':
                slot['status'] = 'erro'
        _f70(status='erro', mensagem=f'Erro: {e}', slots=slots, terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
CHECK_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f77(check_id):
    check = _f68().get('check') or {}
    return check.get('id') == check_id and check.get('status') == 'cancelado'

def _f78(check_id, video, ref, replace, duration, margem='normal'):
    listener = None
    try:
        tpl = _f23()
        _f71(status='enviando', mensagem='Enviando vídeo e referência para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, video=None)
        video_name = _f59(video[0], video[1], video[2])
        ref_name = _f59(ref[0], ref[1], ref[2])
        if _f77(check_id):
            return
        workflow = _f37(tpl, video_name=video_name, ref_name=ref_name, replace=replace, margem=margem)
        _f71(status='gerando', mensagem='Conferindo a máscara: o SAM3 rastreia o vídeo inteiro, sem gerar nada.')
        client_id = uuid.uuid4().hex
        sam3_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('i)NJ^)sDhu*%EBk3mJ<')]
        tracker = CheckTracker(sam3_ids)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f77(check_id):
                return
            check = _f68().get('check') or {}
            prog = _f7({**check, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f71(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f60(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f77(check_id):
            _f62(prompt_id)
            return
        _f71(prompt_id=prompt_id)
        deadline = time.time() + max(1800, int(duration) * 60)
        entry = None
        while time.time() < deadline:
            if _f77(check_id):
                return
            hist = _f63(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro no Check mask. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f77(check_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o Check mask no ComfyUI.')
        videos = _f64(entry)
        if not videos:
            raise RuntimeError('O Check mask terminou, mas não achei o vídeo da máscara no histórico.')
        _f71(status='baixando', mensagem='Baixando a máscara…')
        dest_dir = SAIDAS / f'check-{check_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        baixado = _f66(videos[0], dest_dir)
        destino = dest_dir / 'mascara.mp4'
        if baixado != destino:
            baixado.replace(destino)
        _f71(status='pronto', mensagem='Máscara conferida.', video=f'saidas/check-{check_id}/mascara.mp4', frames=int(round(duration * FPS)), terminado_em=time.time())
    except Exception as e:
        if _f77(check_id):
            return
        _f71(status='erro', mensagem=f'Erro no Check mask: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
FOTO_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f79(foto_id):
    foto = _f68().get('foto') or {}
    return foto.get('id') == foto_id and foto.get('status') == 'cancelado'

def _f80(foto_id, cena, identidade, corpo, fundo, prompt, seed, resolucao=FOTO_RESOLUCAO_PADRAO, steps=FOTO_STEPS_PADRAO, novo_fundo=None):
    listener = None
    try:
        try:
            object_info = json.loads(_f57('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f43(object_info)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para gerar a foto: ' + '; '.join(faltando) + _d('_6M6l<i5gi-CbAIN*9k~<zC4ux+u_h>V}wQw~u(&ze4yOr0I)ioDW^j1QUa9<r2wx*(1_1!lbk%'))
        _f72(status='enviando', mensagem='Enviando as fotos para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, imagem=None)
        cena_name = _f59(cena[0], cena[1], cena[2])
        identidade_name = corpo_name = novo_fundo_name = None
        if fundo and novo_fundo:
            novo_fundo_name = _f59(novo_fundo[0], novo_fundo[1], novo_fundo[2])
        if not fundo:
            identidade_name = _f59(identidade[0], identidade[1], identidade[2])
            if corpo:
                corpo_name = _f59(corpo[0], corpo[1], corpo[2])
        if _f79(foto_id):
            return
        workflow = _f42(_f39(), cena_name=cena_name, identidade_name=identidade_name, corpo_name=corpo_name, fundo=fundo, novo_fundo_name=novo_fundo_name, prompt=prompt, seed=seed, resolucao=resolucao, steps=steps)
        _f72(status='gerando', mensagem='Trocando o fundo da foto no ComfyUI…' if fundo else 'Trocando a pessoa na foto no ComfyUI…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, steps)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f79(foto_id):
                return
            foto = _f68().get('foto') or {}
            prog = _f9({**foto, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f72(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f60(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f79(foto_id):
            _f62(prompt_id)
            return
        _f72(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f79(foto_id):
                return
            hist = _f63(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na foto. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f79(foto_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando a foto no ComfyUI (1h).')
        imagens = _f65(entry)
        if not imagens:
            raise RuntimeError('A foto terminou, mas não achei imagem de saída no histórico do ComfyUI.')
        _f72(status='baixando', mensagem='Baixando a foto…')
        dest_dir = SAIDAS / f'foto-{foto_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        baixada = _f66(imagens[0], dest_dir)
        destino = dest_dir / ('foto' + (baixada.suffix or '.png'))
        if baixada != destino:
            baixada.replace(destino)
        _f72(status='pronto', mensagem='Pronto! Fundo trocado.' if fundo else 'Pronto! Pessoa trocada na foto.', imagem=f'saidas/foto-{foto_id}/{destino.name}', terminado_em=time.time())
    except Exception as e:
        if _f79(foto_id):
            return
        _f72(status='erro', mensagem=f'Erro na foto: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
FLOW_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f81(flow_id):
    flow = _f68().get('flow') or {}
    return flow.get('id') == flow_id and flow.get('status') == 'cancelado'

def _f82(flow_id, frame, explicito, seed):
    listener = None
    try:
        try:
            object_info = json.loads(_f57('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f47(object_info, explicito=explicito)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para a Foto Flow: ' + '; '.join(faltando) + '. Instale/confira e reinicie o ComfyUI. As outras abas não dependem disso.')
        _f74(status='enviando', mensagem='Enviando o frame para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, resultados=None, prompt_texto=None)
        frame_name = _f59(frame[0], frame[1], frame[2])
        if _f81(flow_id):
            return
        workflow = _f45(_f44(), frame_name=frame_name, explicito=explicito, seed=seed)
        _f74(status='gerando', mensagem='Cobrindo com cropped + short e montando máscara, guia e prompt…' if explicito else 'Montando máscara, guia e prompt…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, 30, passos_fixos=False)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f81(flow_id):
                return
            flow = _f68().get('flow') or {}
            prog = _f12({**flow, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f74(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f60(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f81(flow_id):
            _f62(prompt_id)
            return
        _f74(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f81(flow_id):
                return
            hist = _f63(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na Foto Flow. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f81(flow_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando a Foto Flow no ComfyUI (1h).')
        imagens, texto = _f48(entry)
        faltou = [nome for chave, nome in (('frame', 'imagem coberta/frame usado'), ('mascara', 'máscara'), ('guia', 'guia composta')) if chave not in imagens]
        if faltou:
            raise RuntimeError('A Foto Flow terminou, mas não achei no histórico: ' + ', '.join(faltou) + '.')
        if not texto:
            raise RuntimeError(_d('nFpRg{<n)n&=OCF9v_lw>0HSywrtWi$kCI?IjJ?*yHCAFs<(@F*#%6<N*<3V@Ic8l>NuY{)X|k<>9W=Zs!qE=s_^@8*$Yv^9XpPGsT='))
        _f74(status='baixando', mensagem='Baixando imagem, máscara, guia e prompt…')
        dest_dir = SAIDAS / f'flow-{flow_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        nomes = {'frame': 'frame-usado', 'mascara': 'mascara', 'guia': 'guia-composta'}
        resultados = {}
        for chave, item in imagens.items():
            baixada = _f66(item, dest_dir)
            destino = dest_dir / (nomes[chave] + (baixada.suffix or '.png'))
            if baixada != destino:
                baixada.replace(destino)
            resultados[chave] = f'saidas/flow-{flow_id}/{destino.name}'
        prompt_path = dest_dir / 'prompt-flow.txt'
        prompt_path.write_text(texto.rstrip() + '\n', encoding='utf-8')
        resultados['prompt'] = f'saidas/flow-{flow_id}/prompt-flow.txt'
        _f74(status='pronto', mensagem='Pronto! Máscara, guia e prompt-flow.txt gerados.', resultados=resultados, prompt_texto=texto, terminado_em=time.time())
    except Exception as e:
        if _f81(flow_id):
            return
        _f74(status='erro', mensagem=f'Erro na Foto Flow: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
INPAINT_ATIVOS = ('enviando', 'gerando', 'baixando')

def _f83(inpaint_id):
    inpaint = _f68().get('inpaint') or {}
    return inpaint.get('id') == inpaint_id and inpaint.get('status') == 'cancelado'

def _f84(inpaint_id, imagem, prompt, negativo, seed):
    listener = None
    try:
        try:
            object_info = json.loads(_f57('/object_info', timeout=15))
        except Exception:
            object_info = {}
        faltando = _f53(object_info, prompt)
        if faltando:
            raise RuntimeError('Falta no ComfyUI para o Inpaint: ' + '; '.join(faltando) + '. Instale/confira e reinicie o ComfyUI. As outras abas não dependem disso.')
        _f73(status='enviando', mensagem='Enviando a foto com a máscara para o ComfyUI…', iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, imagens=None)
        imagem_name = _f59(imagem[0], imagem[1], imagem[2])
        if _f83(inpaint_id):
            return
        workflow = _f52(_f51(), imagem_name=imagem_name, prompt=prompt, negativo=negativo, seed=seed)
        _f73(status='gerando', mensagem='Gerando as opções do inpaint no ComfyUI…')
        client_id = uuid.uuid4().hex
        sampler_ids = [nid for nid, n in workflow.items() if n.get('class_type') == _d('lXSU4`n1k)')]
        tracker = FotoTracker(sampler_ids, INPAINT_PASSOS, passos_fixos=False)
        ultimo = {'percent': -1.0}

        def _on_ws(snap):
            if _f83(inpaint_id):
                return
            inpaint = _f68().get('inpaint') or {}
            prog = _f15({**inpaint, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5:
                ultimo['percent'] = prog['percent']
                _f73(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f60(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        if _f83(inpaint_id):
            _f62(prompt_id)
            return
        _f73(prompt_id=prompt_id)
        deadline = time.time() + 3600
        entry = None
        while time.time() < deadline:
            if _f83(inpaint_id):
                return
            hist = _f63(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro no Inpaint. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if _f83(inpaint_id):
            return
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o Inpaint no ComfyUI (1h).')
        imagens = _f54(entry)
        if not imagens:
            raise RuntimeError('O Inpaint terminou, mas não achei imagens de saída no histórico do ComfyUI.')
        _f73(status='baixando', mensagem='Baixando as opções…')
        dest_dir = SAIDAS / f'inpaint-{inpaint_id}'
        dest_dir.mkdir(parents=True, exist_ok=True)
        caminhos = []
        for i, item in enumerate(imagens, 1):
            baixada = _f66(item, dest_dir)
            destino = dest_dir / (f'opcao-{i}' + (baixada.suffix or '.png'))
            if baixada != destino:
                baixada.replace(destino)
            caminhos.append(f'saidas/inpaint-{inpaint_id}/{destino.name}')
        _f73(status='pronto', mensagem=f'Pronto! {len(caminhos)} opção(ões) de inpaint geradas.', imagens=caminhos, terminado_em=time.time())
    except Exception as e:
        if _f83(inpaint_id):
            return
        _f73(status='erro', mensagem=f'Erro no Inpaint: {e}', terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()

def _f85(body, content_type):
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

def _f86(fields, duration):
    total_segs = len(_f3(duration)['segments'])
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
            tpl_info = {'importado': False, 'embutido': True, 'origem': 'embutido', 'validacao': _f26(_f23())}
            estado = _f68()
            self._json({'comfyui': _f58(), 'template': tpl_info, 'job': _f17(estado.get('job')), 'check': _f8(estado.get('check')), 'foto': _f10(estado.get('foto')), 'inpaint': _f16(estado.get('inpaint')), 'flow': _f13(estado.get('flow'))})
        elif path == '/api/job':
            self._json({'job': _f17(_f68().get('job'))})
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
            estado = _f68()
            job = estado.get('job') or {}
            check = estado.get('check') or {}
            foto = estado.get('foto') or {}
            flow = estado.get('flow') or {}
            inpaint = estado.get('inpaint') or {}
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') not in FOTO_ATIVOS) and (flow.get('status') not in FLOW_ATIVOS) and (inpaint.get('status') in INPAINT_ATIVOS):
                _f73(status='cancelado', mensagem='Inpaint parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f62(inpaint.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') not in FOTO_ATIVOS) and (flow.get('status') in FLOW_ATIVOS):
                _f74(status='cancelado', mensagem='Foto Flow parada por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f62(flow.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') not in CHECK_ATIVOS and (foto.get('status') in FOTO_ATIVOS):
                _f72(status='cancelado', mensagem='Foto parada por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f62(foto.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS and check.get('status') in CHECK_ATIVOS:
                _f71(status='cancelado', mensagem='Check mask parado por você. O ComfyUI continua aberto.', terminado_em=time.time())
                erros = _f62(check.get('prompt_id'))
                return self._json({'ok': True, 'avisos': erros})
            if job.get('status') not in JOB_ATIVOS:
                return self._json({'erro': 'Não há geração em andamento para parar.'}, 409)
            slots = job.get('slots') or []
            for slot in slots:
                if slot.get('status') == 'gerando':
                    slot['status'] = 'cancelado'
            _f70(status='cancelado', mensagem='Geração parada por você. O ComfyUI continua aberto e pronto para outra geração.', slots=slots, terminado_em=time.time())
            erros = _f62(job.get('prompt_id'))
            return self._json({'ok': True, 'avisos': erros})
        if path == '/api/check-mask':
            fields, files = _f85(self._body(), self.headers.get('Content-Type', ''))
            estado = _f68()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'Já existe um Check mask em andamento. Espere terminar.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'A Foto Flow ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            if 'video' not in files or 'referencia' not in files:
                return self._json({'erro': 'Envie o vídeo original e a imagem de referência.'}, 400)
            try:
                duration = float(fields.get('duracao') or 0)
            except ValueError:
                return self._json({'erro': 'Duração inválida.'}, 400)
            if duration <= 0:
                return self._json({'erro': 'Não consegui detectar a duração do vídeo. Tente outro arquivo (mp4).'}, 400)
            margem = (fields.get('margem') or 'normal').strip().lower()
            if margem not in MARGENS:
                return self._json({'erro': 'Margem inválida. Escolha apertada, normal ou folgada.'}, 400)
            if not _f58()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            check_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f71(id=check_id, status='enviando', mensagem='Preparando…', video=None, frames=None, margem=margem, duracao=duration, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f78, daemon=True, args=(check_id, files['video'], files['referencia'], fields.get('replace', 'true') == 'true', duration, margem)).start()
            return self._json({'ok': True, 'check_id': check_id, 'margem': margem})
        if path == '/api/gerar':
            fields, files = _f85(self._body(), self.headers.get('Content-Type', ''))
            estado = _f68()
            job = estado.get('job') or {}
            if job.get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'A Foto Flow ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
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
                selected = _f86(fields, duration)
            except ValueError as e:
                return self._json({'erro': str(e)}, 400)
            resolucao = (fields.get('resolucao') or 'media').strip().lower()
            if resolucao not in RESOLUCOES:
                return self._json({'erro': 'Resolução inválida. Escolha baixa, média ou alta.'}, 400)
            margem = (fields.get('margem') or 'normal').strip().lower()
            if margem not in MARGENS:
                return self._json({'erro': 'Margem inválida. Escolha apertada, normal ou folgada.'}, 400)
            plan = _f3(duration, selected, resolucao)
            if not _f58()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            job_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f70(id=job_id, status='enviando', mensagem='Preparando…', final=None, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None, segmentos=[], aviso=None, plano=plan, resolucao=resolucao, seed=seed, margem=margem, slots=_f4(plan, selected), selected_segments=selected)
            threading.Thread(target=_f76, daemon=True, args=(job_id, files['video'], files['referencia'], (fields.get('prompt') or '').strip(), seed, fields.get('replace', 'true') == 'true', duration, selected, resolucao, margem)).start()
            return self._json({'ok': True, 'job_id': job_id, 'plano': plan, 'seed': seed})
        if path == '/api/foto':
            fields, files = _f85(self._body(), self.headers.get('Content-Type', ''))
            estado = _f68()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'Já existe uma foto gerando. Espere terminar.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'A Foto Flow ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            fundo = fields.get('fundo', 'false') == 'true'
            foto_res = _f0(fields.get('foto_resolucao'))
            foto_st = FOTO_STEPS_FIXO
            if 'cena' not in files:
                return self._json({'erro': 'Envie a foto da cena (o frame original).'}, 400)
            if not fundo and 'identidade' not in files:
                return self._json({'erro': 'Envie a foto de identidade da modelo.'}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if not _f58()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            foto_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f72(id=foto_id, status='enviando', mensagem='Preparando…', imagem=None, fundo=fundo, seed=seed, resolucao=foto_res, steps=foto_st, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f80, daemon=True, args=(foto_id, files['cena'], None if fundo else files.get('identidade'), None if fundo else files.get('corpo'), fundo, (fields.get('prompt') or '').strip(), seed, foto_res, foto_st), kwargs={'novo_fundo': files.get('novo_fundo') if fundo else None}).start()
            return self._json({'ok': True, 'foto_id': foto_id, 'seed': seed, 'fundo': fundo, 'resolucao': foto_res, 'steps': foto_st})
        if path == '/api/foto-flow':
            fields, files = _f85(self._body(), self.headers.get('Content-Type', ''))
            estado = _f68()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'Já existe uma Foto Flow gerando. Espere terminar.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'O Inpaint ainda está gerando. Espere terminar ou pare ele.'}, 409)
            explicito = fields.get('explicito', 'true') == 'true'
            if 'frame' not in files:
                return self._json({'erro': 'Envie o frame para a Foto Flow.'}, 400)
            try:
                seed_bruta = (fields.get('seed') or '').strip()
                seed = int(seed_bruta) if seed_bruta else random.SystemRandom().randint(0, 2147483647)
            except ValueError:
                return self._json({'erro': 'Seed inválida.'}, 400)
            if not _f58()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            flow_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f74(id=flow_id, status='enviando', mensagem='Preparando…', resultados=None, prompt_texto=None, explicito=explicito, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f82, daemon=True, args=(flow_id, files['frame'], explicito, seed)).start()
            return self._json({'ok': True, 'flow_id': flow_id, 'explicito': explicito, 'seed': seed})
        if path == '/api/inpaint':
            fields, files = _f85(self._body(), self.headers.get('Content-Type', ''))
            estado = _f68()
            if (estado.get('job') or {}).get('status') in JOB_ATIVOS:
                return self._json({'erro': 'Já existe uma geração de vídeo em andamento. Espere terminar.'}, 409)
            if (estado.get('check') or {}).get('status') in CHECK_ATIVOS:
                return self._json({'erro': 'O Check mask ainda está rodando. Espere terminar ou pare ele.'}, 409)
            if (estado.get('foto') or {}).get('status') in FOTO_ATIVOS:
                return self._json({'erro': 'A foto ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('flow') or {}).get('status') in FLOW_ATIVOS:
                return self._json({'erro': 'A Foto Flow ainda está gerando. Espere terminar ou pare ela.'}, 409)
            if (estado.get('inpaint') or {}).get('status') in INPAINT_ATIVOS:
                return self._json({'erro': 'Já existe um Inpaint gerando. Espere terminar.'}, 409)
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
            if not _f58()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            inpaint_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f73(id=inpaint_id, status='enviando', mensagem='Preparando…', imagens=None, seed=seed, iniciado_em=time.time(), terminado_em=None, prompt_id=None, progresso_ws=None)
            threading.Thread(target=_f84, daemon=True, args=(inpaint_id, files['imagem'], (fields.get('prompt') or '').strip(), (fields.get('negativo') or '').strip(), seed)).start()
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
