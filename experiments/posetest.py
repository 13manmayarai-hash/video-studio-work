import sys; sys.path.insert(0, '/home/user/documentary-studio/gardner/scene_designs/v2'); from kit import *
reset()
xs = [(-90, 90), (90, -90)]
for i, (ul, lg) in enumerate(xs):
    a = mannequin((i * 1.5, 0, 0), 0, (0.5, 0.5, 0.55), 'idle', 1, name=f'p{i}')
    pose(a, {'LeftUpLeg': (ul, 0, 0), 'RightUpLeg': (ul, 0, 0), 'LeftLeg': (lg, 0, 0), 'RightLeg': (lg, 0, 0),
             'LeftArm': (0, 0, 60 if i else -60), 'RightArm': (0, 0, -60 if i else 60)})
light('SUN', (0, 0, 5), 4, target=(0, 0, 0))
s = bpy.context.scene; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.5
camera((0.75, -5, 1.2), (0.75, 0, 0.8), lens=35)
render('/tmp/claude-0/-home-user-saveitok/dbae4fea-4621-57e1-9dce-bed146ed0fca/scratchpad/pose_side.png', 16, (800, 450))
camera((6, 0, 1.2), (0.75, 0, 0.8), lens=35)
render('/tmp/claude-0/-home-user-saveitok/dbae4fea-4621-57e1-9dce-bed146ed0fca/scratchpad/pose_prof.png', 16, (800, 450))
