"""Export rigid links for Wren's runtime IK from the same shapes as her body.

The animated volumes still carry every authored pose, item socket and call.
Only geometry moves out to child models. A link's grip coincides with its
joint, so a zero socket offset reproduces the authored animation.
"""
import numpy as np

from figure import Rig, where
from gear import write


def _link(rig, bone, joint, label, suffix, mask=None, grip_turn=None):
    part = Rig(rig.scale)
    part.bone('root', (0, 0, 0))
    part.socket('grip', 'root', joint)
    if grip_turn is not None:
        part.sockets[0] = ('grip', 'root', joint, grip_turn)
    for owner, shape, material, when in rig.parts:
        if owner == bone:
            if when is not None:
                raise ValueError(f'{bone} uses frame-dependent geometry')
            part.part('root', where(shape, mask) if mask else shape, material)
    write(f'Wren{label}{suffix}', part, size=(56, 144, 48))


def split_limbs(lower_rigs, upper_rigs):
    for model, rig in lower_rigs.items():
        suffix = model.removeprefix('WarriorLower')
        for side in ('r', 'l'):
            hip, knee = side + '_hip', side + '_knee'
            ankle = next(point for key, _, point, _ in rig.sockets if key == 'boot_' + side) + np.array([0, 3, 0])
            rig.socket(hip, hip, rig.bones[hip][0])
            rig.socket(knee, knee, rig.bones[knee][0])
            rig.socket(side + '_ankle', knee, ankle)
            _link(rig, hip, rig.bones[hip][0], 'Thigh' + side.upper(), suffix)
            # Overlap the two pieces by one course around the ankle. A flat
            # sole can then counter-rotate without opening a hole in the boot.
            _link(rig, knee, rig.bones[knee][0], 'Shin' + side.upper(), suffix, lambda x, y, z: y >= 2.5)
            _link(rig, knee, ankle, 'Foot' + side.upper(), suffix, lambda x, y, z: y < 3.8)
            rig.parts = [p for p in rig.parts if p[0] not in (hip, knee)]

    for model, rig in upper_rigs.items():
        suffix = model.removeprefix('WarriorUpper')
        for side in ('r', 'l'):
            shoulder, elbow = side + '_shoulder', side + '_elbow'
            rig.socket(shoulder, shoulder, rig.bones[shoulder][0])
            rig.socket(elbow, elbow, rig.bones[elbow][0])
            # Use the same palm frame as the glove. This lets the hand and
            # its cover pivot together about the wrist in the contact solve.
            _, _, palm, turn = next(s for s in rig.sockets if s[0] == 'glove_' + side)
            axis = palm - rig.bones[elbow][0]
            axis /= np.linalg.norm(axis)

            def at_wrist(x, y, z):
                return (x - palm[0]) * axis[0] + (y - palm[1]) * axis[1] + (z - palm[2]) * axis[2] + 2.0

            # Only the right forearm has an unmarked variant.
            if not suffix.endswith('Unmarked'):
                _link(rig, shoulder, rig.bones[shoulder][0], 'Arm' + side.upper(), suffix)
                _link(rig, elbow, palm, 'Hand' + side.upper(), suffix, lambda x, y, z: at_wrist(x, y, z) >= -0.75, turn)
            if side == 'r' or not suffix.endswith('Unmarked'):
                _link(rig, elbow, rig.bones[elbow][0], 'Forearm' + side.upper(), suffix, lambda x, y, z: at_wrist(x, y, z) < 0.65)
            rig.parts = [p for p in rig.parts if p[0] not in (shoulder, elbow)]
