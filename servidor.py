import base64
import copy
import hashlib
import json
import mimetypes
import os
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
PORT = int(os.environ.get('ARIJUTSU_PORT', '3010'))
COMFY = os.environ.get('COMFYUI_URL', 'http://127.0.0.1:8188').rstrip('/')
POLL_SECS = float(os.environ.get('ARIJUTSU_POLL_SECS', '5'))
FPS = 16
SEG_FRAMES = 81
ADVANCE = 76
OVERLAP = SEG_FRAMES - ADVANCE
MIN_POR_SEGMENTO = 22
_lock = threading.Lock()
_P = ['2Dg%qab^}grPI92tvm~2x&IA^Zv*!4VxvGjW0wm-czl!ANHA<ZV8`eft=D|G>P4sv?H=B1I6~aECDRE1tr?03wKJg3_atKD>', 'RgH+CUnb*e~Ap}DaV_u8YF;bdWs^D5<mS)alhW}8n%W0UtUcI+2Led>);_lKZ2%xA)_Tkv$oPn(ng7#UCP|6*qFy12hNl1E_', '<l4JrM;latj|sXg3$<2I-z470O4X2#z(u28Run9?h9>&)^Tkw0jP-{Er3>GX{^Zr1=PtvEBAEy#EG11D0}qGd1?J!G=?xd<U', 'DXKsUP5=z^SI&HXF~?GvOtD%!7$MT#yG_%|g2L76V^dp%L|g{*E-C&MSeq3wIWXu+}UPQTbaY%k<}sjEpo5kOBu7o&Ugj8c{', '{#Vflk@O51YFJIl6)n{b^1L%Mg^YPJfl~<u1Iu$HR2LCG<afs{cK<bZ%3VF-j6780y%7@do;p1V4W&V7Q+f`YxM8V215M)RW', 'm~s0ZrykfRaW3F^L7ZanVBnsBx~-1WSFZH9NPtY@e!vk=oRIasCOS&t*F}bfaZZ8^EMylP(S!A_XgB6S#s)z0;zRwEHz1oT0', 'y_^C_N>&BtNdJKy|%;(8ysHc$i1kXO9<OZ{hBXaU8el5zF^ER0A_rE{<n+<Vk0^Xy6|>@h@IF0-J2N-X0ro#*;$DkBB(-O-H', '+G%7f~isO$>Vxpimnyo5K1n8jEP5_EbF4T!@?#gHSt`oxhAEF^y_>Kpw`XFr+5+t|!gT;k}O=pS_FgGc^2)&1+IVyD*Mik=P', 'B|b_AZ$PNFR!9MHsZHX1r_5w1*=PFBZ^FazIN<$6jtzTz!kybBwbeZ6tRAB3xfxQfnxh!FeDA9$+2nMNOxIi(#9r9z~x=}(1', '#6_!ynIgPpj*t|WrX{j|7O7%*5`D{Q)mxVziJ>6tJD#0_wnl0F|TBtNd=T%R<G|9QVe4RVGN#goU5IHwn<;UvH<NRW~IXvW(', 'z%@Tv0^%uwyTF$JxuBmm#)3FqlN^V}u*$(OXvuMF*$VtnM;P(LRJjMUk7-S7Qu6d2_SaxH#y%Y#0jBr6h=@==1tYh2(_0)4w', '$>iEfXEj!e-xnW)7)S>THW?rqLvw5h>&TZ1--tlYO);Aa*aaP%5Hr8#mszE>+{8s!?28qnanz{aAW~0`Y6gs`C$;F0m@w?A|', '1;>brI{1V4u3I{})Cq_^jz@clJ-qNg6X(+0A>}V+Q7ersZ$_J6KL+4g@J(evbrpsNr;j)Xri{1j`+(K&myucQDWALb&fJd61', 'WIRk@K#WORr;7CI&J=M{<+DP*l&vg$aG-g`jmv(Hekp_a;BiO0Iz+MH4%7Dr4!MwvG?MR;cJ?D~W`QfM{}0{PBR;sCZZ3ve=', 'O!FYL$L;Gaiyg2CFo^eqBqBk*XtU$J{)6X38?%hco+_hl@QEi``YHkexJDuCM*?<X*gmcwAphu);)fuQZ@DNq)A~uU?WBD5f', '*A}Q!Yq%c#|EnQPXYCSfn+H@QVzyNkC%J4d1gaSH#6CeQj9=id_}yS4q%Xy|yp2iS_E`-9jSyO`6P3#FSL{U22XR0jPTNW-=', 'LeYLve}>|pl~Dn5^8tcX%m6!PV7xSrQV;3f^!SH@(Xn_apn^o-2u*KJYW~KZE^jvVvP=_N6Ol>Q5xSxz?gX$RBr#%zX~cgg?', '7?5!4r?UF)&p~<mh(SviWHMeQVl4&xgv(4{HMKXoOVqd)IgR>A2oL{cnYk@0z-EK%Wm7XiDIen{B^+Z2*7lZL1+y`leb0IpW', '>Iw9C~I_VBZaivEC!QnA+wbAD4k?8ns3_d_ajNaW#x7H8B5_>$Pg&MKJ64Y(>)@rJ%MCKf^YsGesIFk*vN^I)$tsxbmk>9~m', 'Kr?FnK<=#U$pe~ph?u?hD+9kw-$chS)M(h?7tD%U7<h8fJW#NrLw+!;m5c{*G;-u?l+1ro+7u%u=U*(}a*OxLozOI#8_k!6|', '%{d@b<l$7F$9n3S-1htE?`l;c+$a+J7!}*W;A-88$>Km-Uw}Iq4KRs*EcB5zG}-=RgamVnIU&idwFv#wf8tsY#8D!JAzT4iO', '6L6z9GsY-PfBSU`lwfS1)v;K4vm+%Nv#V%E%=9^cskjxvpZ}K03)x91QYWSxs5gUyBWDKDq9NjX{*s1M@xeJ36xXJb5cyPUN', '1`PH{ON^GwPhzJ62wd8N9OfXK@VI-TN@1wYZP+h&A8+w4%2&0`0lZaik!Ci#)(`(&$ycBPjnh0&oLfbdG(|mhF*g0|@(vm#l', 'Wi#m}L8T8s4Iyr#?JqnryQixo-z=@X0DfL7Qtu)5K{7p!p{a&N09reLdbOF-WEm+u!H07WO<uu{~bG0Zb#Yj<{dexP`8$@&Y', 'U00']
def _f0(duration_secs, selected=None):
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
    return {'total_frames': total, 'segments': segments, 'selected_segments': list(selected), 'estimativa_min': len(selected) * MIN_POR_SEGMENTO, 'estimativa_total_min': len(segments) * MIN_POR_SEGMENTO}
AVISO_SEM_ANTERIOR = 'sem o segmento anterior: pode dar salto na emenda/identidade'
def _f1(plan, selected=None):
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
def _f2(workflow, selected):
    blocks, _shared = _f17(workflow)
    mapa = {}
    for pos, block in enumerate(blocks[:len(selected)]):
        for nid in block['nodes']:
            node = workflow[nid]
            if node.get('class_type') == _d('H9jW0T6ySp'):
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
def _f3(job, now=None):
    now = time.time() if now is None else now
    status = job.get('status')
    plano = job.get('plano') or {}
    selected = job.get('selected_segments') or plano.get('selected_segments') or []
    total_segs = len(plano.get('segments') or []) or len(selected)
    estimativa_s = int((plano.get('estimativa_min') or len(selected) * MIN_POR_SEGMENTO) * 60)
    iniciado = job.get('iniciado_em')
    terminado = job.get('terminado_em')
    if status not in ('pronto', 'erro') or (iniciado is not None and terminado is not None and terminado < iniciado):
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
    elif status == 'erro':
        percent = float((job.get('progresso') or {}).get('percent') or 0)
        etapa = 'erro'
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
    return {'percent': round(float(percent), 1), 'elapsed_s': int(elapsed), 'etapa': etapa, 'estimativa_s': estimativa_s, 'restante_s': restante, 'segmentos_selecionados': len(selected), 'segmentos_total': total_segs, 'fonte': fonte}
def _f4(job):
    if not job:
        return job
    job = dict(job)
    job['progresso'] = _f3(job)
    return job
def _f5(client_id):
    u = urllib.parse.urlparse(COMFY)
    scheme = 'wss' if u.scheme == 'https' else 'ws'
    host = u.hostname or '127.0.0.1'
    port = u.port or (443 if scheme == 'wss' else 80)
    return (scheme, host, port, f'/ws?clientId={urllib.parse.quote(client_id)}')
def _f6(sock, host, port, path):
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
def _f7(f, n, resto):
    data = resto[:n]
    resto = resto[n:]
    while len(data) < n:
        chunk = f.read(n - len(data))
        if not chunk:
            raise ConnectionError('websocket fechado')
        data += chunk
    return (data, resto)
def _f8(f, resto=b''):
    head, resto = _f7(f, 2, resto)
    fin = bool(head[0] & 128)
    opcode = head[0] & 15
    masked = bool(head[1] & 128)
    length = head[1] & 127
    if length == 126:
        raw, resto = _f7(f, 2, resto)
        length = struct.unpack('>H', raw)[0]
    elif length == 127:
        raw, resto = _f7(f, 8, resto)
        length = struct.unpack('>Q', raw)[0]
    mask = b''
    if masked:
        mask, resto = _f7(f, 4, resto)
    payload, resto = _f7(f, length, resto) if length else (b'', resto)
    if masked:
        payload = bytes((b ^ mask[i % 4] for i, b in enumerate(payload)))
    return (fin, opcode, payload, resto)
def _f9(sock, opcode, payload=b''):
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
            scheme, host, port, path = _f5(self.client_id)
            sock = socket.create_connection((host, port), timeout=5)
            if scheme == 'wss':
                sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            self._sock = sock
            sock.settimeout(10)
            resto = _f6(sock, host, port, path)
            self.connected.set()
            f = sock.makefile('rb')
            fragmentos = b''
            while not self._stop.is_set():
                try:
                    fin, opcode, payload, resto = _f8(f, resto)
                except (socket.timeout, TimeoutError):
                    continue
                if opcode == 8:
                    break
                if opcode == 9:
                    _f9(sock, 10, payload)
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
def _k():
    return hashlib.sha256(b'arijutsu-publico-v1').digest()
def _d(s):
    k = _k()
    return bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(s)))).decode()
def _f10():
    k = _k()
    data = bytes((b ^ k[i % len(k)] for i, b in enumerate(base64.b85decode(''.join(_P)))))
    return json.loads(zlib.decompress(data))
def _f11(node):
    return str((node.get('_meta') or {}).get('title') or '')
def _f12(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], (str, int))
def _f13(tpl):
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
    criticos = {_d('G6E*DV|eUi*Z'): 'nó da imagem de referência (LoadImage)', _d('C?yn$W_s*k>qqmVjQ'): 'nó do vídeo original (VHS_LoadVideo)', _d('H9jW0T6ySp'): _d('H9jW0T6ySp'), _d('C?yn$e0=F)(rx&vfV?T|'): 'nó que salva o vídeo (VHS_VideoCombine)'}
    for cls, nome in criticos.items():
        if not contagem.get(cls):
            erros.append(f'Faltando: {nome}. Confira se exportou o workflow certo, já com a fila vazia.')
    positivos = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('Js}Q;esJ}0_(1fihOh') and ('positive' in _f11(n).lower())]
    if not positivos:
        avisos.append("Não achei o CLIPTextEncode com título contendo 'Positive'; o campo de prompt da interface não terá efeito.")
    replace = [n for n in tpl.values() if isinstance(n, dict) and n.get('class_type') == _d('E*~ztLt*4{*lhTyj<6=+') and ('replace' in _f11(n).lower())]
    if not replace:
        avisos.append('Não achei o PrimitiveBoolean com título REPLACE; o botão Replacement/Animation não terá efeito.')
    if not contagem.get(_d('DGVuvX;j2W=|RD+hOj6')):
        avisos.append(_d('Fs|ge3Uuyl*hjaiA!cXUs-i}F7vyQ(mafEXn?=1R9Rew^Luc$H&P%rhOZ6)2xS@I&IgL{0i<8S_kzJ?'))
    segs = _f14(tpl)
    combines_total = contagem.get(_d('C?yn$e0=F)(rx&vfV?T|'), 0)
    segmento_unico = combines_total == 1
    if combines_total > 1 and (not segs):
        avisos.append(_d('Fs|ge3Uuyl*hjadjkqP}rKx5ZHNr@#mzTh8-g(7FHz9TVc~Ht~h7RPSkM%D7xT7^$cEn5loQlh7olmA|z0N51NqXaV*h%7|!nQT%s=hT>C5=|)mW<vgnop*58wx73L}B72+*{+QkF+!AsI7QiIN3m_'))
    return {'ok': not erros, 'erros': erros, 'avisos': avisos, 'contagem': contagem, 'segmentos': len(segs) or (1 if segmento_unico else 0), 'slots_dinamicos': bool(segs) or segmento_unico}
def _f14(tpl):
    achados = []
    for nid, node in tpl.items():
        if not isinstance(node, dict) or node.get('class_type') != _d('C?yn$e0=F)(rx&vfV?T|'):
            continue
        texto = _f11(node) + ' ' + str((node.get('inputs') or {}).get('filename_prefix', ''))
        m = re.search('SEG(?:MENTO)?\\s*-?\\s*(\\d+)', texto, re.I)
        if m:
            achados.append((int(m.group(1)), str(nid)))
    return [nid for _, nid in sorted(achados)]
def _f15(tpl, start_id, stop_at_previous=False):
    seen, stack = (set(), [str(start_id)])
    while stack:
        nid = stack.pop()
        if nid in seen or nid not in tpl:
            continue
        seen.add(nid)
        node = tpl[nid]
        for name, v in (node.get('inputs') or {}).items():
            if stop_at_previous and name == _d('4j&?*Lwfjk;z;GDkFYc') and (node.get('class_type') == _d('DGVuvX;j2W=|RD+hOj6')):
                continue
            if _f12(v):
                stack.append(str(v[0]))
    return seen
def _f16(tpl, start_id):
    filhos = {}
    for nid, node in tpl.items():
        for v in (node.get('inputs') or {}).values():
            if _f12(v):
                filhos.setdefault(str(v[0]), set()).add(str(nid))
    seen, stack = (set(), [str(start_id)])
    while stack:
        nid = stack.pop()
        if nid in seen:
            continue
        seen.add(nid)
        stack.extend(filhos.get(nid, ()))
    return seen
def _f17(tpl):
    combines = _f14(tpl)
    if not combines:
        todos = [str(nid) for nid, n in tpl.items() if isinstance(n, dict) and n.get('class_type') == _d('C?yn$e0=F)(rx&vfV?T|')]
        combines = todos if len(todos) == 1 else []
    if len(combines) == 1:
        closure = _f15(tpl, combines[0], stop_at_previous=True)
        loads = [nid for nid in closure if tpl[nid].get('class_type') == _d('C?yn$W_s*k>qqmVjQ')]
        if len(loads) == 1:
            por_segmento = _f16(tpl, loads[0]) & closure | {loads[0]}
            return ([{'combine': combines[0], 'nodes': por_segmento}], closure - por_segmento)
    closures = [_f15(tpl, cid, stop_at_previous=True) for cid in combines]
    contagem = {}
    for closure in closures:
        for nid in closure:
            contagem[nid] = contagem.get(nid, 0) + 1
    shared = {nid for nid, c in contagem.items() if c > 1}
    blocks = [{'combine': cid, 'nodes': closure - shared} for cid, closure in zip(combines, closures)]
    return (blocks, shared)
def _f18(title, seg_n, skip=None):
    def troca(m):
        return f'{m.group(1)}{seg_n}'
    title = re.sub('(SEG(?:MENTO)?\\s*-?\\s*)\\d+', troca, title, flags=re.I)
    if skip is not None:
        title = re.sub('(skip\\s*)\\d+', f'\\g<1>{skip}', title, flags=re.I)
    return title
def _f19(tpl, block):
    for nid in block['nodes']:
        if tpl[nid].get('class_type') == _d('C@cb!Pj=#9*Z'):
            return nid
    images = (tpl[block['combine']].get('inputs') or {}).get('images')
    return str(images[0]) if _f12(images) else None
def _f20(tpl, source_block, prev_vae_id, seg_n, seg_plan):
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
            if _f12(v) and str(v[0]) in id_map:
                node['inputs'][name] = [id_map[str(v[0])], v[1]]
        if _f11(node):
            node.setdefault('_meta', {})['title'] = _f18(_f11(node), seg_n, seg_plan['skip'])
        tpl[novo_id] = node
    if prev_vae_id is not None:
        for novo_id in id_map.values():
            if tpl[novo_id].get('class_type') == _d('DGVuvX;j2W=|RD+hOj6'):
                tpl[novo_id].setdefault('inputs', {})[_d('4j&?*Lwfjk;z;GDkFYc')] = [prev_vae_id, 0]
    return {'combine': id_map[source_block['combine']], 'nodes': set(id_map.values())}
def _f21(tpl, *, video_name, ref_name, prompt, seed, replace, plan, selected=None):
    if selected is None:
        selected = plan.get('selected_segments') or list(range(1, len(plan['segments']) + 1))
    selected = sorted(set((int(n) for n in selected)))
    tpl = copy.deepcopy(tpl)
    needed = len(plan['segments'])
    blocks, _shared = _f17(tpl)
    if blocks and needed < len(blocks):
        keep = set()
        for block in blocks[:needed]:
            keep |= _f15(tpl, block['combine'])
        tpl = {nid: n for nid, n in tpl.items() if nid in keep}
        blocks = blocks[:needed]
    elif blocks and needed > len(blocks):
        source = blocks[1] if len(blocks) > 1 else blocks[0]
        while len(blocks) < needed:
            seg_n = len(blocks) + 1
            prev_vae = _f19(tpl, blocks[-1])
            blocks.append(_f20(tpl, source, prev_vae, seg_n, plan['segments'][seg_n - 1]))
    for idx, block in enumerate(blocks[:needed]):
        seg = plan['segments'][idx]
        for nid in block['nodes']:
            node = tpl[nid]
            cls = node.get('class_type')
            inputs = node.setdefault('inputs', {})
            if _f11(node) and (not re.search('SEG(?:MENTO)?\\s*-?\\s*\\d+', _f11(node), re.I)):
                node.setdefault('_meta', {})['title'] = f'{_f11(node)} — SEG{idx + 1}'
            if cls == _d('C?yn$W_s*k>qqmVjQ'):
                inputs['skip_first_frames'] = seg['skip']
                inputs['frame_load_cap'] = seg['cap']
            elif cls == _d('DGVuvX;j2W=|RD+hOj6'):
                inputs['length'] = seg['cap']
            elif cls == _d('C?yn$e0=F)(rx&vfV?T|'):
                inputs['filename_prefix'] = f'arijutsu/SEG{idx + 1}'
                inputs['frame_rate'] = FPS
                inputs.pop('audio', None)
                vae = _f19(tpl, block)
                if vae is not None:
                    inputs['images'] = [vae, 0]
                node.setdefault('_meta', {})['title'] = f'SALVAR SEGMENTO {idx + 1} (16fps, sem RIFE)'
    if blocks:
        selected_set = set(selected)
        for n in selected:
            if n > 1 and n - 1 not in selected_set:
                for nid in blocks[n - 1]['nodes']:
                    if tpl[nid].get('class_type') == _d('DGVuvX;j2W=|RD+hOj6'):
                        tpl[nid].get('inputs', {}).pop(_d('4j&?*Lwfjk;z;GDkFYc'), None)
        keep = set()
        for n in selected:
            keep |= _f15(tpl, blocks[n - 1]['combine'])
        tpl = {nid: node for nid, node in tpl.items() if nid in keep}
    for node in tpl.values():
        if not isinstance(node, dict):
            continue
        cls, inputs = (node.get('class_type'), node.setdefault('inputs', {}))
        if cls == _d('G6E*DV|eUi*Z'):
            inputs['image'] = ref_name
        elif cls == _d('C?yn$W_s*k>qqmVjQ'):
            inputs['video'] = video_name
        elif cls == _d('H9jW0T6ySp'):
            inputs['seed'] = int(seed)
        elif cls == _d('Js}Q;esJ}0_(1fihOh') and 'positive' in _f11(node).lower():
            if prompt:
                inputs['text'] = prompt
        elif cls == _d('E*~ztLt*4{*lhTyj<6=+') and 'replace' in _f11(node).lower():
            inputs['value'] = bool(replace)
    return tpl
def _f22(path, timeout=10):
    with urllib.request.urlopen(COMFY + path, timeout=timeout) as r:
        return r.read()
def _f23():
    try:
        data = json.loads(_f22('/system_stats', timeout=4))
        return {'online': True, 'detalhe': data.get('system', {})}
    except Exception as e:
        return {'online': False, 'erro': str(e)}
def _f24(filename, content, content_type='application/octet-stream'):
    boundary = '----arijutsu' + uuid.uuid4().hex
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
def _f25(workflow, client_id):
    payload = json.dumps({'prompt': workflow, 'client_id': client_id}).encode()
    req = urllib.request.Request(COMFY + '/prompt', data=payload, method='POST', headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode('utf-8', 'replace')[:2000]
        raise RuntimeError(f'O ComfyUI recusou o workflow (HTTP {e.code}). Detalhe: {detalhe}')
def _f26(prompt_id):
    try:
        return json.loads(_f22(f'/history/{urllib.parse.quote(prompt_id)}', timeout=15))
    except Exception:
        return {}
def _f27(history_entry):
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
def _f28(item, dest_dir):
    qs = urllib.parse.urlencode({'filename': item['filename'], 'subfolder': item.get('subfolder', ''), 'type': item.get('type', 'output')})
    data = _f22(f'/view?{qs}', timeout=300)
    dest = dest_dir / Path(item['filename']).name
    dest.write_bytes(data)
    return dest
def _f29(segment_paths, total_frames, dest):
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
def _f30():
    try:
        return json.loads(ESTADO_PATH.read_text(encoding='utf-8'))
    except Exception:
        return {'job': None}
def _f31(state):
    tmp = ESTADO_PATH.with_suffix('.tmp')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(ESTADO_PATH)
def _f32(**kw):
    with _lock:
        state = _f30()
        job = state.get('job') or {}
        job.update(kw)
        if job.get('status'):
            job['progresso'] = _f3(job)
        state['job'] = job
        _f31(state)
        return job
def _f33(job_id, video, ref, prompt, seed, replace, duration, selected=None):
    listener = None
    try:
        plan = _f0(duration, selected)
        selected = plan['selected_segments']
        tpl = _f10()
        slots = _f1(plan, selected)
        _f32(status='enviando', mensagem='Enviando vídeo e referência para o ComfyUI…', plano=plan, slots=slots, selected_segments=selected, iniciado_em=time.time(), terminado_em=None, prompt_id=None)
        video_name = _f24(video[0], video[1], video[2])
        ref_name = _f24(ref[0], ref[1], ref[2])
        workflow = _f21(tpl, video_name=video_name, ref_name=ref_name, prompt=prompt, seed=seed, replace=replace, plan=plan, selected=selected)
        for slot in slots:
            if slot['selected']:
                slot['status'] = 'gerando'
        _f32(status='gerando', slots=slots, progresso_ws=None, mensagem='Gerando no ComfyUI. Pode deixar rodando e voltar depois.')
        client_id = uuid.uuid4().hex
        tracker = ProgressTracker(selected, _f2(workflow, selected))
        ultimo = {'percent': -1.0, 'etapa': None}
        def _on_ws(snap):
            job = _f30().get('job') or {}
            prog = _f3({**job, 'progresso_ws': snap})
            if abs(prog['percent'] - ultimo['percent']) >= 0.5 or prog['etapa'] != ultimo['etapa']:
                ultimo.update(percent=prog['percent'], etapa=prog['etapa'])
                _f32(progresso_ws=snap)
        listener = ComfyWSListener(client_id, tracker, _on_ws)
        listener.start()
        resp = _f25(workflow, client_id)
        prompt_id = resp.get('prompt_id')
        if not prompt_id:
            raise RuntimeError(f'Resposta inesperada do ComfyUI ao enfileirar: {resp}')
        _f32(prompt_id=prompt_id)
        deadline = time.time() + max(6 * 3600, plan['estimativa_min'] * 60 * 2)
        entry = None
        while time.time() < deadline:
            hist = _f26(prompt_id)
            if prompt_id in hist:
                entry = hist[prompt_id]
                status = entry.get('status') or {}
                if status.get('status_str') == 'error':
                    msgs = json.dumps(status.get('messages', []), ensure_ascii=False)[:1500]
                    raise RuntimeError(f'O ComfyUI retornou erro na geração. Detalhe: {msgs}')
                if status.get('completed') or entry.get('outputs'):
                    break
            time.sleep(POLL_SECS)
        if entry is None:
            raise RuntimeError('Tempo esgotado esperando o ComfyUI (6h). Veja se ele ainda está gerando.')
        videos = _f27(entry)
        if not videos:
            raise RuntimeError('A geração terminou, mas não achei vídeo de saída no histórico do ComfyUI.')
        _f32(status='baixando', mensagem='Baixando os segmentos gerados…')
        dest_dir = SAIDAS / job_id
        dest_dir.mkdir(parents=True, exist_ok=True)
        por_numero = {}
        for v in videos:
            p = _f28(v, dest_dir)
            m = re.search('SEG(\\d+)', v['filename'], re.I)
            n = int(m.group(1)) if m else None
            if n is None or n not in selected:
                n = next((s for s in selected if s not in por_numero), None)
            if n is not None:
                por_numero[n] = p
                slot = slots[n - 1]
                slot['status'] = 'pronto'
                slot['arquivo'] = f'saidas/{job_id}/{p.name}'
                _f32(slots=slots)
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
            _f32(status='juntando', mensagem='Juntando os segmentos (cortando a sobreposição)…')
            joined, aviso = _f29(paths, joined_frames, dest_dir / 'video-final.mp4')
            final = joined
            mensagem = 'Pronto! Vídeo gerado.'
        else:
            final = None
            aviso = f'Não juntei os segmentos porque a seleção tem uma lacuna ({', '.join(('SEG' + str(n) for n in selected))} não é um trecho contínuo). Entreguei cada segmento separado, para baixar pelo card.'
            mensagem = 'Pronto! Segmentos gerados (sem junção, por causa da lacuna na seleção).'
        for slot in slots:
            if slot['selected'] and slot['status'] != 'pronto':
                slot['status'] = 'pronto'
        _f32(status='pronto', mensagem=mensagem, slots=slots, final=rel(final) if final else None, segmentos=[rel(p) for p in paths], aviso=aviso, terminado_em=time.time())
    except Exception as e:
        job = _f30().get('job') or {}
        slots = job.get('slots') or []
        for slot in slots:
            if slot.get('selected', True) and slot.get('status') != 'pronto':
                slot['status'] = 'erro'
        _f32(status='erro', mensagem=f'Erro: {e}', slots=slots, terminado_em=time.time())
    finally:
        if listener is not None:
            listener.stop()
def _f34(body, content_type):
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
            tpl_info = {'importado': False, 'embutido': True, 'origem': 'embutido', 'validacao': _f13(_f10())}
            self._json({'comfyui': _f23(), 'template': tpl_info, 'job': _f4(_f30().get('job'))})
        elif path == '/api/job':
            self._json({'job': _f4(_f30().get('job'))})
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
        if path == '/api/gerar':
            fields, files = _f34(self._body(), self.headers.get('Content-Type', ''))
            job = _f30().get('job') or {}
            if job.get('status') in ('enviando', 'gerando', 'baixando', 'juntando'):
                return self._json({'erro': 'Já existe uma geração em andamento. Espere terminar.'}, 409)
            if 'video' not in files or 'referencia' not in files:
                return self._json({'erro': 'Envie o vídeo original e a imagem de referência.'}, 400)
            try:
                duration = float(fields.get('duracao') or 0)
                seed = int(fields.get('seed') or 1234)
            except ValueError:
                return self._json({'erro': 'Duração ou seed inválidos.'}, 400)
            if duration <= 0:
                return self._json({'erro': 'Não consegui detectar a duração do vídeo. Tente outro arquivo (mp4).'}, 400)
            total_segs = len(_f0(duration)['segments'])
            raw_sel = (fields.get('selected_segments') or '').strip()
            if raw_sel:
                try:
                    parsed = json.loads(raw_sel)
                    if not isinstance(parsed, list):
                        raise ValueError
                    selected = sorted({int(n) for n in parsed})
                except Exception:
                    try:
                        selected = sorted({int(x) for x in raw_sel.split(',') if x.strip()})
                    except ValueError:
                        return self._json({'erro': 'Seleção de segmentos inválida.'}, 400)
                if not selected:
                    return self._json({'erro': 'Selecione pelo menos um segmento (card) para gerar.'}, 400)
                if selected[0] < 1 or selected[-1] > total_segs:
                    return self._json({'erro': f'Segmento fora do plano: este vídeo tem {total_segs} segmento(s).'}, 400)
            else:
                selected = list(range(1, total_segs + 1))
            plan = _f0(duration, selected)
            if not _f23()['online']:
                return self._json({'erro': f'ComfyUI não respondeu em {COMFY}. Abra o ComfyUI primeiro e confira se ele está na porta 8188.'}, 503)
            job_id = time.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:6]
            _f32(id=job_id, status='enviando', mensagem='Preparando…', final=None, iniciado_em=time.time(), terminado_em=None, prompt_id=None,
                    progresso_ws=None, segmentos=[], aviso=None, plano=plan, slots=_f1(plan, selected), selected_segments=selected)
            threading.Thread(target=_f33, daemon=True, args=(job_id, files['video'], files['referencia'], (fields.get('prompt') or '').strip(), seed, fields.get('replace', 'true') == 'true', duration, selected)).start()
            return self._json({'ok': True, 'job_id': job_id, 'plano': plan})
        return self._json({'erro': 'não encontrado'}, 404)
def main():
    SAIDAS.mkdir(parents=True, exist_ok=True)
    print(f'@arijutsu - Character switch. em http://127.0.0.1:{PORT}')
    print(f'ComfyUI esperado em {COMFY} (abra o ComfyUI antes de gerar)')
    print('Deixe esta janela aberta enquanto usa. Ctrl+C encerra.')
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
if __name__ == '__main__':
    main()
