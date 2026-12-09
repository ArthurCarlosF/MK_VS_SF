"""Build reusable basic-move witnesses from an isolated UMK3 capture.

An observed hit, a ROM strike rectangle, and an inferred active window are
recorded separately. These measurements do not enable a fighter by themselves.
"""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BUTTONS = {'lp': 0, 'hp': 1, 'hk': 9, 'lk': 8}
LEGACY_LABELS = {'lp': 'lp', 'hp': 'hp', 'hk': 'lk', 'lk': 'hk'}
MOVEMENT = ('idle', 'forward', 'backward', 'crouch', 'jump', 'jumpForward',
            'jumpBackward', 'guard', 'crouchGuard', 'run')
POSTURES = {'stand_far': 0, 'stand_close': 0, 'stand_mid': 0,
            'stand_guard': 0, 'stand_guard_low': 0, 'crouch_far': 6,
            'crouch_close': 6, 'crouch_guard': 6, 'air_far': 15, 'air_close': 15}
EXTRA_POSTURES = {'stand_reach': 0, 'stand_reach_guard': 0, 'stand_reach_guard_low': 0,
                  'stand_delayed_contact': 0, 'air_directional_far': 15, 'air_vertical_close': 15, 'stand_back': 0}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def pose_key(actor):
    palette = b''.join(v.to_bytes(2, 'big') for v in actor['paletteWords'])
    return f"{actor['pose']}:{actor['flags'] & 16}:{hashlib.sha256(palette).hexdigest()}"


def strike_index(actor, contact_loss):
    action = actor['actionCode']
    if action == 0x504:
        return None  # A throw uses its own pair choreography and damage write.
    if action in (0x109, 0x10a):
        return {0x109: 14, 0x10a: 15}[action]
    return actor['strikeIndexLatch'] if contact_loss or action < 0x300 else None


def measure(capture):
    manifest = read(capture / 'manifesto.json')
    witness = read(capture / 'sprites-offline.json')
    assert manifest['id'] == witness['character'] == capture.name
    assert witness['status'] == 'PASS' and manifest['status'] == 'RAW_RUNTIME_ONLY'
    assets = read(capture / 'sprites-offline-index.json')
    tables = read(ROOT / 'finalizacoes-trabalho/geometria-ataques-umk3.json')
    native_id = manifest['nativeCharacter']
    geometry = next(c for c in tables['characters'] if c['nativeCharacterId'] == native_id)
    by_index = {entry['index']: entry for entry in geometry['records'] if not entry.get('nullPointer')}
    traces = {name: read(capture / case['file']) for name, case in manifest['cases'].items()}
    initial = traces['idle']['initial']
    floor = initial[0]['y']
    root_to_floor = initial[0]['groundY'] - 5 - floor
    assert initial[0]['facing'] == 1 and root_to_floor > 0

    def art(actor):
        key = pose_key(actor)
        return key if key in assets else None

    def actor_frame(actor):
        return {'sprite': art(actor), 'pose': actor['pose'], 'x': actor['x'],
                'height': floor - actor['y'], 'facing': actor['facing'], 'action': actor['actionCode']}

    def action_trace(trace, button, edge):
        rows = trace['samples']
        assert button in rows[edge]['keys'] and (edge == 0 or button not in rows[edge - 1]['keys'])
        contacts = []
        for row in rows[edge:]:
            pre, victim_before = row['actorsBefore']
            post, victim = row['actors']
            loss = victim_before['health'] - victim['health']
            if loss <= 0:
                continue
            index = strike_index(pre, loss)
            strike = by_index.get(index)
            binding = ('native_near_action_damage_match' if pre['actionCode'] in (0x109, 0x10a)
                       else 'contact_correlated_latch')
            if binding == 'native_near_action_damage_match' and strike and loss not in (
                    strike['baseHitDamage'], strike['baseBlockedDamage']):
                # A late combo or a different knee/elbow record can change
                # the damage. Leave the binding unresolved in this witness.
                strike = None
                index = None
            contacts.append({'sample': row['sample'] - edge, 'damage': loss, 'strikeIndex': index,
                             'attackerAction': pre['actionCode'], 'victimAction': victim['actionCode'],
                             'victimGuardHeld': 10 in row['secondKeys'], 'attackerPose': pre['pose'],
                             'strikeEvidence': binding if strike else None,
                             'geometry': None if strike is None else {
                                 'x': strike['xOffset'] - strike['width'],
                                 'y': root_to_floor - strike['yOffset'] - strike['height'],
                                 'w': strike['width'], 'h': strike['height'], 'flags': strike['flags'],
                                 'bitAddress': strike['bitAddress']}})
        return {'sourceCase': trace['id'], 'inputSample': edge,
                'initialGap': abs(trace['initial'][0]['x'] - trace['initial'][1]['x']),
                'contacts': contacts,
                'actors': [actor_frame(r['actors'][0]) for r in rows[edge:]],
                'victims': [actor_frame(r['actors'][1]) for r in rows[edge:]]}

    moves = {}
    labels = {label: label for label in BUTTONS} if manifest.get('attackButtons') == BUTTONS else LEGACY_LABELS
    for posture, edge in (POSTURES | EXTRA_POSTURES).items():
        for label, button in BUTTONS.items():
            name = f'{posture}_{label}'
            source = f'{posture}_{labels[label]}'
            if source in traces:
                moves[name] = action_trace(traces[source], button, edge)

    motion = {name: [actor_frame(row['actors'][0]) for row in traces[name]['samples']]
              for name in MOVEMENT}
    all_frames = [f for move in moves.values() for key in ('actors', 'victims') for f in move[key]]
    all_frames.extend(f for clip in motion.values() for f in clip)
    missing = sorted({f['pose'] for f in all_frames if f['sprite'] is None})
    return {'schema': 1, 'id': capture.name, 'name': geometry['name'], 'fps': manifest['fps'],
            'nativeHealth': initial[0]['health'], 'rootToFloor': root_to_floor,
            'attackButtons': BUTTONS, 'sourceLabelMapping': labels,
            'captureSha256': hashlib.sha256((capture / 'manifesto.json').read_bytes()).hexdigest(),
            'assets': assets, 'movement': motion, 'moves': moves, 'unverifiedPoses': missing,
            'observedContactCount': sum(len(move['contacts']) for move in moves.values()),
            'status': 'REFERENCE_MEASURED_PENDING_GAMEPLAY_VALIDATION'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('capture', type=Path)
    args = parser.parse_args()
    capture = args.capture.resolve()
    assert capture.is_relative_to(ROOT)
    report = measure(capture)
    (capture / 'medidas-basicos.json').write_text(json.dumps(report, separators=(',', ':')), encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('id', 'name', 'status', 'observedContactCount', 'unverifiedPoses')}))
