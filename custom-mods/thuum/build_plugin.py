"""Builds 'Thuum.esp' (ESL):
 * ACTI ThuumAirPlate   - invisible collision plate (vanilla markers\\misc\\invisiblecollision01.nif)
 * QUST ThuumQuest      - start-game-enabled quest; PlayerAlias runs ThuumAirShoutAlias
 * DIAL Shout01a/01b/02/03 overrides - priority 50 -> 100 so the shout voice is not queued behind
   "out of breath" panting or hit grunts (the cause of the delayed 2nd/3rd word)."""
import struct, sys, zlib, os
sys.path.insert(0, r'F:\dev\skyrim-ru-translations\tools')
import extract as X

SKYRIM = r'F:\Modlists\ElderTeej\Stock Game\Data\Skyrim.esm'
WINNER = r'F:\Modlists\ElderTeej\mods\ElderTeej - xEdit Outputs\ElderTeej Perk and Magic patch 4.0.esp'
OUT = os.path.join(os.path.dirname(__file__), 'Thuum.esp')
SHOUT_TOPICS = (0x13dfe, 0x13dff, 0x13e00, 0x13e01)
NEW_PRIORITY = 100.0

FID_PLATE = 0x01000800
FID_QUEST = 0x01000801


def sub(tag, data):
    return tag.encode() + struct.pack('<H', len(data)) + data


def record(tag, fid, body, flags=0):
    return tag.encode() + struct.pack('<IIIIHH', len(body), flags, fid, 0, 44, 0) + body


def group(tag, recs):
    body = b''.join(recs)
    return b'GRUP' + struct.pack('<I', 24 + len(body)) + tag.encode() + struct.pack('<iII', 0, 0, 0) + body


def wstr(s):
    b = s.encode('ascii')
    return struct.pack('<H', len(b)) + b


def find_records(path, wanted, rtype):
    data = open(path, 'rb').read()
    out = {}

    def walk(i, end):
        while i < end:
            t = data[i:i + 4]
            sz = struct.unpack_from('<I', data, i + 4)[0]
            if t == b'GRUP':
                walk(i + 24, i + sz)
                i += sz
                continue
            fl, fid = struct.unpack_from('<II', data, i + 8)
            if t == rtype.encode() and fid in wanted:
                body = data[i + 24:i + 24 + sz]
                if fl & 0x40000:
                    body = zlib.decompress(body[4:])
                out[fid] = list(X.subrecords(body))
            i += 24 + sz

    walk(24 + struct.unpack_from('<I', data, 4)[0], len(data))
    return out


# --- ACTI: invisible plate, bounds copied from vanilla DefaultInvisibleActivator
vanilla_acti = find_records(SKYRIM, {0xf1bfc}, 'ACTI')[0xf1bfc]
obnd = dict(vanilla_acti)['OBND']
plate = record('ACTI', FID_PLATE,
               sub('EDID', b'ThuumAirPlate\0') + sub('OBND', obnd) +
               sub('MODL', b'markers\\misc\\invisiblecollision01.nif\0'))

# --- QUST with alias script
prop_platform = wstr('PlatformBase') + struct.pack('<BB', 1, 1) + struct.pack('<HhI', 0, -1, FID_PLATE)
prop_sprint = wstr('WhirlwindSprintShout') + struct.pack('<BB', 1, 1) + struct.pack('<HhI', 0, -1, 0x0002F7BA)
alias_script = wstr('ThuumAirShoutAlias') + struct.pack('<B', 0) + struct.pack('<H', 2) + prop_platform + prop_sprint
alias_entry = struct.pack('<HhI', 0, 0, FID_QUEST)          # object: unused, alias id 0, quest
alias_entry += struct.pack('<hhH', 5, 2, 1) + alias_script   # version, objFormat, scriptCount
vmad = struct.pack('<hhH', 5, 2, 0)                          # no quest-level scripts
vmad += struct.pack('<bH', 2, 0) + wstr('')                   # fragments header: unk, count 0, empty file name
vmad += struct.pack('<H', 1) + alias_entry                   # 1 alias with scripts
dnam = struct.pack('<HBBII', 0x0001, 0, 0, 0, 0)             # start game enabled
quest = record('QUST', FID_QUEST,
               sub('EDID', b'ThuumQuest\0') + sub('VMAD', vmad) + sub('FULL', b"Thu'um\0") +
               sub('DNAM', dnam) + sub('NEXT', b'') + sub('ANAM', struct.pack('<I', 1)) +
               sub('ALST', struct.pack('<I', 0)) + sub('ALID', b'PlayerAlias\0') +
               sub('FNAM', struct.pack('<I', 0)) + sub('ALFR', struct.pack('<I', 0x14)) + sub('ALED', b''))

# --- DIAL overrides: copy the current winning version, raise priority
dials = find_records(WINNER, set(SHOUT_TOPICS), 'DIAL')
assert len(dials) == 4, dials.keys()
dial_recs = []
for fid in SHOUT_TOPICS:
    out = b''
    for tag, data in dials[fid]:
        if tag == 'QNAM':
            assert struct.unpack('<I', data)[0] >> 24 == 0  # Skyrim.esm reference
        if tag == 'PNAM':
            data = struct.pack('<f', NEW_PRIORITY)
        out += sub(tag, data)
    dial_recs.append(record('DIAL', fid, out))

hedr = sub('HEDR', struct.pack('<fII', 1.71, 2 + len(dial_recs), 0x802)) + sub('CNAM', b'fess932\0')
hedr += sub('SNAM', b"Shout while jumping or falling; shout voice no longer delayed by panting.\0")
hedr += sub('MAST', b'Skyrim.esm\0') + sub('DATA', b'\0' * 8)
tes4 = b'TES4' + struct.pack('<IIIIHH', len(hedr), 0x200, 0, 0, 44, 0) + hedr
open(OUT, 'wb').write(tes4 + group('ACTI', [plate]) + group('QUST', [quest]) + group('DIAL', dial_recs))
print('written', OUT, os.path.getsize(OUT))
