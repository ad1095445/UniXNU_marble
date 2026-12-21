"""24B119 MobileGestalt camera discovery for Marble's RAM-only desktop test."""
import struct


def publish(tree, stock):
    def child(node, name):
        key = name.encode() + b'\0'
        result = [r for r in node[1] if r[0].get('name') == key]
        if len(result) != 1:
            raise ValueError('expected one ' + name)
        return result[0]

    # Only advertise the verified torch and the physical rear camera route.
    # Do not attach the Apple ISP driver, copy MMIO ranges, or claim a front
    # camera, HDR, depth, a capture pipeline or an Apple strobe controller.
    additions = []
    for parent, node, prop in [('product', 'camera', 'flash'), ('arm-io', 'isp', 'camera-rear')]:
        target = child(tree, parent)
        name = node.encode() + b'\0'
        if any(n[0].get('name') == name for n in target[1]):
            raise ValueError('duplicate camera capability node ' + node)
        value = child(child(stock, parent), node)[0].get(prop)
        if value != struct.pack('<I', 1):
            raise ValueError('unexpected reference property ' + prop)
        additions.append((target, ({'name': name, prop: value}, [])))
    for target, addition in additions:
        target[1].append(addition)
